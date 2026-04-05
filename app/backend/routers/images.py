import datetime
import shutil
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models import GarmentImage
from schemas import ImageResponse
from services.ai_classifier import classify_image

router = APIRouter()

UPLOAD_DIR = Path("uploads")

_ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.post("", response_model=ImageResponse, status_code=201)
async def upload_image(
    file: UploadFile = File(...),
    designer: str = Form(default="default"),
    year: Optional[int] = Form(default=None),
    month: Optional[int] = Form(default=None),
    db: Session = Depends(get_db),
):
    if file.content_type not in _ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG, or WebP images are supported.",
        )

    ext = Path(file.filename).suffix.lower() if file.filename else ".jpg"
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = UPLOAD_DIR / unique_name

    with file_path.open("wb") as dst:
        shutil.copyfileobj(file.file, dst)

    try:
        attrs = classify_image(str(file_path))
    except Exception as exc:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=502, detail=f"AI classification failed: {exc}"
        )

    now = datetime.datetime.utcnow()
    image = GarmentImage(
        filename=file.filename or unique_name,
        file_path=f"/uploads/{unique_name}",
        designer=designer,
        year=year if year is not None else now.year,
        month=month if month is not None else now.month,
        user_tags=[],
        user_notes="",
        user_observations="",
        description=attrs.get("description"),
        garment_type=attrs.get("garment_type"),
        style=attrs.get("style"),
        material=attrs.get("material"),
        color_palette=attrs.get("color_palette"),
        pattern=attrs.get("pattern"),
        season=attrs.get("season"),
        occasion=attrs.get("occasion"),
        consumer_profile=attrs.get("consumer_profile"),
        trend_notes=attrs.get("trend_notes"),
        continent=attrs.get("continent"),
        country=attrs.get("country"),
        city=attrs.get("city"),
        ai_raw=attrs.get("ai_raw"),
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


@router.get("", response_model=List[ImageResponse])
def list_images(
    garment_type: Optional[str] = Query(None),
    style: Optional[str] = Query(None),
    material: Optional[str] = Query(None),
    pattern: Optional[str] = Query(None),
    season: Optional[str] = Query(None),
    occasion: Optional[str] = Query(None),
    consumer_profile: Optional[str] = Query(None),
    continent: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None),
    designer: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(GarmentImage)

    active_filters = {
        "garment_type": garment_type,
        "style": style,
        "material": material,
        "pattern": pattern,
        "season": season,
        "occasion": occasion,
        "consumer_profile": consumer_profile,
        "continent": continent,
        "country": country,
        "city": city,
        "year": year,
        "month": month,
        "designer": designer,
    }

    for field, value in active_filters.items():
        if value is not None:
            query = query.filter(getattr(GarmentImage, field) == value)

    return query.order_by(GarmentImage.uploaded_at.desc()).all()


@router.get("/{image_id}", response_model=ImageResponse)
def get_image(image_id: int, db: Session = Depends(get_db)):
    image = db.query(GarmentImage).filter(GarmentImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    return image


@router.delete("/{image_id}", status_code=204)
def delete_image(image_id: int, db: Session = Depends(get_db)):
    image = db.query(GarmentImage).filter(GarmentImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    file_path = Path("." + image.file_path)
    file_path.unlink(missing_ok=True)
    db.delete(image)
    db.commit()
