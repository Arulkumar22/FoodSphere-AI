import os, requests
MENU_API_URL=os.getenv("MENU_API_URL","https://indiarestros.com/api/v1/dishes")
def search_menu_items(query="",city="coimbatore",max_price=None,limit=20):
    params={"city":city,"limit":min(max(int(limit),1),50)}
    if query: params["q"]=query
    if max_price is not None: params["max_price"]=max_price
    response=requests.get(MENU_API_URL,params=params,headers={"User-Agent":"FoodSphere-AI/1.0"},timeout=(5,15))
    response.raise_for_status(); data=response.json()
    if not isinstance(data,dict) or not isinstance(data.get("results",[]),list):
        raise ValueError("Unexpected menu API response format")
    return [{**item,"data_source":"IndiaRestros API"} for item in data.get("results",[]) if isinstance(item,dict)][:params["limit"]]
