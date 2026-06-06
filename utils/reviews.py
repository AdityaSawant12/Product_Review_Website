import random
from typing import List, Dict, Any, Optional


def generate_sample_reviews(product_u_id: str, product_name: str, base_rating: Optional[float] = None) -> List[Dict[str, Any]]:
    rng = random.Random()
    rng.seed(hash(product_u_id))

    first_names = [
        "Rahul", "Aarav", "Ishita", "Sneha", "Priya", "Vikram", "Neha", "Sanjay", "Kavya", "Rohan",
        "Ananya", "Aditya", "Pooja", "Ritika", "Kiran", "Manish", "Divya", "Ritu", "Sagar", "Meera"
    ]

    positive_templates = [
        "Loved it! {{name}} works great and the performance exceeded my expectations.",
        "Great value for money. Battery life and build quality are solid.",
        "Impressed with the speed and smooth experience so far.",
        "Packaging was good and delivery was on time. Highly recommend!",
    ]

    negative_templates = [
        "Not satisfied. {{name}} overheats occasionally and the support was slow.",
        "Average quality. Expected better at this price.",
        "Facing random lags and minor issues after a week of use.",
        "Battery drains faster than expected. Could be improved.",
    ]

    neutral_templates = [
        "Decent overall. Does the job, but nothing exceptional.",
        "Okay product for daily use. Setup was straightforward.",
        "Meets basic expectations. Will update after longer use.",
    ]

    def pick_name() -> str:
        return rng.choice(first_names) + " " + rng.choice(["S.", "K.", "P.", "R.", "M.", "T.", "B."])

    pos = rng.choice(positive_templates).replace("{{name}}", product_name or "This product")
    neg = rng.choice(negative_templates).replace("{{name}}", product_name or "This product")
    neu = rng.choice(neutral_templates)

    def clamp(x: float) -> int:
        return max(1, min(5, int(round(x))))

    base = float(base_rating) if base_rating is not None else 4.0

    reviews = [
        {
            "author": pick_name(),
            "text": pos,
            "stars": clamp(base + rng.uniform(0.2, 1.0)),
            "sentiment": "positive",
        },
        {
            "author": pick_name(),
            "text": neg,
            "stars": clamp(base - rng.uniform(1.0, 1.8)),
            "sentiment": "negative",
        },
    ]

    if rng.random() < 0.8:
        reviews.append({
            "author": pick_name(),
            "text": neu,
            "stars": clamp(base + rng.uniform(-0.5, 0.5)),
            "sentiment": "neutral",
        })

    return reviews
