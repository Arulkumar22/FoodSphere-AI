
from pathlib import Path

import pandas as pd
from langchain_core.tools import tool


DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "coimbatore_restaurants.csv"
)

restaurants_df = pd.read_csv(DATA_PATH)

# Same synthetic demo prices used by the FastAPI backend
demo_prices = [100, 150, 200, 250, 300, 350, 400, 500]

restaurants_df["demo_avg_price_inr"] = [
    demo_prices[i % len(demo_prices)]
    for i in range(len(restaurants_df))
]


@tool
def search_restaurants(
    cuisine: str = "",
    max_budget: int = 500
) -> list[dict]:
    """Find restaurants by cuisine and maximum demo budget."""

    results = restaurants_df.copy()

    if cuisine:
        results = results[
            results["cuisine"].str.contains(
                cuisine,
                case=False,
                na=False
            )
        ]

    results = results[
        results["demo_avg_price_inr"] <= max_budget
    ]

    return results[
        ["name", "cuisine", "demo_avg_price_inr"]
    ].head(10).to_dict(orient="records")
