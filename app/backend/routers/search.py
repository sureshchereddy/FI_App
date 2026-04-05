from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import cast, String, or_
from sqlalchemy.orm import Session

from database import get_db
from models import GarmentImage
from schemas import ImageResponse

router = APIRouter()


@router.get("", response_model=List[ImageResponse])
def search_images(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    """
    Full-text search across AI description, trend notes, user notes,
    user observations, and user tags.
    """
    like_q = f"%{q}%"
    results = (
        db.query(GarmentImage)
        .filter(
            or_(
                GarmentImage.description.ilike(like_q),
                GarmentImage.trend_notes.ilike(like_q),
                GarmentImage.user_notes.ilike(like_q),
                GarmentImage.user_observations.ilike(like_q),
                cast(GarmentImage.user_tags, String).ilike(like_q),
            )
        )
        .order_by(GarmentImage.uploaded_at.desc())
        .all()
    )
    return results
