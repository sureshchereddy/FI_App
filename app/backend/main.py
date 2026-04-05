from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from database import engine
import models
from routers import images, annotations, filters, search

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fashion Inspiration App", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

app.include_router(images.router, prefix="/api/images", tags=["images"])
app.include_router(annotations.router, prefix="/api/images", tags=["annotations"])
app.include_router(filters.router, prefix="/api/filters", tags=["filters"])
app.include_router(search.router, prefix="/api/search", tags=["search"])


@app.get("/health")
def health():
    return {"status": "ok"}
