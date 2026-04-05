import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON, Text

from database import Base


class GarmentImage(Base):
    __tablename__ = "garment_images"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)
    designer = Column(String, default="default", index=True)

    # AI-generated description
    description = Column(Text)

    # AI-generated structured attributes
    garment_type = Column(String, index=True)
    style = Column(String, index=True)
    material = Column(String, index=True)
    color_palette = Column(JSON)  # list of color strings
    pattern = Column(String, index=True)
    season = Column(String, index=True)
    occasion = Column(String, index=True)
    consumer_profile = Column(String, index=True)
    trend_notes = Column(Text)

    # Location context (AI-inferred)
    continent = Column(String, index=True)
    country = Column(String, index=True)
    city = Column(String, index=True)

    # Time context
    year = Column(Integer, index=True)
    month = Column(Integer, index=True)

    # Full AI response for reference
    ai_raw = Column(JSON)

    # Designer annotations — clearly separate from AI output
    user_tags = Column(JSON, default=list)
    user_notes = Column(Text, default="")
    user_observations = Column(Text, default="")
