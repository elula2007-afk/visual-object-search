# Visual Object Search

A visual object search engine over cropped COCO objects (~10,000 objects from COCO `val2017`, 5,000 images across 80 categories) using free-text queries (`GET /api/search/text`) or image uploads (`POST /api/search/image`). Objects are cropped with YOLO, embedded with CLIP (inference only), indexed with FAISS, stored with metadata in SQLite, and served via FastAPI.

## Architecture & Tech Stack
- **Detection & Cropping:** Ultralytics YOLO (`yolo11n.pt`)
- **Embeddings:** CLIP (`open-clip-torch`, inference only)
- **Vector Index:** FAISS (`artifacts/objects.faiss` + `artifacts/index_meta.json`)
- **Database:** SQLite (`artifacts/objects.db`)
- **API & UI:** FastAPI + Uvicorn (`app/main.py`)

## Repository Layout
- `app/` — FastAPI backend, endpoints, and web UI
- `scripts/` — Data preparation, detection, and index-building scripts (`build_index.py`, `test_detect.py`)
- `artifacts/` — FAISS index (`objects.faiss`), metadata (`index_meta.json`), and SQLite DB (`objects.db`)
- `storage/` — Runtime-generated or served cropped images
- `yolo11n.pt` — YOLO model weights
- `data/` — Raw COCO dataset & large files (ignored via `.gitignore`, ~1.6G locally)
- `requirements.txt` — Python dependencies

## Setup & Installation
1. Clone the repository and enter the project directory:
   ```bash
   git clone <YOUR_REPO_URL>
   cd visual-object-search
   ```
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Database & Index Setup
### Option A: Use prebuilt artifacts
Verify that `artifacts/objects.faiss`, `artifacts/index_meta.json`, and `artifacts/objects.db` exist. Place any required COCO `val2017` files under `data/` (or mount them via external storage) according to the paths expected in `scripts/` and `app/`.

### Option B: Build the database and FAISS index from scratch
1. Download COCO `val2017` images (5,000 images) into `data/`.
2. Run the index-building script (check `scripts/build_index.py` and `scripts/test_detect.py` for exact flags/paths):
   ```bash
   KMP_DUPLICATE_LIB_OK=TRUE OMP_NUM_THREADS=1 python scripts/build_index.py
   ```

## Running the App (Example Run)
```bash
KMP_DUPLICATE_LIB_OK=TRUE OMP_NUM_THREADS=1 .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Wait for `Application startup complete.`, then open `[http://127.0.0.1:8000](http://127.0.0.1:8000)`.

### Environment Variables
- `KMP_DUPLICATE_LIB_OK=TRUE` — Mitigates OpenMP runtime conflicts on macOS.
- `OMP_NUM_THREADS=1` — Prevents CPU thread deadlocks/contention during inference.
- `HF_TOKEN` — Optional Hugging Face Hub token for faster model downloads.

## Example API Usage
### Text search
```bash
curl -s ״http://127.0.0.1:8000/api/search/text?q=bicycle&top_k=5"
```

### Image search
```bash
curl -s -X POST "http://127.0.0.1:8000/api/search/image" \
  -F "file=@docs/ui-text-search.png" \
  -F "top_k=5"
```

## Sample Screenshots
Add 2–3 screenshots under `docs/` and reference them here:
- Text search UI: ![Text Search](docs/ui-text-search.png)
- Image search UI: ![Image Search](docs/ui-image-search.png)

## Docker (Optional)
```bash
docker build -t visual-object-search .
docker run --rm -p 8000:8000 visual-object-search
```

## Known Limitations
- `data/` is excluded from Git (~1.6G locally), so full raw-data reproduction requires downloading COCO `val2017` separately.
- CPU inference can be slow on first startup/image query; keep `OMP_NUM_THREADS=1` and allow sufficient RAM.
