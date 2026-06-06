import os
from flask import Blueprint, render_template, request

from catalog import (
    BASE_DIR,
    get_featured_products,
    load_products,
    ensure_uid_metadata_index,
    find_product_and_category,
    UID_METADATA,
)
from utils.reviews import generate_sample_reviews


bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    categories = [f for f in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, f))]
    featured = get_featured_products(12)
    return render_template("index.html", categories=categories, featured=featured)


@bp.route("/search")
def search():
    query = request.args.get('q', '').strip()
    if not query:
        return render_template("search_results.html", products=[], query="")

    ensure_uid_metadata_index()
    products = []
    seen_u_ids = set()
    seen_names = set()

    for category in os.listdir(BASE_DIR):
        category_path = os.path.join(BASE_DIR, category)
        if not os.path.isdir(category_path):
            continue

        images_dir = os.path.join(category_path, "images")
        if os.path.isdir(images_dir):
            for date_folder in os.listdir(images_dir):
                for fname in os.listdir(os.path.join(images_dir, date_folder)):
                    if not fname.lower().endswith(".jpg"):
                        continue
                    u_id = os.path.splitext(fname)[0]
                    if u_id in seen_u_ids:
                        continue

                    meta = UID_METADATA.get(u_id, {})
                    search_name = meta.get("name", u_id)
                    search_text = f"{search_name} {u_id}".lower()
                    if query.lower() not in search_text:
                        continue

                    normalized_name = " ".join(str(search_name).lower().split())
                    if normalized_name in seen_names:
                        continue

                    possible_path = os.path.join(images_dir, date_folder, fname)
                    relative_path_under_static = os.path.relpath(
                        possible_path, start=BASE_DIR
                    ).replace("\\", "/")
                    img_path = bp.url_for("static", filename=relative_path_under_static)

                    products.append({
                        "u_id": u_id,
                        "name": search_name,
                        "image": img_path,
                        "offer_price": meta.get("offer_price"),
                        "rating": meta.get("rating"),
                        "category": category,
                    })
                    seen_u_ids.add(u_id)
                    seen_names.add(normalized_name)

        for sub in os.listdir(category_path):
            sub_path = os.path.join(category_path, sub)
            if not os.path.isdir(sub_path):
                continue
            images_dir = os.path.join(sub_path, "images")
            if os.path.isdir(images_dir):
                for date_folder in os.listdir(images_dir):
                    for fname in os.listdir(os.path.join(images_dir, date_folder)):
                        if not fname.lower().endswith(".jpg"):
                            continue
                        u_id = os.path.splitext(fname)[0]
                        if u_id in seen_u_ids:
                            continue

                        meta = UID_METADATA.get(u_id, {})
                        search_name = meta.get("name", u_id)
                        search_text = f"{search_name} {u_id}".lower()
                        if query.lower() not in search_text:
                            continue

                        normalized_name = " ".join(str(search_name).lower().split())
                        if normalized_name in seen_names:
                            continue

                        possible_path = os.path.join(images_dir, date_folder, fname)
                        relative_path_under_static = os.path.relpath(
                            possible_path, start=BASE_DIR
                        ).replace("\\", "/")
                        img_path = bp.url_for("static", filename=relative_path_under_static)

                        products.append({
                            "u_id": u_id,
                            "name": search_name,
                            "image": img_path,
                            "offer_price": meta.get("offer_price"),
                            "rating": meta.get("rating"),
                            "category": category,
                        })
                        seen_u_ids.add(u_id)
                        seen_names.add(normalized_name)

    return render_template("search_results.html", products=products, query=query)


@bp.route("/<category>")
def show_category(category):
    query = request.args.get('q', '').strip()
    products = load_products(category, query)
    return render_template("products.html", products=products, category=category, query=query)


@bp.route("/product/<u_id>")
def product_detail(u_id):
    product, found_category = find_product_and_category(u_id)
    if not product:
        return "Product not found", 404

    csv_reviews = UID_METADATA.get(product.get("u_id"), {}).get("reviews")
    if csv_reviews:
        product_reviews = csv_reviews
    else:
        product_reviews = generate_sample_reviews(product.get("u_id"), product.get("name"), product.get("rating"))

    return render_template("product_detail.html", product=product, category=found_category, reviews=product_reviews)


@bp.route("/compare")
def compare_products():
    product1_id = request.args.get('product1')
    product2_id = request.args.get('product2')
    
    product1 = None
    product2 = None
    category1 = None
    category2 = None
    
    if product1_id:
        product1, category1 = find_product_and_category(product1_id)
    if product2_id:
        product2, category2 = find_product_and_category(product2_id)
    
    return render_template("compare.html", 
                         product1=product1, product2=product2,
                         category1=category1, category2=category2)


@bp.route("/add-to-compare/<u_id>")
def add_to_compare(u_id):
    # This will be handled by JavaScript to manage comparison state
    return {"status": "success", "product_id": u_id}


