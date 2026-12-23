import os
import sys
import glob
import json
import shutil
import numpy as np
import torch
import faiss
from PIL import Image
from tqdm import tqdm
from ultralytics import YOLO
from transformers import CLIPModel, CLIPProcessor

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from storage.models import DetectedObject, init_db

TARGET_OBJECTS = 10000
CONF_THRESHOLD = 0.35
MIN_SIZE = 24
CLIP_MODEL_ID = "openai/clip-vit-base-patch32"
BATCH_SIZE = 64

def get_device():
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"

def embed_images(crop_paths, processor, model, device, batch_size=64):
    all_embeddings = []
    valid_indices = []

    with torch.inference_mode():
        for start_idx in tqdm(range(0, len(crop_paths), batch_size), desc="CLIP Embeddings"):
            batch_paths = crop_paths[start_idx : start_idx + batch_size]
            images = []
            batch_valid_idx = []

            for i, p in enumerate(batch_paths):
                try:
                    img = Image.open(p).convert("RGB")
                    images.append(img)
                    batch_valid_idx.append(start_idx + i)
                except Exception as e:
                    print(f"Skipping corrupted image {p}: {e}")

            if not images:
                continue

            inputs = processor(images=images, return_tensors="pt", padding=True).to(device)
            outputs = model.get_image_features(**inputs)
            feats = outputs if isinstance(outputs, torch.Tensor) else outputs.pooler_output
            vectors = feats.cpu().numpy().astype(np.float32)

            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            vectors = vectors / np.maximum(norms, 1e-12)

            all_embeddings.append(vectors)
            valid_indices.extend(batch_valid_idx)

    embeddings = np.vstack(all_embeddings).astype(np.float32)

    assert embeddings.ndim == 2 and embeddings.shape[1] == 512, f"Bad shape: {embeddings.shape}"
    assert embeddings.dtype == np.float32
    assert np.isfinite(embeddings).all(), "Found NaN or Inf in embeddings!"
    assert np.allclose(np.linalg.norm(embeddings, axis=1), 1.0, atol=1e-4), "Vectors not normalized!"

    return embeddings, valid_indices

def main():
    device = get_device()
    print(f"Using device: {device}")

    if os.path.exists("data/crops"):
        shutil.rmtree("data/crops")
    os.makedirs("data/crops", exist_ok=True)
    os.makedirs("artifacts", exist_ok=True)
    if os.path.exists("artifacts/objects.db"):
        os.remove("artifacts/objects.db")

    SessionLocal = init_db("sqlite:///artifacts/objects.db")
    db = SessionLocal()

    print("Loading YOLO model...")
    yolo = YOLO("yolo11n.pt")
    image_paths = sorted(glob.glob("data/val2017/*.jpg"))

    records = []
    object_id = 1

    print(f"Detecting and cropping up to {TARGET_OBJECTS} objects...")
    for img_path in tqdm(image_paths, desc="YOLO Detection"):
        if len(records) >= TARGET_OBJECTS:
            break

        img = Image.open(img_path).convert("RGB")
        results = yolo.predict(img_path, conf=CONF_THRESHOLD, verbose=False)

        for result in results:
            for box in result.boxes:
                if len(records) >= TARGET_OBJECTS:
                    break

                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                if (x2 - x1) < MIN_SIZE or (y2 - y1) < MIN_SIZE:
                    continue

                class_name = yolo.names[int(box.cls[0])]
                conf = float(box.conf[0])
                crop_path = f"data/crops/obj_{object_id:06d}.jpg"

                crop = img.crop((x1, y1, x2, y2))
                crop.save(crop_path)

                records.append({
                    "id": object_id,
                    "image_path": img_path,
                    "crop_path": crop_path,
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "class_name": class_name,
                    "confidence": conf,
                })
                object_id += 1

    print(f"Collected {len(records)} object crops.")

    print(f"Loading CLIP model ({CLIP_MODEL_ID})...")
    processor = CLIPProcessor.from_pretrained(CLIP_MODEL_ID)
    clip_model = CLIPModel.from_pretrained(CLIP_MODEL_ID).to(device).eval()

    crop_paths = [r["crop_path"] for r in records]
    embeddings, valid_indices = embed_images(crop_paths, processor, clip_model, device, BATCH_SIZE)
    valid_records = [records[i] for i in valid_indices]

    print("Saving metadata to SQLite...")
    db_objects = []

    for r in valid_records:
        db_objects.append(
            DetectedObject(
                id=r["id"],
                image_path=r["image_path"],
                crop_path=r["crop_path"],
                x1=r["x1"],
                y1=r["y1"],
                x2=r["x2"],
                y2=r["y2"],
                class_name=r["class_name"],
                confidence=r["confidence"],
                encoder_version=CLIP_MODEL_ID,
            )
    )
    
    db.bulk_save_objects(db_objects)
    db.commit()
    db.close()

    print("Building and saving FAISS index...")
    vectors = np.ascontiguousarray(embeddings, dtype="float32")
    object_ids = np.array([r["id"] for r in valid_records], dtype="int64")

    index = faiss.IndexIDMap2(faiss.IndexFlatIP(512))
    index.add_with_ids(vectors, object_ids)
    faiss.write_index(index, "artifacts/objects.faiss")

    with open("artifacts/index_meta.json", "w") as f:
        json.dump({
            "model_id": CLIP_MODEL_ID,
            "vector_dim": 512,
            "num_vectors": int(index.ntotal),
            "metric": "cosine_similarity_via_inner_product"
        }, f, indent=2)

    scores, ids = index.search(vectors[:1], 5)
    assert ids[0][0] == object_ids[0], "Self-retrieval check failed!"
    print(f"\nSUCCESS! Indexed {index.ntotal} vectors.")
    print(f"Checkpoint passed: Object ID {object_ids[0]} retrieved itself at rank 1 (score={scores[0][0]:.4f}).")

if __name__ == "__main__":
    main()
