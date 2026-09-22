import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "dataset.csv")
OUT = os.path.join(BASE, "model")

df = pd.read_csv(DATA).dropna()
df["label"] = df["label"].str.lower().str.strip()

X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], test_size=0.25, random_state=42, stratify=df["label"]
)

vectorizer = TfidfVectorizer(ngram_range=(1,2), lowercase=True, sublinear_tf=True)
Xtr = vectorizer.fit_transform(X_train)
Xte = vectorizer.transform(X_test)

model = LogisticRegression(max_iter=1000, class_weight="balanced")
model.fit(Xtr, y_train)

pred = model.predict(Xte)
print("Accuracy:", round(accuracy_score(y_test, pred), 4))
print("\nClassification report:\n", classification_report(y_test, pred, zero_division=0))
print("Confusion matrix:\n", confusion_matrix(y_test, pred))

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "model.pkl"), "wb") as f:
    pickle.dump(model, f)
with open(os.path.join(OUT, "vectorizer.pkl"), "wb") as f:
    pickle.dump(vectorizer, f)

print("\nSaved model/model.pkl and model/vectorizer.pkl")
