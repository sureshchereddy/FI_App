from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import GarmentImage
from schemas import AnnotationUpdate, ImageResponse

router = APIRouter()


@router.patch("/{image_id}/annotations", response_model=ImageResponse)
def update_annotations(
    image_id: int,
    annotation: AnnotationUpdate,
    db: Session = Depends(get_db),
):
    image = db.query(GarmentImage).filter(GarmentImage.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    if annotation.user_tags is not None:
        image.user_tags = annotation.user_tags
    if annotation.user_notes is not None:
        image.user_notes = annotation.user_notes
    if annotation.user_observations is not None:
        image.user_observations = annotation.user_observations

    db.commit()
    db.refresh(image)
    return image
