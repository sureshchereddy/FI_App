import json
import pytest
from services.ai_classifier import parse_classification_response


def _make_raw(description="A silk red dress", attrs_override=None):
    attrs = {
        "garment_type": "dress",
        "style": "formal",
        "material": "silk",
        "color_palette": ["red", "black"],
        "pattern": "solid",
        "season": "fall/winter",
        "occasion": "evening",
        "consumer_profile": "young adult",
        "trend_notes": "Bold and elegant.",
        "location_context": {"continent": "Europe", "country": "France", "city": "Paris"},
    }
    if attrs_override:
        attrs.update(attrs_override)
    return json.dumps({"description": description, "attributes": attrs})


class TestParseClassificationResponse:
    def test_basic_parsing(self):
        result = parse_classification_response(_make_raw())
        assert result["garment_type"] == "dress"
        assert result["material"] == "silk"
        assert result["color_palette"] == ["red", "black"]
        assert result["continent"] == "Europe"
        assert result["country"] == "France"
        assert result["city"] == "Paris"
        assert result["description"] == "A silk red dress"

    def test_strips_markdown_fences(self):
        raw = "```json\n" + _make_raw() + "\n```"
        result = parse_classification_response(raw)
        assert result["garment_type"] == "dress"

    def test_unknown_location_returned_as_none(self):
        raw = _make_raw(
            attrs_override={
                "location_context": {
                    "continent": "unknown",
                    "country": "unknown",
                    "city": "unknown",
                }
            }
        )
        result = parse_classification_response(raw)
        # "unknown" values should be kept as-is in parsed output
        # (filtering happens at the filter endpoint)
        assert result["continent"] == "unknown"

    def test_missing_location_context(self):
        attrs = {
            "garment_type": "jacket",
            "style": "casual",
            "material": "denim",
            "color_palette": ["blue"],
            "pattern": "solid",
            "season": "all-season",
            "occasion": "casual",
            "consumer_profile": "teen",
            "trend_notes": "Classic.",
        }
        raw = json.dumps({"description": "A denim jacket", "attributes": attrs})
        result = parse_classification_response(raw)
        assert result["continent"] is None
        assert result["country"] is None
        assert result["city"] is None

    def test_invalid_json_raises(self):
        with pytest.raises((ValueError, json.JSONDecodeError)):
            parse_classification_response("not json at all")

    def test_color_palette_missing_returns_empty_list(self):
        attrs = {
            "garment_type": "shirt",
            "style": "casual",
            "material": "cotton",
            "pattern": "striped",
            "season": "spring/summer",
            "occasion": "casual",
            "consumer_profile": "professional",
            "trend_notes": "Timeless.",
            "location_context": {},
        }
        raw = json.dumps({"description": "A cotton shirt", "attributes": attrs})
        result = parse_classification_response(raw)
        assert result["color_palette"] == []
