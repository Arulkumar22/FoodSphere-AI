
from pathlib import Path
import pandas as pd

from restaurant_recommender import train_recommendation_model
from recommendation_service import recommend_restaurants

# Load restaurant dataset
DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "coimbatore_restaurants.csv"
)

restaurants_df = pd.read_csv(DATA_PATH)

# Reset index to keep similarity matrix positions consistent
restaurants_df = restaurants_df.reset_index(drop=True)

# Train recommendation model
df, similarity_matrix = train_recommendation_model(restaurants_df)

# Test recommendation
recommendations = recommend_restaurants(
    restaurant_name="Ooty's Restaurant",
    restaurants_df=df,
    similarity_matrix=similarity_matrix,
    top_n=5
)

print("\nRecommended Restaurants:")

for restaurant in recommendations:
    print(restaurant)


test_restaurants = [
    "Ooty's Restaurant",
    "Dindigul Thalappakatti Restaurant",
    "SRI AARVEE CANTEEN"
]

for restaurant_name in test_restaurants:
    print(f"\nRecommendations for: {restaurant_name}")

    recommendations = recommend_restaurants(
        restaurant_name=restaurant_name,
        restaurants_df=restaurants_df,
        similarity_matrix=similarity_matrix,
        top_n=5
    )

    for restaurant in recommendations:
        print(restaurant)

print("\nAmenity Distribution:")
print(restaurants_df["amenity"].value_counts().head(10))