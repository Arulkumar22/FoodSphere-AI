# FoodSphere AI

**An Intelligent Conversational Food Discovery and Recommendation Platform**

FoodSphere AI is an AI-powered food discovery platform that helps users discover restaurants, explore food options, compare restaurants, and receive recommendations through a conversational AI interface.

The project combines Python-based services, local LLM integration, and AI workflows to demonstrate practical applications of Generative AI.

## Project Objectives

The goal is to combine Machine Learning, Deep Learning, and Generative AI to solve practical food discovery and recommendation problems.

## Features

### Implemented in the MVP

1. **Conversational Food Discovery** – Find restaurants using natural-language queries through an AI-powered chat interface.
2. **Budget-Based Discovery** – Filter restaurants based on cuisine and maximum budget.
3. **Restaurant Comparison** – Compare restaurants using available attributes such as cuisine, demo price, and location.
4. **Customer Feedback Analysis** – Classify customer reviews into positive, negative, and neutral sentiment using a keyword-based baseline.
5. **Restaurant Recommendations** – Recommend restaurants based on cuisine preferences and budget using a rule-based baseline.

### Planned Features

6. **Personalized Recommendations** – Develop ML-based recommendations using user preferences and interaction history.
7. **Advanced Sentiment Analysis** – Implement a trained ML/DL sentiment classification model.
8. **Cross-Platform Price Comparison** – Compare food prices and estimated order totals across supported delivery platforms using authorized data sources.

## Technology Stack

- **Programming Language:** Python
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn (planned)
- **Deep Learning:** PyTorch or TensorFlow (planned)
- **LLM:** Llama 3.2 through Ollama
- **AI Frameworks:** LangChain, LangGraph
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Data Storage:** CSV files (current MVP)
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
              /          \
             /            \
    Restaurant Agent    Sentiment Service
          |                    |
      LangChain             Keyword-Based
      Restaurant Tool       Sentiment Analysis
          |
      Ollama LLM
      (Llama 3.2)

    Python Services
          |
    Restaurant Dataset
        (CSV)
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

## Data Source and Limitations

The initial restaurant dataset is collected from OpenStreetMap.

Current MVP limitations:

- Restaurant coverage depends on the available OpenStreetMap records.
- Restaurant prices are synthetic demo values used for application testing, not actual restaurant prices.
- Restaurant recommendations currently use cuisine and budget filtering rather than a trained ML model.
- Sentiment analysis currently uses keyword matching rather than a trained ML/DL model.
- Live delivery-platform prices and availability are not currently integrated.

Live prices and availability will only be introduced through reliable, authorized data sources.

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

**Initial MVP implemented and tested.**

The current application supports restaurant discovery, restaurant comparison, basic recommendations, customer review sentiment analysis, and conversational AI interaction.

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

