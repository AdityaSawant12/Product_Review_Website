# 🛍️ Product Review Website

A full-featured **Flask-based product review and comparison platform** built for electronics — covering mobiles, laptops, tablets, TVs, peripherals, and other electronics. Powered by CSV datasets and static product images, the app offers rich browsing, search, product details, and side-by-side product comparison.

---

## 📸 Features

- 🏠 **Home Page** — Featured products grid with category navigation and a global search bar
- 📂 **Category Browsing** — Browse products by category with optional text filtering
- 🔍 **Search** — Cross-category search indexed against product names and IDs
- 📄 **Product Detail Pages** — Full product info: price, discount, rating, description, and reviews
- 📊 **Product Comparison** — Compare any two products side-by-side with a rich comparison table (price, rating, discount, description, etc.)
- ⭐ **Smart Review System** — Displays stored CSV reviews where available; falls back to deterministic sample review generation per product
- 🖼️ **Image Support** — Products are displayed with their associated images organized by category and date folders

---

## 🗂️ Project Structure

```
reviews-site/
│
├── app.py                     # Flask application entry point
├── routes.py                  # All web route definitions (home, search, category, detail, compare)
├── catalog.py                 # Core catalog logic: product loading, search index, featured products
├── save-reviews.py            # Script to export all product reviews to a flat CSV file
├── requirements.txt           # Python dependencies
│
├── utils/
│   └── reviews.py             # Generates sample reviews for products missing review data
│
├── templates/
│   ├── index.html             # Home page template
│   ├── products.html          # Category/product listing template
│   ├── product_detail.html    # Product detail page template
│   ├── search_results.html    # Search results template
│   └── compare.html           # Product comparison page template
│
├── static/
│   ├── styles.css             # Custom stylesheet
│   ├── reveal.js              # Scroll-reveal animation script
│   ├── mobiles/               # Mobile product images + CSV data
│   ├── laptops/               # Laptop product images + CSV data
│   ├── tablets/               # Tablet product images + CSV data
│   ├── tvs/                   # TV product images + CSV data
│   ├── peripherals/           # Peripheral product images + CSV data
│   └── other_electronics/     # Miscellaneous electronics
│
└── scripts/
    └── add_reviews_to_csvs.py # Utility to merge review data back into product CSVs
```

---

## ⚙️ Tech Stack

| Layer       | Technology                      |
|-------------|---------------------------------|
| Backend     | Python 3.9+, Flask              |
| Templating  | Jinja2 (HTML templates)         |
| Styling     | Bootstrap 5.3, Custom CSS       |
| Data        | pandas (CSV loading & indexing) |
| Frontend    | Vanilla JavaScript, localStorage|

---

## 🚀 Getting Started

### Prerequisites

- Python `3.9` or higher
- `pip` package manager

### 1. Clone the Repository

```bash
git clone https://github.com/AdityaSawant12/Product_Review_Website.git
cd Product_Review_Website
```

### 2. Create & Activate a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5000/
```

---

## 📦 Data Structure

Product data is stored under `static/` in category folders. Each category may contain:

```
static/<category>/
├── images/
│   └── <date-folder>/
│       └── <u_id>.jpg        # Product image named by unique product ID
└── <products>.csv            # CSV with product metadata
```

### CSV Schema

Each product CSV contains these columns:

| Column           | Description                              |
|------------------|------------------------------------------|
| `u_id`           | Unique product identifier                |
| `name`           | Product display name                     |
| `offer_price`    | Current selling price (₹)               |
| `original_price` | Original MRP (₹)                        |
| `off_now`        | Discount percentage/label                |
| `rating`         | Average rating (1–5)                     |
| `total_ratings`  | Number of ratings                        |
| `total_reviews`  | Number of user reviews                   |
| `description`    | Product description                      |
| `reviews`        | JSON-encoded review list (optional)      |

---

## 🔄 Application Routes

| Route                     | Description                                              |
|---------------------------|----------------------------------------------------------|
| `GET /`                   | Home page — featured products + category list            |
| `GET /search?q=<query>`   | Global search across all categories                      |
| `GET /<category>`         | Browse products in a specific category                   |
| `GET /product/<u_id>`     | Product detail page with reviews                         |
| `GET /compare`            | Side-by-side product comparison page                     |
| `GET /add-to-compare/<u_id>` | JSON helper for localStorage comparison management   |

---

## 🧠 How It Works

### Metadata Indexing (`catalog.py`)

On first request, `ensure_uid_metadata_index()` walks all CSVs under `static/` and builds a global in-memory dictionary (`UID_METADATA`) mapping each `u_id` to its metadata. This index is reused for search, product loading, and detail lookups.

### Review System (`utils/reviews.py`)

If a product has no stored review data in its CSV:
- `generate_sample_reviews()` is called with the product's `u_id`, name, and rating
- Reviews are **deterministically generated** using a seeded RNG (so the same product always gets the same sample reviews)
- Output includes positive, negative, and (optionally) neutral reviews with star ratings and sentiment labels

### Product Comparison

- Users add up to 2 products to a comparison list via the **📊 button** on product cards
- Comparison state is persisted in **browser `localStorage`**
- The `/compare` route renders a structured comparison table covering price, discount, rating, total reviews, and description

---

## 🛠️ Utility Scripts

### `save-reviews.py`
Exports all product reviews (stored or generated) to a flat `reviews.csv`:
```bash
python save-reviews.py
```

### `scripts/add_reviews_to_csvs.py`
Merges generated review data back into individual product CSV files.

---

## 🔧 Recommended Improvements

- [ ] Replace global in-memory index with SQLite or Redis for scalability
- [ ] Add pagination for category and search result pages
- [ ] Add user authentication for submitting real reviews
- [ ] Implement caching with Flask-Caching for repeated searches
- [ ] Add environment-based config (`config.py` / `.env`) for production settings
- [ ] Write unit tests for route logic, catalog functions, and review generation
- [ ] Add CI/CD pipeline (e.g., GitHub Actions)

---

## 👤 Author

**Aditya Sawant**
- GitHub: [@AdityaSawant12](https://github.com/AdityaSawant12)
- Email: adityasawant0512@gmail.com

---

## 📄 License

This project is open source. Feel free to use, modify, and distribute.
