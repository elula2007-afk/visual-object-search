# Visual Object Search

A visual object search engine that retrieves similar objects from a COCO-based dataset (around 10,000 cropped objects from COCO `val2017`) using free-text queries or image uploads. Objects are detected and cropped with YOLO, embedded with CLIP (inference only), indexed with FAISS, stored with metadata in SQLite, and served via a FastAPI backend and web UI.

## Project Structure
- `app/` — FastAPI server, API endpoints (`GET /api/search/text`, `POST /api/search/image`), and web UI.
- `artifacts/` — FAISS index (`objects.faiss`), metadata (`index_meta.json`), and SQLite database (`objects.db`).
- `scripts/` — Data preparation, detection, and index-building scripts.
- `storage/` — Runtime-generated or served files (such as cropped objects).
- `yolo11n.pt` — YOLO model weights used for object cropping.
- `data/` — Large raw COCO dataset files (ignored in `.gitignore`, not pushed to Git).

## Local Setup & Run
From the project root with the virtual environment (`.venv`) installed:

```bash
KMP_DUPLICATE_LIB_OK=TRUE OMP_NUM_THREADS=1 /Users/lhzwrp/visual-object-search/.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000