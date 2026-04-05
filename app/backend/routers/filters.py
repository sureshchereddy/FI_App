from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import GarmentImage
from schemas import FilterOptions

router = APIRouter()


def _distinct_values(db: Session, column):
    """Return sorted non-empty, non-'unknown' distinct values for a column."""
    rows = db.query(column).filter(column.isnot(None)).distinct().all()
    return [
        row[0]
        for row in rows
        if row[0] and str(row[0]).lower() not in ("unknown", "")
    ]


@router.get("", response_model=FilterOptions)
def get_filter_options(db: Session = Depends(get_db)):
    return FilterOptions(
        garment_types=sorted(_distinct_values(db, GarmentImage.garment_type)),
        styles=sorted(_distinct_values(db, GarmentImage.style)),
        materials=sorted(_distinct_values(db, GarmentImage.material)),
        patterns=sorted(_distinct_values(db, GarmentImage.pattern)),
        seasons=sorted(_distinct_values(db, GarmentImage.season)),
        occasions=sorted(_distinct_values(db, GarmentImage.occasion)),
        consumer_profiles=sorted(_distinct_values(db, GarmentImage.consumer_profile)),
        continents=sorted(_distinct_values(db, GarmentImage.continent)),
        countries=sorted(_distinct_values(db, GarmentImage.country)),
        cities=sorted(_distinct_values(db, GarmentImage.city)),
        years=sorted(_distinct_values(db, GarmentImage.year)),
        designers=sorted(_distinct_values(db, GarmentImage.designer)),
    )
