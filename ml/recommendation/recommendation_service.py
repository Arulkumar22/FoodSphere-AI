import pandas as pd
from math import radians, sin, cos, sqrt, atan2


def calculate_distance(lat1, lon1, lat2, lon2):
    earth_radius = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return round(earth_radius * c, 2)


def recommend_restaurants(
    restaurant_name: str,
    restaurants_df: pd.DataFrame,
    similarity_matrix,
    top_n: int = 5,
    min_similarity: float = 0.5,
    exclude_names=None,
):
    """Recommend named restaurants similar to a reference, excluding shown names."""
    if restaurants_df.empty or similarity_matrix is None:
        return []

    # Reset the index so DataFrame row positions always match similarity-matrix positions.
    frame = restaurants_df.reset_index(drop=True).copy()
    if "name" not in frame.columns:
        return []

    reference_key = str(restaurant_name).strip().casefold()
    matches = frame.index[frame["name"].fillna("").astype(str).str.strip().str.casefold() == reference_key].tolist()
    if not matches:
        return []
    reference_index = matches[0]
    selected = frame.iloc[reference_index]

    excluded = {
        str(name).strip().casefold()
        for name in (exclude_names or [])
        if str(name).strip()
    }
    excluded.add(reference_key)

    matrix_row = similarity_matrix[reference_index]
    selected_cuisines = set(str(selected.get("cuisine") or "").lower().replace(";", " ").split())
    recommendations = []

    for index, score in enumerate(matrix_row):
        if index == reference_index or index >= len(frame):
            continue
        score = float(score)
        if score < min_similarity:
            continue

        candidate = frame.iloc[index]
        name = str(candidate.get("name") or "").strip()
        key = name.casefold()
        if not name or key in excluded:
            continue

        candidate_cuisines = set(str(candidate.get("cuisine") or "").lower().replace(";", " ").split())
        common = sorted(selected_cuisines.intersection(candidate_cuisines))
        reason = (
            "Similar cuisine: " + ", ".join(common)
            if common else "Similar restaurant category and available features"
        )

        distance = None
        try:
            values = [selected.get("latitude"), selected.get("longitude"), candidate.get("latitude"), candidate.get("longitude")]
            if all(pd.notna(value) for value in values):
                distance = calculate_distance(*map(float, values))
        except (TypeError, ValueError):
            distance = None

        recommendations.append({
            "name": name,
            "cuisine": candidate.get("cuisine"),
            "amenity": candidate.get("amenity"),
            "similarity_score": round(score, 3),
            "distance_km": distance,
            "recommendation_reason": reason,
        })
        excluded.add(key)

    recommendations.sort(key=lambda item: (
        -item["similarity_score"],
        item["distance_km"] if item["distance_km"] is not None else float("inf"),
        item["name"].casefold(),
    ))
    return recommendations[:max(0, top_n)]
