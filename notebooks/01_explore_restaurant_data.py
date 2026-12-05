import json
from pathlib import Path
import pandas as pd

file_path = Path(
    r"E:\Resume_Project\FoodSphere-AI\data\raw\coimbatore_restaurants.geojson"
)

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

# print("Total restaurants:", len(data["features"]))
# print(data["features"][0])





records = []

for feature in data["features"]:

    properties = feature.get("properties", {})
    geometry = feature.get("geometry", {})
    coordinates = geometry.get("coordinates")

    # Extract longitude and latitude
    if coordinates and len(coordinates) >= 2:
        longitude = coordinates[0]
        latitude = coordinates[1]
    else:
        longitude = None
        latitude = None

    records.append({
        "osm_id": feature.get("id"),
        "name": properties.get("name"),
        "cuisine": properties.get("cuisine"),
        "amenity": properties.get("amenity"),
        "latitude": latitude,
        "longitude": longitude,
        "opening_hours": properties.get("opening_hours")
    })

# Convert records into a DataFrame
df = pd.DataFrame(records)

# print(df.head(10))
# print("\nDataset shape:", df.shape)
# print("\nMissing values:")
# print(df.isna().sum())



quality_report = pd.DataFrame({
    "available_count": df.notna().sum(),
    "missing_count": df.isna().sum(),
    "missing_percentage": (df.isna().mean() * 100).round(2)
})

# print(quality_report)




# Create a copy of the original DataFrame
clean_df = df.copy()

# Remove extra spaces from text columns
text_columns = ["name", "cuisine", "amenity", "opening_hours"]

for column in text_columns:
    clean_df[column] = clean_df[column].apply(
        lambda value: value.strip() if isinstance(value, str) else value
    )

# Convert empty strings into missing values
clean_df[text_columns] = clean_df[text_columns].replace("", pd.NA)

# Remove duplicate restaurants using OSM ID
clean_df = clean_df.drop_duplicates(subset=["osm_id"])

# Keep records with a name and valid coordinates
clean_df = clean_df.dropna(
    subset=["name", "latitude", "longitude"]
)

# Reset DataFrame index
clean_df = clean_df.reset_index(drop=True)

# print("Original records:", len(df))
# print("Cleaned records:", len(clean_df))
# print("\nMissing values after cleaning:")
# print(clean_df.isna().sum())

# print("\nFirst 5 cleaned restaurants:")
# print(clean_df.head())


# Create the processed data directory
processed_dir = Path(
    r"E:\Resume_Project\FoodSphere-AI\data\processed"
)

processed_dir.mkdir(parents=True, exist_ok=True)

# Define the output file path
output_path = processed_dir / "coimbatore_restaurants.csv"

# Save the cleaned DataFrame
clean_df.to_csv(output_path, index=False)

# print("\nCleaned dataset saved successfully!")
# print("File location:", output_path)

# Verify the saved CSV file
saved_df = pd.read_csv(output_path)

# print("\nSaved dataset shape:", saved_df.shape)

# print("\nSaved dataset columns:")
# print(saved_df.columns.tolist())

# print("\nFirst 5 saved records:")
# print(saved_df.head())


# Check duplicate restaurant names
# Check duplicate restaurant names
duplicate_names = clean_df[
    clean_df.duplicated(subset=["name"], keep=False)
]

# Display duplicate names with their locations
# print(
#     duplicate_names[
#         ["osm_id", "name", "latitude", "longitude"]
#     ].sort_values(by="name").to_string(index=False)
# )

# print("\nTotal duplicate-name records:", len(duplicate_names))

import math
from itertools import combinations

def calculate_distance(lat1, lon1, lat2, lon2):

    # Convert degrees to radians
    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )

    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    distance = 6371000 * 2 * math.asin(math.sqrt(a))

    return distance


# Compare records with the same name
for name, group in duplicate_names.groupby("name"):

    if len(group) < 2:
        continue

    records = group.to_dict("records")

    for first, second in combinations(records, 2):

        distance = calculate_distance(
            first["latitude"],
            first["longitude"],
            second["latitude"],
            second["longitude"]
        )

        # print(
        #     f"{name}: {distance:.2f} metres"
        # )

# Inspect possible duplicate restaurant records

possible_duplicates = clean_df[
    clean_df["name"] == "Moondraam Pirai Eatery"
]

# print(
#     possible_duplicates[
#         ["osm_id", "name", "latitude", "longitude"]
#     ].to_string(index=False)
# )

print("Latitude range:")
print(clean_df["latitude"].min(), clean_df["latitude"].max())

print("\nLongitude range:")
print(clean_df["longitude"].min(), clean_df["longitude"].max())

import matplotlib.pyplot as plt

plt.figure(figsize=(10, 8))

plt.scatter(
    clean_df["longitude"],
    clean_df["latitude"],
    alpha=0.6
)

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Restaurant Locations - OpenStreetMap Data")

plt.grid(True)
plt.show()