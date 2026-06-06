import os
import json
import csv
from typing import Dict, Any, List

import pandas as pd

from utils.reviews import generate_sample_reviews


PROJECT_DIR = os.path.dirname(__file__)
STATIC_DIR = os.path.join(PROJECT_DIR, "static")
OUTPUT_CSV = os.path.join(PROJECT_DIR, "reviews.csv")


def build_uid_index() -> Dict[str, Dict[str, Any]]:
    uid_index: Dict[str, Dict[str, Any]] = {}

    for root, _dirs, files in os.walk(STATIC_DIR):
        for fname in files:
            if not fname.endswith(".csv"):
                continue
            csv_path = os.path.join(root, fname)
            try:
                df = pd.read_csv(csv_path)
            except Exception:
                continue

            for _idx, row in df.iterrows():
                u_id = str(row.get("u_id", "")).strip()
                if not u_id:
                    continue
                if u_id not in uid_index:
                    uid_index[u_id] = {
                        "name": str(row.get("name", "")).strip(),
                        "rating": row.get("rating"),
                        "reviews": None,
                    }

                # Capture reviews if present
                if "reviews" in row and pd.notna(row["reviews"]):
                    value = row["reviews"]
                    parsed = None
                    if isinstance(value, str):
                        try:
                            parsed = json.loads(value)
                        except Exception:
                            parsed = None
                    elif isinstance(value, list):
                        parsed = value
                    uid_index[u_id]["reviews"] = parsed

    return uid_index


def normalize_reviews(u_id: str, name: str, rating: Any, reviews_raw: Any) -> List[Dict[str, Any]]:
    if not reviews_raw:
        return generate_sample_reviews(u_id, name, rating)

    # Expecting list of dicts with keys like author/text/stars/sentiment
    normalized: List[Dict[str, Any]] = []
    if isinstance(reviews_raw, list):
        for r in reviews_raw:
            if not isinstance(r, dict):
                continue
            normalized.append(
                {
                    "author": str(r.get("author", "")).strip(),
                    "text": str(r.get("text", "")).strip(),
                    "stars": r.get("stars"),
                    "sentiment": str(r.get("sentiment", "")).strip(),
                }
            )
    return normalized or generate_sample_reviews(u_id, name, rating)


def write_reviews_csv(uid_index: Dict[str, Dict[str, Any]], output_csv: str) -> None:
    fieldnames = [
        "u_id",
        "name",
        "author",
        "text",
        "stars",
        "sentiment",
    ]
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for u_id, meta in uid_index.items():
            name = meta.get("name") or u_id
            rating = meta.get("rating")
            reviews = normalize_reviews(u_id, name, rating, meta.get("reviews"))
            for r in reviews:
                writer.writerow(
                    {
                        "u_id": u_id,
                        "name": name,
                        "author": r.get("author"),
                        "text": r.get("text"),
                        "stars": r.get("stars"),
                        "sentiment": r.get("sentiment"),
                    }
                )


def main() -> None:
    uid_index = build_uid_index()
    write_reviews_csv(uid_index, OUTPUT_CSV)
    print(f"Wrote {OUTPUT_CSV} with {sum(len(normalize_reviews(u, m.get('name') or u, m.get('rating'), m.get('reviews'))) for u, m in uid_index.items())} reviews across {len(uid_index)} products.")


if __name__ == "__main__":
    main()


