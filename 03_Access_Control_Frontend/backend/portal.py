"""Run from backend: python -m uvicorn portal:app --reload"""
from pathlib import Path
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from main import app

web = Path(__file__).resolve().parents[1] / "frontend"
if not (web / "index.html").is_file():
    raise RuntimeError("Place frontend/index.html alongside the backend folder.")

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/app/")

app.mount("/app", StaticFiles(directory=web, html=True), name="portal")
