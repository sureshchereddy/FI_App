import base64
import json
import re
import os
from pathlib import Path

import openai
from dotenv import load_dotenv

load_dotenv()

_client = None


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        _client = openai.OpenAI(api_key=api_key)
    return _client

CLASSIFICATION_PROMPT = """Analyze this fashion/garment image and return a JSON object with exactly two keys:

1. "description": A rich natural-language description of the garment, its context, styling, and notable details.
2. "attributes": A JSON object with these exact fields:
{
  "garment_type": string,       // e.g., dress, jacket, shirt, pants, skirt, coat, suit
  "style": string,              // e.g., casual, formal, streetwear, bohemian, minimalist, vintage
  "material": string,           // e.g., cotton, silk, denim, leather, wool, synthetic, linen
  "color_palette": [string],    // list of 2-5 dominant colors
  "pattern": string,            // e.g., solid, striped, floral, geometric, abstract, checkered
  "season": string,             // e.g., spring/summer, fall/winter, all-season
  "occasion": string,           // e.g., casual, office, evening, beach, sport, formal
  "consumer_profile": string,   // e.g., young adult, professional, teen, luxury, streetwear enthusiast
  "trend_notes": string,        // brief trend observation (1-2 sentences)
  "location_context": {
    "continent": string,        // e.g., Europe, Asia, North America, or "unknown"
    "country": string,          // e.g., France, Japan, or "unknown"
    "city": string              // e.g., Paris, Tokyo, or "unknown"
  }
}

Respond ONLY with the JSON object, no markdown fences or extra text."""

_MIME_MAP = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def _encode_image(image_path: str) -> tuple[str, str]:
    """Return (base64_data, mime_type) for the given image file."""
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    mime = _MIME_MAP.get(Path(image_path).suffix.lower(), "image/jpeg")
    return b64, mime


def classify_image(image_path: str) -> dict:
    """
    Classify a garment image using GPT-4o Vision.
    Returns a dict of parsed attributes or raises on failure.
    """
    b64, mime = _encode_image(image_path)
    response = _get_client().chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": CLASSIFICATION_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime};base64,{b64}",
                            "detail": "high",
                        },
                    },
                ],
            }
        ],
        max_tokens=1000,
        temperature=0,
    )
    raw_text = response.choices[0].message.content.strip()
    return parse_classification_response(raw_text)


def parse_classification_response(raw_text: str) -> dict:
    """
    Parse the raw LLM text into a structured attribute dict.
    Handles markdown code fences if present.
    """
    # Strip markdown code fences
    text = re.sub(r"```(?:json)?\s*", "", raw_text).strip().rstrip("`").strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        # Try to extract a JSON object from surrounding text
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            data = json.loads(match.group())
        else:
            raise ValueError(
                f"Could not parse JSON from model response: {text[:300]}"
            )

    description = data.get("description", "")
    attributes = data.get("attributes", {})
    location = attributes.get("location_context", {})

    return {
        "description": description,
        "garment_type": attributes.get("garment_type"),
        "style": attributes.get("style"),
        "material": attributes.get("material"),
        "color_palette": attributes.get("color_palette") or [],
        "pattern": attributes.get("pattern"),
        "season": attributes.get("season"),
        "occasion": attributes.get("occasion"),
        "consumer_profile": attributes.get("consumer_profile"),
        "trend_notes": attributes.get("trend_notes"),
        "continent": location.get("continent") or None,
        "country": location.get("country") or None,
        "city": location.get("city") or None,
        "ai_raw": data,
    }
