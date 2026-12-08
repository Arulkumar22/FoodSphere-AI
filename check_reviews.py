import pandas as pd

df = pd.read_csv(
    "data/raw/restaurant_reviews/yelp_labelled.txt",
    sep="\t",
    header=None,
    names=["review", "sentiment"]
)

df = df.drop_duplicates(subset=["review"]).reset_index(drop=True)

# print("Dataset shape after removing duplicates:", df.shape)
# print("\nSentiment distribution:")
# print(df["sentiment"].value_counts())

from sklearn.model_selection import train_test_split

X = df["review"]
y = df["sentiment"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))


# print("Missing values:")
# print(df.isnull().sum())

# print("\nDuplicate reviews:")
# print(df["review"].duplicated().sum())

# print("\nSample reviews:")
# print(df.sample(5, random_state=42).to_string(index=False))