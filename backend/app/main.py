from __future__ import annotations
import os, re
from pathlib import Path
from typing import Literal
import pandas as pd
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
except ImportError:
    pass
from backend.app.services.restaurant_service import discover_overpass, dataframe_records, compare_restaurants
from backend.app.services.menu_service import search_menu_items
from backend.app.services.review_service import save_review, get_reviews, create_review_table
from dl.sentiment.sentiment_service import analyze_sentiment
from ml.recommendation.restaurant_recommender import train_recommendation_model
from ml.recommendation.recommendation_service import recommend_restaurants

ROOT=Path(__file__).resolve().parents[2]
DATA_PATH=ROOT/"data"/"processed"/"coimbatore_restaurants.csv"
restaurants_df=pd.read_csv(DATA_PATH) if DATA_PATH.exists() else pd.DataFrame(columns=["name","cuisine","amenity","latitude","longitude","opening_hours"])
restaurants_df=restaurants_df.reset_index(drop=True)
try:
    model_df, similarity_matrix=train_recommendation_model(restaurants_df)
except Exception:
    model_df, similarity_matrix=restaurants_df, None
create_review_table()

app=FastAPI(title="FoodSphere AI",description="Conversational food discovery and recommendation platform",version="3.0.0")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:8000").split(","),allow_credentials=False,allow_methods=["*"],allow_headers=["*"])

class ChatMessage(BaseModel):
    role: Literal["user","assistant"]
    content: str=Field(min_length=1,max_length=10000)
class ChatRequest(BaseModel):
    message: str=Field(min_length=1,max_length=1000)
    chat_history: list[ChatMessage]=Field(default_factory=list)
class ReviewRequest(BaseModel):
    restaurant_name: str=Field(min_length=1,max_length=200)
    review_text: str=Field(min_length=3,max_length=2000)
class DiscoverRequest(BaseModel):
    query: str=Field(min_length=2,max_length=500)
    city: str=Field(default="Coimbatore",min_length=2,max_length=80)
    limit: int=Field(default=5,ge=1,le=5)
    offset: int=Field(default=0,ge=0,le=500)
class CompareRequest(BaseModel):
    restaurant_names: list[str]=Field(min_length=1,max_length=5)
class PriceRequest(BaseModel):
    item_name: str=Field(min_length=1,max_length=120)
    restaurant_name: str=Field(default="Demo restaurant",max_length=200)

def _parse_query(query):
    q=query.lower()
    budget=None
    match=re.search(r'(?:under|below|within|less than)\s*₹?\s*(\d+)',q)
    if match: budget=int(match.group(1))
    dish=None
    for candidate in ["chicken biryani","mutton biryani","biryani","masala dosa","dosa","idli","parotta","pizza","burger","fried rice","meals"]:
        if candidate in q: dish=candidate; break
    cuisines=["south indian","north indian","indian","chinese","italian","continental","arabian","japanese","thai","mexican"]
    cuisine=next((c for c in cuisines if c in q),None)
    return {"budget":budget,"dish":dish,"cuisine":cuisine}


def _run_food_workflow(user_message, chat_history=None):
    """Route a user request through LangGraph, retaining recent conversational context."""
    recent_user_context = []
    for message in (chat_history or [])[-10:]:
        role = message.get("role") if isinstance(message, dict) else getattr(message, "role", None)
        content = message.get("content", "") if isinstance(message, dict) else getattr(message, "content", "")
        if role == "user" and isinstance(content, str) and content.strip():
            recent_user_context.append(content.strip())
    contextual_query = " ".join(recent_user_context + [user_message]).strip()
    parsed=_parse_query(contextual_query)
    def restaurant_node(state):
        records,source=_discover("Coimbatore")
        ranked=_rank(records,contextual_query,parsed)[:5]
        return {"answer":f"Found {len(ranked)} restaurant matches using {source}.",
                "tool_results":[{"tool_name":"search_restaurants","data":ranked}],
                "confidence":0.85 if ranked else 0.4}
    def menu_node(state):
        try:
            items=search_menu_items(parsed["dish"] or state["message"],"coimbatore",parsed["budget"],5)
            return {"answer":f"Found {len(items)} menu matches from IndiaRestros. Provider-listed prices may change.",
                    "tool_results":[{"tool_name":"search_food_menu","data":items}],"confidence":0.9}
        except Exception:
            return restaurant_node(state)
    try:
        from typing import TypedDict
        from langgraph.graph import StateGraph, START, END
        class WorkflowState(TypedDict, total=False):
            message: str
            task: str
            answer: str
            tool_results: list
            confidence: float
        graph=StateGraph(WorkflowState)
        graph.add_node("classify",lambda state:{"task":"menu" if parsed["dish"] else "restaurants"})
        graph.add_node("menu",menu_node)
        graph.add_node("restaurants",restaurant_node)
        graph.add_edge(START,"classify")
        graph.add_conditional_edges("classify",lambda state:state["task"],{"menu":"menu","restaurants":"restaurants"})
        graph.add_edge("menu",END); graph.add_edge("restaurants",END)
        result=graph.compile().invoke({"message":user_message})
        return result
    except ImportError:
        return menu_node({"message":user_message}) if parsed["dish"] else restaurant_node({"message":user_message})

def run_food_agent_structured(user_message, chat_history=None):
    """Run the food workflow with recent user turns as conversational context."""
    return _run_food_workflow(user_message, chat_history)

def _local_records(city):
    df=restaurants_df.copy()
    if city.strip().lower() not in ("coimbatore","coimbatore, tamil nadu"):
        return []
    records=dataframe_records(df)
    for r in records: r["city"]=city; r["source"]="Local OpenStreetMap dataset (cached snapshot)"
    return records

def _discover(city):
    try:
        live=discover_overpass(city)
        if live: return live, "OpenStreetMap live API"
    except (requests.RequestException,ValueError,KeyError):
        pass
    local=_local_records(city)
    return local, "Local OpenStreetMap dataset fallback" if local else "No data available"

def _rank(records, query, parsed):
    q=query.lower()
    words=[w for w in re.findall(r"[a-z]+",q) if len(w)>2 and w not in {"find","show","want","under","below","restaurants","restaurant","near","with","food"}]
    ranked=[]
    for row in records:
        hay=" ".join(str(row.get(k) or "") for k in ("name","cuisine","amenity")).lower()
        score=sum(2 if w in str(row.get("cuisine") or "").lower() else 1 if w in hay else 0 for w in words)
        if parsed["cuisine"] and parsed["cuisine"] in hay: score+=5
        ranked.append((score,row))
    ranked.sort(key=lambda x:x[0],reverse=True)
    return [r for _,r in ranked]

@app.get("/")
def home():
    return {"message":"Welcome to FoodSphere AI","status":"running","version":"3.0.0"}
@app.get("/health")
def health():
    return {"status":"ok","restaurant_snapshot_records":len(restaurants_df),"sentiment_model_exists":(ROOT/"ml/sentiment/sentiment_model.joblib").exists()}

@app.get("/restaurants")
def get_restaurants(name:str|None=None,cuisine:str|None=None,city:str="Coimbatore",limit:int=50):
    records,source=_discover(city)
    if name: records=[r for r in records if name.lower() in str(r.get("name","")).lower()]
    if cuisine: records=[r for r in records if cuisine.lower() in str(r.get("cuisine") or "").lower()]
    return {"total_results":len(records),"source":source,"restaurants":records[:max(1,min(limit,100))]}

@app.post("/discover")
def discover(request:DiscoverRequest):
    parsed=_parse_query(request.query)
    records,source=_discover(request.city)
    if parsed["cuisine"]:
        subset=[r for r in records if parsed["cuisine"] in str(r.get("cuisine") or "").lower()]
        if subset: records=subset
    ranked=_rank(records,request.query,parsed)
    page=ranked[request.offset:request.offset+request.limit]
    return {"query":request.query,"parsed_intent":parsed,"city":request.city,"total_results":len(ranked),
        "restaurants":page,"source":source,"note":"Menu prices are not inferred from restaurant listings."}

@app.get("/restaurants/compare")
def compare(names:str=Query(...,min_length=3,max_length=500)):
    requested=[n.strip() for n in names.split(",") if n.strip()]
    if not 1 <= len(requested) <= 5: raise HTTPException(400,"Select between one and five restaurants.")
    current, _source = _discover("Coimbatore")
    frame=pd.DataFrame(current)
    return {"total_results":len(compare_restaurants(frame,requested)),"comparison":compare_restaurants(frame,requested)}

@app.post("/restaurants/compare")
def compare_post(request:CompareRequest):
    current, _source = _discover("Coimbatore")
    frame=pd.DataFrame(current)
    records=compare_restaurants(frame,request.restaurant_names)
    return {"requested":len(request.restaurant_names),"matched":len(records),"comparison":records,
            "message":None if len(records)==len(request.restaurant_names) else "Some selected restaurants were not found in the local comparison dataset."}

@app.get("/restaurants/similar")
def similar(
    restaurant_name: str = Query(..., min_length=1, max_length=200),
    top_n: int = Query(2, ge=1, le=20),
    exclude_names: list[str] = Query(default=[])
):
    """Return additional similar restaurants, excluding already displayed results."""
    if similarity_matrix is None:
        raise HTTPException(503, "Recommendation model is unavailable.")
    results = recommend_restaurants(
        restaurant_name,
        model_df,
        similarity_matrix,
        top_n=top_n,
        exclude_names=exclude_names,
    )
    return {
        "selected_restaurant": restaurant_name,
        "excluded_count": len({name.casefold() for name in exclude_names}),
        "recommendations": results,
        "method": "Content-based TF-IDF cuisine similarity",
    }

@app.get("/restaurants/recommend")
def recommend(preferred_cuisine:str="",top_n:int=Query(5,ge=1,le=20)):
    results=restaurants_df.copy()
    if preferred_cuisine:
        results=results[results.cuisine.fillna("").str.contains(preferred_cuisine,case=False,regex=False)]
    return {"total_recommendations":min(len(results),top_n),"recommendations":dataframe_records(results.head(top_n)),"method":"Cuisine content filter"}

@app.get("/menu")
def get_menu(query:str="",city:str="coimbatore",max_price:int|None=None,limit:int=Query(20,ge=1,le=50)):
    try:
        items=search_menu_items(query,city,max_price,limit)
        return {"total_results":len(items),"menu_items":items,"source":"IndiaRestros API"}
    except requests.RequestException:
        raise HTTPException(502,"Menu provider is currently unavailable. Please retry later.")
    except (ValueError,TypeError):
        raise HTTPException(502,"Menu provider returned an unexpected response.")

@app.post("/prices/compare")
def compare_prices(request:PriceRequest):
    # Synthetic values only. Configure the third demo provider through .env.
    # No provider-specific price or restaurant deep-link is claimed to be live.
    platforms=[
        {"platform":"Swiggy","price_inr":float(os.getenv("DEMO_SWIGGY_PRICE","180")),"ordering_url":None},
        {"platform":"Zomato","price_inr":float(os.getenv("DEMO_ZOMATO_PRICE","195")),"ordering_url":None},
        {"platform":os.getenv("DEMO_OTHER_PLATFORM_NAME","Other app (demo)"),"price_inr":float(os.getenv("DEMO_OTHER_PLATFORM_PRICE","205")),"ordering_url":None},
    ]
    cheapest=min(platforms,key=lambda item:item["price_inr"])
    highest=max(platforms,key=lambda item:item["price_inr"])
    return {"item_name":request.item_name,"restaurant_name":request.restaurant_name,
        "price_type":"DEMO","notice":"Demo prices – not live prices",
        "platforms":platforms,"cheapest_platform":cheapest["platform"],
        "cheaper_platform":cheapest["platform"],
        "cheapest_price_inr":cheapest["price_inr"],
        "difference_inr":round(highest["price_inr"]-cheapest["price_inr"],2),
        "message":"These illustrative prices are not fetched from delivery apps. No verified restaurant-specific ordering links are configured; open a delivery app separately and confirm its current price before ordering."}

@app.post("/reviews")
def submit_review(request:ReviewRequest):
    try:
        result=analyze_sentiment(request.review_text)
        review_id=save_review(request.restaurant_name,request.review_text,result["sentiment"],result["confidence"])
        return {"message":"Review submitted successfully","review_id":review_id,
            "restaurant_name":request.restaurant_name,"sentiment":result["sentiment"],
            "confidence":result["confidence"],"model_source":result.get("model_source","Sentiment model")}
    except Exception:
        raise HTTPException(503,"Sentiment model or review database is unavailable.")
@app.get("/reviews")
def fetch_reviews(restaurant_name:str=Query(...,min_length=1,max_length=200)):
    reviews=get_reviews(restaurant_name)
    return {"restaurant_name":restaurant_name,"total_reviews":len(reviews),"reviews":reviews}
@app.post("/sentiment/analyze")
def post_sentiment(feedback:str=Query(...,min_length=3,max_length=2000)):
    try: return analyze_sentiment(feedback)
    except Exception: raise HTTPException(503,"Sentiment model is unavailable.")
@app.get("/sentiment/analyze")
def get_sentiment(feedback:str=Query(...,min_length=3,max_length=2000)):
    return post_sentiment(feedback)

@app.post("/chat")
def restaurant_chat(request:ChatRequest):
    try:
        response=run_food_agent_structured(request.message,[m.model_dump() for m in request.chat_history])
        return {"user_message":request.message,"ai_response":response["answer"],
                "confidence":response.get("confidence",0.0),"tool_results":response.get("tool_results",[])}
    except Exception:
        raise HTTPException(503,"Food discovery workflow is temporarily unavailable.")
