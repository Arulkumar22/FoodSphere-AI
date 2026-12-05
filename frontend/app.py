
import streamlit as st
import requests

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
