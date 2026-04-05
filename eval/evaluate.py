#!/usr/bin/env python3
"""
Evaluation script: measures per-attribute accuracy of the AI classifier
against a hand-labeled test set.

Usage:
    python eval/evaluate.py --images-dir eval/test_images --labels eval/labels.json

labels.json format:
[
  {
    "filename": "image001.jpg",
    "expected": {
      "garment_type": "dress",
      "style": "bohemian",
      "material": "cotton",
      "pattern": "floral",
      "occasion": "casual",
      "continent": "Asia"
    }
  },
  ...
]
"""
import argparse
import json
import os
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).parent.parent / "app" / "backend"))
from services.ai_classifier import classify_image

EVALUATED_ATTRS = [
    "garment_type",
    "style",
    "material",
    "pattern",
    "occasion",
    "continent",
]


def evaluate(images_dir: str, labels_file: str) -> None:
    with open(labels_file) as f:
        labels = json.load(f)

    correct = defaultdict(int)
    total = defaultdict(int)
    errors = []

    for item in labels:
        img_path = os.path.join(images_dir, item["filename"])
        if not os.path.exists(img_path):
            print(f"[SKIP] {item['filename']} not found")
            continue

        try:
            result = classify_image(img_path)
        except Exception as exc:
            errors.append((item["filename"], str(exc)))
            print(f"[ERROR] {item['filename']}: {exc}")
            continue

        expected = item["expected"]
        for attr in EVALUATED_ATTRS:
            if attr not in expected:
                continue
            total[attr] += 1
            pred = (result.get(attr) or "").strip().lower()
            exp = expected[attr].strip().lower()
            if pred == exp:
                correct[attr] += 1
            else:
                print(f"  [{item['filename']}] {attr}: expected='{exp}' got='{pred}'")

    print("\n" + "=" * 50)
    print("Per-Attribute Accuracy")
    print("=" * 50)
    overall_c, overall_t = 0, 0
    for attr in EVALUATED_ATTRS:
        t = total[attr]
        c = correct[attr]
        pct = (c / t * 100) if t else 0
        overall_c += c
        overall_t += t
        print(f"  {attr:<20} {c:>3}/{t:<3}  {pct:.1f}%")

    if overall_t:
        print(f"\n  {'OVERALL':<20} {overall_c:>3}/{overall_t:<3}  {overall_c/overall_t*100:.1f}%")

    if errors:
        print(f"\n  {len(errors)} image(s) failed classification — check API key / connectivity.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--images-dir", required=True, help="Directory of test images")
    parser.add_argument("--labels", required=True, help="Path to labels.json")
    args = parser.parse_args()
    evaluate(args.images_dir, args.labels)
