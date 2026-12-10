
from pathlib import Path

# Get the project root directory
ROOT = Path(__file__).resolve().parent

# Define project folders
folders = [
    "frontend/components",
    "frontend/pages",

    "backend/app/api",
    "backend/app/core",
    "backend/app/database",
    "backend/app/schemas",
    "backend/app/services",

    "ai/llm",
    "ai/agents",
    "ai/tools",

    "ml/preprocessing",
    "ml/recommendation",
    "ml/training",
    "ml/evaluation",

    "dl/sentiment/preprocessing",
    "dl/sentiment/training",
    "dl/sentiment/evaluation",

    "data/raw",
    "data/processed",
    "data/external",

    "notebooks",
    "scripts",
    "tests",
    "docs",
]

# Create all folders
for folder in folders:
    path = ROOT / folder
    path.mkdir(parents=True, exist_ok=True)
    print(f"Created: {folder}")

print("\nFoodSphere AI structure created successfully!")
