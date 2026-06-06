import os
import json
import pandas as pd
import sys

# Ensure relative imports if run from project root
PROJECT_DIR = os.path.dirname(os.path.dirname(__file__))
STATIC_DIR = os.path.join(PROJECT_DIR, 'static')

# Add parent to sys.path for importing utils
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from utils.reviews import generate_sample_reviews


def process_csv(csv_path: str) -> None:
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"[SKIP] Failed to read {csv_path}: {e}")
        return

    # Ensure u_id column exists
    if 'u_id' not in df.columns:
        print(f"[SKIP] No u_id column in {csv_path}")
        return

    # Create or overwrite reviews column with generated JSON
    reviews_data = []
    for _, row in df.iterrows():
        u_id = str(row.get('u_id', '')).strip()
        if not u_id:
            reviews_data.append(None)
            continue
        name = str(row.get('name', '')).strip()
        rating = row.get('rating')
        reviews = generate_sample_reviews(u_id, name or 'This product', rating)
        reviews_data.append(json.dumps(reviews, ensure_ascii=False))

    df['reviews'] = reviews_data

    try:
        df.to_csv(csv_path, index=False)
        print(f"[OK] Wrote reviews to {csv_path}")
    except Exception as e:
        print(f"[FAIL] Could not write {csv_path}: {e}")


def main():
    # Walk all CSVs under static/
    for root, _dirs, files in os.walk(STATIC_DIR):
        for fname in files:
            if not fname.endswith('.csv'):
                continue
            process_csv(os.path.join(root, fname))


if __name__ == '__main__':
    main()
