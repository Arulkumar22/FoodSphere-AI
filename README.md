# FoodSphere AI

**An Intelligent Conversational Food Discovery and Recommendation Platform**

FoodSphere AI is an AI-powered food discovery platform that helps users discover restaurants, explore individual food items and their prices, compare restaurants, and receive cuisine-based recommendations through a conversational AI interface.

The project combines Python-based services, local LLM integration, and AI workflows to demonstrate practical applications of Generative AI.

## Project Objectives

The goal is to combine Machine Learning, Deep Learning, and Generative AI to solve practical food discovery and recommendation problems.

## Features

### Implemented in the MVP

1. **Conversational Food Discovery** – Find restaurants and food items using natural-language queries through an AI-powered chatbot.
2. **Restaurant Discovery** – Search restaurants using available information such as restaurant names and cuisine.
3. **Food Menu Search** – Search individual food items by name, city, and maximum budget, using menu data from IndiaRestros.
4. **Restaurant Comparison** – Compare restaurants using available attributes such as cuisine and geographic location.
5. **Customer Feedback Analysis** – Classify customer reviews into positive, negative, and neutral sentiment using a keyword-based baseline.
6. **Restaurant Recommendations** – Recommend restaurants based on cuisine preferences using a rule-based baseline.

### Planned Features

7. **Personalized Recommendations** – Develop ML-based recommendations using user preferences and interaction history.
8. **Advanced Sentiment Analysis** – Implement a trained ML/DL sentiment classification model.
9. **Cross-Platform Price Comparison** – Compare food prices and estimated order totals across supported delivery platforms using authorized data sources.

## Technology Stack

- **Programming Language:** Python
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn (planned)
- **Deep Learning:** PyTorch or TensorFlow (planned)
- **LLM:** Llama 3.2 through Ollama
- **AI Frameworks:** LangChain, LangGraph
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Restaurant Data:** OpenStreetMap
- **Menu Data:** IndiaRestros API
- **Current Data Storage:** CSV files
- **Future Database:** PostgreSQL
- **Version Control:** Git and GitHub

## Architecture

```text
                       User
                         |
                 Streamlit Frontend
                         |
                   FastAPI Backend
                         |
                 LangGraph Workflow
                         |
                Request Classification
                   /           \
                  /             \
        Restaurant Agent    Sentiment Service
               |                   |
          LangChain             Keyword-Based
          Agent Tools           Sentiment Analysis
           /       \
          /         \
Search Restaurants  Search Food Menu
       |                  |
 OpenStreetMap       IndiaRestros API
 Restaurant Data     Individual Dish Data
          \             /
           \           /
              Ollama LLM
              Llama 3.2
```

## Project Structure

```text
FoodSphere-AI/
├── frontend/
│   ├── components/
│   ├── pages/
│   └── app.py
├── backend/
│   └── app/
│       ├── api/
│       ├── core/
│       ├── database/
│       ├── schemas/
│       ├── services/
│       │   ├── restaurant_service.py
│       │   └── menu_service.py
│       └── main.py
├── ai/
│   ├── llm/
│   ├── agents/
│   └── tools/
├── ml/
│   ├── preprocessing/
│   ├── recommendation/
│   ├── training/
│   └── evaluation/
├── dl/
│   └── sentiment/
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
├── notebooks/
├── scripts/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Data Sources and Limitations

### Restaurant Dataset

The initial restaurant dataset is collected from OpenStreetMap.

- Contains restaurant information such as names, cuisine, coordinates, and other available attributes.
- Coverage depends on the available OpenStreetMap records.
- OpenStreetMap data is subject to its Open Database Licence (ODbL).

### Food Menu Dataset

Individual food-item prices are retrieved through the IndiaRestros API.

- Supports food searches using dish names, cities, and maximum prices.
- Returns individual menu items with restaurant names, prices, categories, and other available details.
- Menu information is periodically refreshed by the provider and should not be considered guaranteed real-time pricing.
- Listed prices may differ from final ordering costs, including taxes, delivery charges, and platform fees.

### Current MVP Limitations

- Restaurant-level average prices are not used because reliable restaurant-wide pricing is unavailable.
- Restaurant recommendations currently use cuisine filtering, not a trained ML model.
- Restaurant comparison uses available restaurant attributes rather than actual menu-price comparisons.
- Sentiment analysis currently uses keyword matching rather than a trained ML/DL model.
- Live delivery-platform prices and availability are not currently integrated.

Data usage and redistribution must follow the respective providers' terms and licences.

## Running the Project

### 1. Clone the repository

```bash
git clone https://github.com/Arulkumar22/FoodSphere-AI.git
cd FoodSphere-AI
```

### 2. Create and activate the Conda environment

```bash
conda create -n FoodSphere python=3.11
conda activate FoodSphere
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start Ollama

Ensure Ollama is installed and the Llama 3.2 model is available.

```bash
ollama pull llama3.2
```

### 5. Start FastAPI

Run from the project root:

```bash
uvicorn backend.app.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### 6. Start Streamlit

Open another terminal, activate the FoodSphere environment, navigate to the project root, and run:

```bash
streamlit run frontend/app.py
```

## Project Status

**MVP implemented and tested.**

The current application supports:

- Restaurant discovery
- Individual food-item search with menu prices
- Restaurant comparison
- Cuisine-based restaurant recommendations
- Customer review sentiment analysis
- Conversational AI interaction using LangChain and LangGraph

Further development will focus on improving recommendation intelligence, sentiment classification, data management, and application reliability.

## Future Goals

- Implement ML-based personalized recommendations.
- Develop a trained sentiment classification model.
- Integrate PostgreSQL for structured data management.
- Explore authorized cross-platform food price integrations.
- Improve AI workflow capabilities.
- Add automated tests and deploy the application.

## Author

**Arul Kumar**