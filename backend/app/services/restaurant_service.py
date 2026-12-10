from __future__ import annotations
import math, re, time
import pandas as pd
import requests

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
_cache = {}
CACHE_TTL = 900

def calculate_distance(lat1, lon1, lat2, lon2):
    earth = 6371.0
    p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
    dp, dl = math.radians(float(lat2)-float(lat1)), math.radians(float(lon2)-float(lon1))
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return round(earth * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)), 2)

def dataframe_records(df):
    out=[]
    for row in df.to_dict("records"):
        out.append({k: (None if pd.isna(v) else v.item() if hasattr(v,"item") else v) for k,v in row.items()})
    return out

def discover_overpass(city="Coimbatore", timeout=18):
    key=city.strip().lower(); now=time.time()
    if key in _cache and now-_cache[key][0] < CACHE_TTL: return _cache[key][1]
    safe_city=re.escape(city)
    query=f'''[out:json][timeout:15];
    area["name"~"^{safe_city}$",i]["boundary"="administrative"]->.a;
    (node["amenity"~"restaurant|cafe|fast_food|food_court"](area.a);
     way["amenity"~"restaurant|cafe|fast_food|food_court"](area.a);
     relation["amenity"~"restaurant|cafe|fast_food|food_court"](area.a););
    out center tags;'''
    r=requests.post(OVERPASS_URL,data={"data":query},headers={"User-Agent":"FoodSphere-AI/1.0"},timeout=timeout)
    r.raise_for_status(); payload=r.json(); records=[]
    for el in payload.get("elements",[]):
        tags=el.get("tags",{}); name=tags.get("name")
        if not name: continue
        center=el.get("center",{})
        records.append({"osm_id":f'{el.get("type")}/{el.get("id")}',"name":name,
            "cuisine":tags.get("cuisine"),"amenity":tags.get("amenity"),
            "latitude":el.get("lat",center.get("lat")),"longitude":el.get("lon",center.get("lon")),
            "opening_hours":tags.get("opening_hours"),"city":city,"source":"OpenStreetMap (live API)"})
    _cache[key]=(now,records)
    return records

def compare_restaurants(restaurants_df, restaurant_names):
    matches=[]
    for requested in restaurant_names:
        selected=restaurants_df[restaurants_df["name"].astype(str).str.casefold()==requested.strip().casefold()]
        if not selected.empty:
            matches.append(selected.iloc[0].to_dict())
    selected=pd.DataFrame(matches)
    cols=[c for c in ["name","cuisine","amenity","latitude","longitude","opening_hours","source"] if c in selected]
    results=dataframe_records(selected[cols]) if cols else []
    for i,item in enumerate(results[:-1]):
        nxt=results[i+1]
        if all(item.get(k) is not None and nxt.get(k) is not None for k in ("latitude","longitude")):
            item["distance_from_next_km"]=calculate_distance(item["latitude"],item["longitude"],nxt["latitude"],nxt["longitude"])
    return results
