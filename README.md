# FoodSphere AI 🍽️

### An Intelligent Conversational Food Discovery and Recommendation Platform

FoodSphere AI is an AI-powered food discovery platform that helps users discover restaurants, find similar restaurants, compare restaurant information, explore menu items, compare illustrative delivery prices, and analyse customer reviews.

The project combines external data APIs, machine learning, natural language processing, and a FastAPI backend to provide an intelligent food discovery experience.

## 🚀 Key Features

### 1. Restaurant Discovery
- Search for restaurants using natural-language queries.
- Retrieve restaurant information using OpenStreetMap data through the Overpass API.
- Display up to five initial restaurant results.
- Filter and rank results based on query relevance.

### 2. Similar Restaurant Recommendations
- Find additional restaurants similar to an existing result.
- Use content-based filtering.
- Apply TF-IDF vectorization and cosine similarity.
- Exclude restaurants already displayed in the initial results.

### 3. Restaurant Comparison
- Select restaurants for comparison.
- Compare available restaurant information, including cuisine and location.
- Display available information without inventing missing values.

### 4. Food Menu Search
- Search for food items by name, city, and maximum price.
- Integrate the IndiaRestros menu endpoint.
- Handle external API errors and unexpected responses.

### 5. Delivery Price Comparison
- Compare illustrative prices for Swiggy, Zomato, and a configurable demo platform.
- Identify the lowest demo price and calculate the difference.
- Clearly label all sample values as **Demo prices – not live prices**.

No official Swiggy or Zomato price API integration is currently included. FoodSphere AI does not process payments or place orders.

### 6. Customer Review Sentiment Analysis
- Analyse customer reviews using a trained sentiment classification model.
- Classify reviews as Positive or Negative.
- Display prediction confidence.
- Store submitted reviews in SQLite.
- Retrieve previously submitted reviews.

### 7. Conversational Food Assistant
- Accept natural-language food discovery queries.
- Route restaurant and menu requests through a LangGraph workflow.
- Maintain recent conversation context for follow-up questions.
- Includes optional LangChain and Ollama agent implementation.

## 🧠 Machine Learning

### Restaurant Recommendation

The project uses a content-based recommendation approach.

Technologies:
- TF-IDF Vectorization
- Cosine Similarity
- Haversine distance calculation
- Scikit-learn

Content-based filtering is used because the available restaurant dataset does not contain sufficient user interaction history for collaborative filtering.

### Sentiment Analysis

The sentiment model uses:
- TF-IDF Vectorizer
- Logistic Regression
- Scikit-learn
- Joblib

The model was trained using the included Yelp-labelled review dataset.

The model predicts Positive or Negative sentiment. Its training data is generic and should not be interpreted as actual local restaurant feedback.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Machine Learning | Scikit-learn |
| NLP | TF-IDF, Logistic Regression |
| Recommendation | Cosine Similarity |
| AI Workflow | LangGraph, LangChain |
| Local LLM | Ollama (optional) |
| Database | SQLite |
| External Data | OpenStreetMap Overpass API, IndiaRestros endpoint |
| Model Persistence | Joblib |

## 🌐 Data Sources

### OpenStreetMap
Restaurant discovery data is retrieved through the Overpass API.

Website: https://www.openstreetmap.org/

Overpass API: https://overpass-api.de/

The project also retains a processed Coimbatore restaurant CSV snapshot as a fallback.

OpenStreetMap attribution: https://www.openstreetmap.org/copyright

### Yelp Labelled Review Dataset
The included labelled review sentences are used to train and evaluate the sentiment classification model.

### IndiaRestros
The configured menu endpoint is:

`https://indiarestros.com/api/v1/dishes`

Its availability and usage terms depend on the external provider.

## 📁 Project Structure

```text
FoodSphere-AI/
│
├── ai/
│   ├── agents/
│   ├── llm/
│   └── tools/
│
├── backend/
│   └── app/
│       ├── services/
│       └── main.py
│
├── data/
│   ├── raw/
│   │   ├── restaurant_reviews/
│   │   └── coimbatore_restaurants.geojson
│   └── processed/
│       ├── coimbatore_restaurants.csv
│       └── foodsphere.db
│
├── dl/
│   └── sentiment/
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── ml/
│   ├── recommendation/
│   └── sentiment/
│
├── notebooks/
├── scripts/
├── tests/
│
├── .env.example
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.11 recommended
- Git
- Internet connection for external API requests
- Ollama only if using the optional local LLM features

### 1. Clone the Repository

```bash
git clone https://github.com/Arulkumar22/FoodSphere-AI.git
cd FoodSphere-AI
```

### 2. Create and Activate Environment

Using Conda:

```bash
conda create -n FoodSphere python=3.11 -y
conda activate FoodSphere
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example configuration:

Windows:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Review `.env` and update configuration values if necessary.

Do not commit `.env` or any secret API credentials.

### 5. Start the FastAPI Backend

From the project root:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### 6. Start the Frontend

Open a second terminal from the project root:

```bash
python -m http.server 5500 --directory frontend
```

Open:

http://127.0.0.1:5500

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/restaurants` | Restaurant listing and filtering |
| POST | `/discover` | Natural-language restaurant discovery |
| GET | `/restaurants/similar` | Similar restaurant recommendations |
| POST | `/restaurants/compare` | Compare selected restaurants |
| GET | `/menu` | Menu search |
| POST | `/prices/compare` | Demo delivery price comparison |
| POST | `/reviews` | Submit and analyse a review |
| GET | `/reviews` | Retrieve restaurant reviews |
| GET/POST | `/sentiment/analyze` | Sentiment prediction |
| POST | `/chat` | Conversational food discovery |

## ⚠️ Current Limitations

- Delivery-platform prices are illustrative demo values, not live Swiggy or Zomato prices.
- Official delivery-platform integrations require approved access.
- IndiaRestros API availability depends on the external provider.
- Restaurant discovery depends on external API availability and local fallback data.
- Sentiment classification currently supports Positive and Negative labels.
- Recommendation quality depends on the available restaurant attributes.

## 🎯 Project Objective

FoodSphere AI demonstrates how external APIs, machine learning, natural language processing, recommendation systems, and backend development can be combined to build an intelligent food discovery application.

The goal is to make restaurant discovery and comparison easier through a conversational and data-driven experience.

## 👨‍💻 Author

**Arul Kumar**

AI & Data Science Engineer

GitHub: https://github.com/Arulkumar22
