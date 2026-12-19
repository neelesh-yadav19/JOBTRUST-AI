"""ML pipeline: load -> clean -> split -> TF-IDF -> LogReg & RandomForest -> evaluate -> save best.

Usage (from project root):
    python -m ai_engine.train                              # uses EMSCAD if present, else sample
    python -m ai_engine.train --data dataset/fake_job_postings.csv

No data leakage: the train/test split happens BEFORE TF-IDF; the vectoriser is fitted
inside a Pipeline on training data only.
"""
import argparse
import json
import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from .preprocess import clean_text

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEXT_COLS = ["title", "company_profile", "description", "requirements", "benefits"]


def load(path):
    df = pd.read_csv(path)
    print("Shape:", df.shape)
    print("Class balance:\n", df["fraudulent"].value_counts())
    print("Missing values:\n", df[[c for c in TEXT_COLS if c in df.columns]].isna().sum())
    return df


def build_text(df):
    cols = [c for c in TEXT_COLS if c in df.columns]
    df = df.copy()
    df[cols] = df[cols].fillna("")
    df = df.drop_duplicates(subset=cols)  # duplicates across split = leakage
    text = df[cols].astype(str).agg(" ".join, axis=1).map(clean_text)
    return text, df["fraudulent"].astype(int)


def metrics(y_true, y_pred):
    return {"accuracy": round(accuracy_score(y_true, y_pred), 4),
            "precision": round(precision_score(y_true, y_pred, zero_division=0), 4),
            "recall": round(recall_score(y_true, y_pred, zero_division=0), 4),
            "f1": round(f1_score(y_true, y_pred, zero_division=0), 4),
            "confusion_matrix": confusion_matrix(y_true, y_pred).tolist()}


def main():
    ap = argparse.ArgumentParser()
    emscad = os.path.join(BASE, "dataset", "fake_job_postings.csv")
    sample = os.path.join(BASE, "dataset", "sample_fake_job_postings.csv")
    ap.add_argument("--data", default=emscad if os.path.exists(emscad) else sample)
    a = ap.parse_args()
    if not os.path.exists(a.data):
        from .make_sample_dataset import main as mk
        mk()
    print("Using dataset:", a.data)
    X, y = build_text(load(a.data))
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    def tfidf():
        return TfidfVectorizer(max_features=20000, ngram_range=(1, 2), min_df=2, stop_words="english", sublinear_tf=True)

    candidates = {
        "logistic_regression": Pipeline([("tfidf", tfidf()), ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))]),
        "random_forest": Pipeline([("tfidf", tfidf()), ("clf", RandomForestClassifier(n_estimators=200, class_weight="balanced", n_jobs=-1, random_state=42))]),
    }
    results, best_name, best_f1 = {}, None, -1
    for name, pipe in candidates.items():
        pipe.fit(Xtr, ytr)
        m = metrics(yte, pipe.predict(Xte))
        results[name] = m
        print(f"\n== {name} ==")
        for k, v in m.items():
            print(k, v)
        if m["f1"] > best_f1:
            best_name, best_f1 = name, m["f1"]
    os.makedirs(os.path.join(BASE, "models"), exist_ok=True)
    joblib.dump(candidates[best_name], os.path.join(BASE, "models", "fake_job_model.joblib"))
    with open(os.path.join(BASE, "models", "metrics.json"), "w") as f:
        json.dump({"dataset": os.path.basename(a.data), "best_model": best_name, "test_size": len(yte), "results": results}, f, indent=2)
    print("\nSaved best model:", best_name)


if __name__ == "__main__":
    main()
