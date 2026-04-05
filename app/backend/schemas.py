from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class AnnotationUpdate(BaseModel):
    user_tags: Optional[List[str]] = None
    user_notes: Optional[str] = None
    user_observations: Optional[str] = None


class ImageResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    uploaded_at: datetime
    designer: Optional[str]

    # AI fields
    description: Optional[str]
    garment_type: Optional[str]
    style: Optional[str]
    material: Optional[str]
    color_palette: Optional[List[str]]
    pattern: Optional[str]
    season: Optional[str]
    occasion: Optional[str]
    consumer_profile: Optional[str]
    trend_notes: Optional[str]
    continent: Optional[str]
    country: Optional[str]
    city: Optional[str]
    year: Optional[int]
    month: Optional[int]

    # Annotation fields (designer-authored)
    user_tags: Optional[List[str]]
    user_notes: Optional[str]
    user_observations: Optional[str]

    model_config = ConfigDict(from_attributes=True)


class FilterOptions(BaseModel):
    garment_types: List[str]
    styles: List[str]
    materials: List[str]
    patterns: List[str]
    seasons: List[str]
    occasions: List[str]
    consumer_profiles: List[str]
    continents: List[str]
    countries: List[str]
    cities: List[str]
    years: List[int]
    designers: List[str]
