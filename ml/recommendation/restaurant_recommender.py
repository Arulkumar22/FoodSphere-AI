import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def train_recommendation_model(restaurants_df: pd.DataFrame):
    df=restaurants_df.copy().reset_index(drop=True)
    for col in ("cuisine","amenity"):
        if col not in df: df[col]=""
        df[col]=df[col].fillna("").astype(str).str.lower().str.replace(r"[_;/ -]"," ",regex=True)
    df["features"]=(df["cuisine"]+" "+df["amenity"]).str.strip()
    if not df["features"].str.strip().any():
        return df, [[0.0 for _ in range(len(df))] for _ in range(len(df))]
    vectorizer=TfidfVectorizer()
    matrix=vectorizer.fit_transform(df["features"].replace("", "unknown"))
    return df, cosine_similarity(matrix)

def calculate_distance(lat1,lon1,lat2,lon2):
    from backend.app.services.restaurant_service import calculate_distance as distance
    return distance(lat1,lon1,lat2,lon2)

def recommend_restaurants(restaurant_name,restaurants_df,similarity_matrix,top_n=5):
    matches=restaurants_df[restaurants_df["name"].astype(str).str.casefold()==restaurant_name.casefold()]
    if matches.empty:return []
    idx=int(matches.index[0]); selected=restaurants_df.iloc[idx]
    output=[]
    for i,score in enumerate(similarity_matrix[idx]):
        if i==idx:continue
        row=restaurants_df.iloc[i]
        distance=None
        if pd.notna(selected.get("latitude")) and pd.notna(selected.get("longitude")) and pd.notna(row.get("latitude")) and pd.notna(row.get("longitude")):
            distance=calculate_distance(selected["latitude"],selected["longitude"],row["latitude"],row["longitude"])
        output.append({"name":row.get("name"),"cuisine":row.get("cuisine"),"amenity":row.get("amenity"),
            "similarity_score":round(float(score),3),"distance_km":distance,
            "recommendation_reason":"Similar cuisine or restaurant category"})
    output.sort(key=lambda x:(-x["similarity_score"],x["distance_km"] if x["distance_km"] is not None else float("inf")))
    return output[:top_n]
