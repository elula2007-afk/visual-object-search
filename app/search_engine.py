import faiss
import numpy as np
import torch
from PIL import Image 
from sqlalchemy.orm import sessionmaker
from transformers import CLIPModel, CLIPProcessor
import torch.nn.functional as F
from storage.models import DetectedObject, get_engine

CLIP_MODEL_ID = "openai/clip-vit-base-patch32"
FAISS_PATH = "artifacts/objects.faiss"
DB_URL = "sqlite:///artifacts/objects.db"
class VisualSearchEngine:
    def __init__(self):
        if torch.backends.mps.is_available():
            self.device = "mps"
        elif torch.cuda.is_available():
            self.device = "cuda"
        else:
            self.device = "cpu"
        self.processor = CLIPProcessor.from_pretrained(CLIP_MODEL_ID)
        self.model = CLIPModel.from_pretrained(CLIP_MODEL_ID).to(self.device)
        self.model.eval()
        self.index = faiss.read_index(FAISS_PATH)
        engine = get_engine(DB_URL)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    def _fetch_records(self, ids: list[int], scores: list[float]) -> list[dict]:
        if not ids:
            return []
        with self.SessionLocal() as session:
            objects = session.query(DetectedObject).filter(DetectedObject.id.in_(ids)).all()
            objects_by_id = {obj.id: obj for obj in objects}
            results = []
            for obj_id, score in zip(ids, scores):
                obj = objects_by_id.get(obj_id)
                if obj:
                    results.append({
                        "id": obj.id,
                        "class_name": obj.class_name,
                        "confidence": round(obj.confidence, 3),
                        "score": round(float(score), 4),
                        "crop_path": obj.crop_path,
                        "image_path": obj.image_path,
                        "bbox": [obj.x1, obj.y1, obj.x2, obj.y2]
                    })
            return results
    def _search_by_text(self, text: str, top_k: int = 12) -> list[dict]:
        user_input = self.processor(text=[text], return_tensors="pt", padding=True).to(self.device)
        with torch.no_grad():
            outputs = self.model.get_text_features(**user_input)
            if not torch.is_tensor(outputs):
                vector = getattr(outputs, "text_embeds", None)
                if vector is None:
                    vector = getattr(outputs, "pooler_output", None)
                if vector is None and hasattr(outputs, "last_hidden_state"):
                    vector = outputs.last_hidden_state[:, 0]
            else:
                vector = outputs
            vector = F.normalize(vector, p=2, dim=-1)
            scores, indices = self.index.search(vector.cpu().numpy(), k=top_k)
            return self._fetch_records(indices[0].tolist(), scores[0].tolist())

    def _search_by_image(self, image: Image.Image, top_k: int = 12) -> list[dict]:
        user_input = self.processor(images=image, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model.get_image_features(**user_input)
            if not torch.is_tensor(outputs):
                vector = getattr(outputs, "image_embeds", None)
                if vector is None:
                    vector = getattr(outputs, "pooler_output", None)
                if vector is None and hasattr(outputs, "last_hidden_state"):
                    vector = outputs.last_hidden_state[:, 0]
            else:
                vector = outputs
            vector = F.normalize(vector, p=2, dim=-1)
            scores, indices = self.index.search(vector.cpu().numpy(), k=top_k)
            return self._fetch_records(indices[0].tolist(), scores[0].tolist())