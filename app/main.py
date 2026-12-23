from io import BytesIO
from pathlib import Path
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from app.search_engine import VisualSearchEngine
from fastapi.responses import HTMLResponse
from app.ui import HTML_PAGE
app = FastAPI(title="Visual Object Search")
crops_dir = Path("data/crops")
crops_dir.mkdir(parents=True, exist_ok=True)
app.mount("/crops", StaticFiles(directory=str(crops_dir)), name="crops")
engine = VisualSearchEngine()
def format_crop_url (crop_path: str) -> str:
    filename = Path(crop_path).name
    return f"/crops/{filename}"

@app.get("/api/search/text")
def search_text(q: str, top_k: int = 12):
    items = engine._search_by_text(q, top_k=top_k)
    for item in items:
        item["crop_url"] = format_crop_url(item["crop_path"])
    return {"query": q, "results": items}

@app.post("/api/search/image")
async def search_image(file: UploadFile = File(...), top_k: int = 12):
    content = await file.read()
    image = Image.open(BytesIO(content)).convert("RGB")
    items = engine._search_by_image(image, top_k=top_k)
    for item in items:
        item["crop_url"] = format_crop_url(item["crop_path"])
    return {"filename": file.filename, "results": items} 

from fastapi.responses import HTMLResponse
from app.ui import HTML_PAGE

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE