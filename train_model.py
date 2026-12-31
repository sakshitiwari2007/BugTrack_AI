import os
import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_PATH = os.path.join(BASE_DIR, "dataset", "bug_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")

os.makedirs(MODEL_DIR, exist_ok=True)

data = pd.read_csv(DATA_PATH)

X = data["description"]
y = data["category"]

model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

model.fit(X, y)

MODEL_PATH = os.path.join(MODEL_DIR, "bug_model.pkl")

with open(MODEL_PATH, "wb") as file:
    pickle.dump(model, file)

print("🐞 BUGTRACK AI MODEL TRAINED SUCCESSFULLY!")
print("Model saved inside models folder.")