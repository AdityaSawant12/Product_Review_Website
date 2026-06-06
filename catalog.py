import os
import json
from typing import Dict, Any, List, Optional, Tuple

import pandas as pd
from flask import url_for


# Path to your dataset inside project static folder
BASE_DIR = os.path.join(os.path.dirname(__file__), "static")

# Global index of u_id -> basic metadata from all CSVs
UID_METADATA: Dict[str, Dict[str, Any]] = {}


def ensure_uid_metadata_index() -> None:
    global UID_METADATA
    if UID_METADATA:
        return
    for root, _dirs, files in os.walk(BASE_DIR):
        for fname in files:
            if not fname.endswith('.csv'):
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
                if u_id not in UID_METADATA:
                    UID_METADATA[u_id] = {
                        "name": str(row.get("name", "")).strip(),
                        "offer_price": row.get("offer_price"),
                        "rating": row.get("rating"),
                        "description": str(row.get("description", "")).strip(),
                        "original_price": row.get("original_price"),
                        "off_now": str(row.get("off_now", "")).strip(),
                        "total_ratings": row.get("total_ratings"),
                        "total_reviews": row.get("total_reviews"),
                        "reviews": None,
                    }
                if "reviews" in row and pd.notna(row["reviews"]):
                    try:
                        UID_METADATA[u_id]["reviews"] = json.loads(row["reviews"]) if isinstance(row["reviews"], str) else row["reviews"]
                    except Exception:
                        UID_METADATA[u_id]["reviews"] = None


def load_products(category: str, query: str = "") -> List[Dict[str, Any]]:
    ensure_uid_metadata_index()
    category_path = os.path.join(BASE_DIR, category)

    products: List[Dict[str, Any]] = []
    seen_u_ids = set()
    seen_names = set()

    category_has_direct_csvs = os.path.isdir(category_path) and any(
        entry.endswith(".csv") for entry in os.listdir(category_path)
    )
    category_has_direct_images = os.path.isdir(os.path.join(category_path, "images"))

    directories_to_scan: List[str] = []
    if category_has_direct_csvs or category_has_direct_images:
        directories_to_scan.append(category_path)
    else:
        if os.path.isdir(category_path):
            for sub in os.listdir(category_path):
                sub_path = os.path.join(category_path, sub)
                if os.path.isdir(sub_path):
                    directories_to_scan.append(sub_path)

    for dir_path in directories_to_scan:
        images_dir = os.path.join(dir_path, "images")
        found_csv_in_dir = False

        for entry in os.listdir(dir_path):
            if not entry.endswith(".csv"):
                continue
            found_csv_in_dir = True
            csv_path = os.path.join(dir_path, entry)
            try:
                df = pd.read_csv(csv_path)
            except Exception:
                continue

            for _idx, row in df.iterrows():
                u_id = str(row.get("u_id", "")).strip()
                name = str(row.get("name", "")).strip()
                if not u_id or not name or u_id in seen_u_ids:
                    continue

                if query:
                    search_text = f"{name} {u_id}".lower()
                    if query.lower() not in search_text:
                        continue

                normalized_name = " ".join(name.lower().split())
                if normalized_name in seen_names:
                    continue

                img_path: Optional[str] = None
                if os.path.isdir(images_dir):
                    for date_folder in os.listdir(images_dir):
                        possible_path = os.path.join(images_dir, date_folder, f"{u_id}.jpg")
                        if os.path.exists(possible_path):
                            relative_path_under_static = os.path.relpath(
                                possible_path, start=BASE_DIR
                            ).replace("\\", "/")
                            img_path = url_for("static", filename=relative_path_under_static)
                            break

                products.append({
                    "u_id": u_id,
                    "name": name,
                    "image": img_path,
                    "offer_price": row.get("offer_price"),
                    "rating": row.get("rating"),
                })
                seen_u_ids.add(u_id)
                seen_names.add(normalized_name)

        if not found_csv_in_dir and os.path.isdir(images_dir):
            for date_folder in os.listdir(images_dir):
                date_dir = os.path.join(images_dir, date_folder)
                if not os.path.isdir(date_dir):
                    continue
                for fname in os.listdir(date_dir):
                    if not fname.lower().endswith(".jpg"):
                        continue
                    u_id = os.path.splitext(fname)[0]
                    if u_id in seen_u_ids:
                        continue

                    meta = UID_METADATA.get(u_id, {})
                    search_name = meta.get("name", u_id)
                    if query:
                        search_text = f"{search_name} {u_id}".lower()
                        if query.lower() not in search_text:
                            continue

                    normalized_name = " ".join(str(search_name).lower().split())
                    if normalized_name in seen_names:
                        continue

                    relative_path_under_static = os.path.relpath(
                        os.path.join(date_dir, fname), start=BASE_DIR
                    ).replace("\\", "/")
                    img_path = url_for("static", filename=relative_path_under_static)
                    products.append({
                        "u_id": u_id,
                        "name": search_name,
                        "image": img_path,
                        "offer_price": meta.get("offer_price"),
                        "rating": meta.get("rating"),
                    })
                    seen_u_ids.add(u_id)
                    seen_names.add(normalized_name)

    return products


def get_featured_products(max_items: int = 12) -> List[Dict[str, Any]]:
    ensure_uid_metadata_index()
    products: List[Dict[str, Any]] = []
    seen_u_ids = set()
    seen_names = set()

    for category in os.listdir(BASE_DIR):
        if len(products) >= max_items:
            break
        category_path = os.path.join(BASE_DIR, category)
        if not os.path.isdir(category_path):
            continue

        images_dirs: List[str] = []
        direct_images = os.path.join(category_path, "images")
        if os.path.isdir(direct_images):
            images_dirs.append(direct_images)
        for sub in os.listdir(category_path):
            sub_path = os.path.join(category_path, sub)
            if os.path.isdir(sub_path):
                sub_images = os.path.join(sub_path, "images")
                if os.path.isdir(sub_images):
                    images_dirs.append(sub_images)

        for images_dir in images_dirs:
            if len(products) >= max_items:
                break
            for date_folder in os.listdir(images_dir):
                date_dir = os.path.join(images_dir, date_folder)
                if not os.path.isdir(date_dir):
                    continue
                for fname in os.listdir(date_dir):
                    if len(products) >= max_items:
                        break
                    if not fname.lower().endswith('.jpg'):
                        continue
                    u_id = os.path.splitext(fname)[0]
                    if u_id in seen_u_ids:
                        continue
                    meta = UID_METADATA.get(u_id, {})
                    name = meta.get('name') or u_id
                    normalized_name = " ".join(str(name).lower().split())
                    if normalized_name in seen_names:
                        continue
                    relative_path_under_static = os.path.relpath(
                        os.path.join(date_dir, fname), start=BASE_DIR
                    ).replace("\\", "/")
                    img_path = url_for('static', filename=relative_path_under_static)
                    products.append({
                        'u_id': u_id,
                        'name': name,
                        'image': img_path,
                        'offer_price': meta.get('offer_price'),
                        'rating': meta.get('rating'),
                        'category': category,
                    })
                    seen_u_ids.add(u_id)
                    seen_names.add(normalized_name)
                    if len(products) >= max_items:
                        break
    return products


def find_product_and_category(u_id: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    ensure_uid_metadata_index()
    product = None
    found_category: Optional[str] = None

    for category in os.listdir(BASE_DIR):
        category_path = os.path.join(BASE_DIR, category)
        if not os.path.isdir(category_path):
            continue

        images_dir = os.path.join(category_path, "images")
        if os.path.isdir(images_dir):
            for date_folder in os.listdir(images_dir):
                possible_path = os.path.join(images_dir, date_folder, f"{u_id}.jpg")
                if os.path.exists(possible_path):
                    relative_path_under_static = os.path.relpath(
                        possible_path, start=BASE_DIR
                    ).replace("\\", "/")
                    img_path = url_for("static", filename=relative_path_under_static)
                    meta = UID_METADATA.get(u_id, {})
                    product = {
                        "u_id": u_id,
                        "name": meta.get("name") or u_id,
                        "image": img_path,
                        "offer_price": meta.get("offer_price"),
                        "rating": meta.get("rating"),
                        "description": meta.get("description", ""),
                        "original_price": meta.get("original_price"),
                        "off_now": meta.get("off_now"),
                        "total_ratings": meta.get("total_ratings"),
                        "total_reviews": meta.get("total_reviews"),
                    }
                    found_category = category
                    break

        if not product:
            for sub in os.listdir(category_path):
                sub_path = os.path.join(category_path, sub)
                if not os.path.isdir(sub_path):
                    continue
                images_dir = os.path.join(sub_path, "images")
                if os.path.isdir(images_dir):
                    for date_folder in os.listdir(images_dir):
                        possible_path = os.path.join(images_dir, date_folder, f"{u_id}.jpg")
                        if os.path.exists(possible_path):
                            relative_path_under_static = os.path.relpath(
                                possible_path, start=BASE_DIR
                            ).replace("\\", "/")
                            img_path = url_for("static", filename=relative_path_under_static)
                            meta = UID_METADATA.get(u_id, {})
                            product = {
                                "u_id": u_id,
                                "name": meta.get("name") or u_id,
                                "image": img_path,
                                "offer_price": meta.get("offer_price"),
                                "rating": meta.get("rating"),
                                "description": meta.get("description", ""),
                                "original_price": meta.get("original_price"),
                                "off_now": meta.get("off_now"),
                                "total_ratings": meta.get("total_ratings"),
                                "total_reviews": meta.get("total_reviews"),
                            }
                            found_category = category
                            break
                if product:
                    break
        if product:
            break

    return product, found_category


