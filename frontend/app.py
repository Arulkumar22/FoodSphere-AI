
import streamlit as st
import requests
import pandas as pd
API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="FoodSphere AI",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ FoodSphere AI")
st.write("Discover restaurants based on your preferences and budget.")

st.divider()

st.subheader("Find Restaurants")

name = st.text_input("Restaurant name")
cuisine = st.text_input("Cuisine")
max_budget = st.number_input(
    "Maximum budget (₹)",
    min_value=0,
    value=200
)

if st.button("Search Restaurants"):

    params = {
        "name": name,
        "cuisine": cuisine,
        "max_budget": max_budget
    }

    try:
        response = requests.get(
            f"{API_URL}/restaurants",
            params=params
        )

        response.raise_for_status()
        data = response.json()

        st.success(f"Found {data['total_results']} restaurants")

        if data["restaurants"]:
            st.dataframe(data["restaurants"], use_container_width=True)
        else:
            st.info("No restaurants found.")

    except requests.exceptions.RequestException as error:
        st.error(f"Could not connect to FoodSphere API: {error}")



st.divider()
st.subheader("⚖️ Compare Restaurants")

try:
    response = requests.get(f"{API_URL}/restaurants")
    response.raise_for_status()

    restaurant_data = response.json()["restaurants"]

    restaurant_options = sorted({
        restaurant["name"]
        for restaurant in restaurant_data
        if restaurant.get("name")
    })

    selected_restaurants = st.multiselect(
        "Select restaurants to compare",
        options=restaurant_options,
        max_selections=5,
        placeholder="Choose two or more restaurants"
    )

    if st.button("Compare Restaurants"):
        if len(selected_restaurants) < 2:
            st.warning("Please select at least two restaurants.")
        else:
            comparison_response = requests.get(
                f"{API_URL}/restaurants/compare",
                params={
                    "names": ",".join(selected_restaurants)
                }
            )
            comparison_response.raise_for_status()

            comparison_data = comparison_response.json()
            comparison = comparison_data["comparison"]

            if comparison:
                st.success(
                    f"Found {comparison_data['total_results']} matching records."
                )
                st.dataframe(
                    pd.DataFrame(comparison),
                    use_container_width=True
                )
            else:
                st.warning("No matching restaurants found.")

except requests.exceptions.RequestException as error:
    st.error(f"Could not load or compare restaurants: {error}")


st.divider()
st.subheader("⭐ Restaurant Recommendations")

preferred_cuisine = st.text_input(
    "Preferred cuisine",
    placeholder="Example: Indian"
)


top_n = st.slider(
    "Number of recommendations",
    min_value=1,
    max_value=10,
    value=5
)

if st.button("Get Recommendations"):
    try:
        response = requests.get(
            f"{API_URL}/restaurants/recommend",
            params={
                "preferred_cuisine": preferred_cuisine,
                "top_n": top_n
            }
        )
        response.raise_for_status()

        data = response.json()
        recommendations = data["recommendations"]

        if recommendations:
            st.success(
                f"Found {data['total_recommendations']} recommendations."
            )
            st.dataframe(
                pd.DataFrame(recommendations),
                use_container_width=True
            )
        else:
            st.warning("No restaurants found for these preferences.")

    except requests.exceptions.RequestException as error:
        st.error(f"Recommendation failed: {error}")

st.divider()
st.subheader("💬 Customer Review Sentiment")

feedback = st.text_area(
    "Enter a restaurant review",
    placeholder="Example: The food was delicious and the service was excellent."
)

if st.button("Analyze Sentiment"):
    if not feedback.strip():
        st.warning("Please enter a review.")
    else:
        try:
            response = requests.get(
                f"{API_URL}/sentiment/analyze",
                params={"feedback": feedback}
            )
            response.raise_for_status()

            result = response.json()

            st.write("**Review:**", result["feedback"])
            st.write("**Sentiment:**", result["sentiment"])
            st.write("**Positive keywords:**", result["positive_count"])
            st.write("**Negative keywords:**", result["negative_count"])

        except requests.exceptions.RequestException as error:
            st.error(f"Sentiment analysis failed: {error}")


st.divider()
st.subheader("🤖 Chat with FoodSphere AI")

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Accept a new message
user_message = st.chat_input(
    "Ask me about restaurants, cuisine, or budget..."
)

if user_message:
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.write(user_message)

    try:
        chat_history = st.session_state.messages[:-1]

        response = requests.post(
            f"{API_URL}/chat",
            json={
                "message": user_message,
                "chat_history": chat_history
         }
        )
        response.raise_for_status()

        ai_response = response.json()["ai_response"]

        st.session_state.messages.append({
            "role": "assistant",
            "content": ai_response
        })

        with st.chat_message("assistant"):
            st.write(ai_response)

    except requests.exceptions.RequestException as error:
        st.error(f"Could not connect to AI: {error}")


st.header("Food Menu Search")

menu_query = st.text_input(
    "Enter food name",
    placeholder="Example: Masala dosa"
)

menu_city = st.text_input(
    "City",
    value="coimbatore"
)

menu_max_price = st.number_input(
    "Maximum budget (₹)",
    min_value=1,
    value=200
)

if st.button("Search Food"):
    try:
        response = requests.get(
            f"{API_URL}/menu",
            params={
                "query": menu_query,
                "city": menu_city,
                "max_price": menu_max_price,
                "limit": 20
            },
            timeout=30
        )

        response.raise_for_status()
        menu_data = response.json()

        st.write(
            f"Found {menu_data['total_results']} food items"
        )

        for item in menu_data["menu_items"]:
            st.subheader(item["name"])
            st.write(f"Restaurant: {item['r_name']}")
            st.write(f"Price: ₹{item['price']}")
            st.write(f"Vegetarian: {'Yes' if item['veg'] else 'No'}")
            st.write(f"Category: {item['section']}")
            st.write(item.get("desc", ""))
            st.divider()

    except requests.RequestException as error:
        st.error(f"Unable to search menu: {error}")

st.caption(
    "Menu data provided by "
    "[IndiaRestros](https://indiarestros.com)"
)