# FoodSphere AI

**An Intelligent Conversational Food Discovery and Recommendation Platform**

FoodSphere AI is an AI-powered food discovery platform designed to help users find restaurants, explore food options, compare prices across delivery platforms, and receive personalized recommendations through a conversational interface.

## Project Objectives

The goal is to combine Machine Learning, Deep Learning, and Generative AI to solve practical food discovery and recommendation problems.

## Planned Features

1. **Conversational Food Discovery** – Find food and restaurants using natural-language queries.
2. **Budget-Based Discovery** – Discover suitable food options within a user's budget.
3. **Restaurant Comparison** – Compare restaurants based on ratings, prices, distance, and cuisine.
4. **Customer Feedback Analysis** – Analyze customer reviews using sentiment classification.
5. **Personalized Recommendations** – Recommend restaurants and food based on user preferences and interaction history.
6. **Cross-Platform Price Comparison** – Compare available food prices and estimated order totals across supported delivery platforms.

## Technology Stack

- **Programming Language:** Python
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn, XGBoost
- **Deep Learning:** PyTorch or TensorFlow
- **Generative AI:** Ollama / Groq
- **AI Frameworks:** LangChain, LangGraph
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Database:** PostgreSQL
- **Version Control:** Git and GitHub

## High-Level Architecture

```text
User
  |
Streamlit Frontend
  |
FastAPI Backend
  |
AI Application Layer
  |-------------------|
  |                   |
LangGraph          Python Services
Workflow           ML / DL / Business Logic
  |                   |
  |---------------|
          |
      PostgreSQL
```

## Project Structure

```text
FoodSphere-AI/
├── frontend/
├── backend/
├── ai/
├── ml/
├── dl/
├── data/
├── notebooks/
├── scripts/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Project Status

**Currently in development.**

The initial repository structure and project configuration are being prepared. Features will be implemented incrementally and tested as development progresses.

## Important Note

Restaurant information and delivery-platform prices will depend on available datasets and permitted data sources. Live prices and availability will only be shown when supported by reliable, authorized sources.

## Future Goal

Build a practical, maintainable AI application that demonstrates how Machine Learning, Deep Learning, and Generative AI can work together to solve real-world problems.