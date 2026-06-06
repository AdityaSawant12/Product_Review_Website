# Product Review Website

A Flask-based product review website that uses CSV datasets and static product images to power a browsable catalog with search, product detail, and comparison pages.

## Project Overview

This project is built using Python and Flask. It loads product metadata from CSV files under `static/`, serves product pages from templates, and supports search plus comparison.

Key functionality:
- Home page with featured products and category navigation
- Category browsing with optional search filtering
- Product detail pages with reviews and metadata
- Product comparison page for side-by-side viewing
- Search across product names and IDs using indexed CSV metadata
- Sample review generation for products without explicit review data

## Repository Structure

- `app.py` - Flask app entry point and blueprint registration
- `routes.py` - Web routes for home, search, category, product detail, compare, and compare helper
- `catalog.py` - Product loading, search indexing, and featured product selection using CSV data
- `utils/reviews.py` - Sample review generation for display when review data is unavailable
- `static/` - Product dataset directory containing categories, CSV files, and image folders
- `templates/` - Jinja2 HTML templates for pages: index, products, product details, search results, compare
- `scripts/` - Utility scripts for CSV management and data processing

## Installation

Recommended Python version: `3.9+`

1. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

From the `reviews-site` folder:

```bash
python app.py
```

Then open `http://127.0.0.1:5000/` in your browser.

## Notes / Observations

- CSV files in `static/` are used to build the product catalog and metadata index.
- Images are organized by category and date folders under `static/<category>/images/`.
- If a product has no stored reviews, `utils/reviews.py` generates sample review entries.
- Search and product loading rely on a global metadata index; large datasets may benefit from caching or a database.

## Recommended Improvements

- Add a `requirements.txt` file for dependency management. (Included here.)
- Add a `config.py` or environment-based configuration for production deployment.
- Replace global in-memory index with a persistent database or cache for larger catalogs.
- Add error handling for missing image assets and malformed CSV rows.
- Add tests for route logic, product loading, and search behavior.

## GitHub Push

This folder is configured as a git repository with the remote set to:
`https://github.com/AdityaSawant12/Product_Review_Website`

Commit and push using:

```bash
git add .
git commit -m "Add README and initial repository metadata"
git push -u origin main
```
