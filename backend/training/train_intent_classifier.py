"""
Trains the Intent Detection Agent's classifier (Module 3) on Banking77-style
intent data.

Input format: a tab-separated file with columns `text \t fine_grained_label`
(this matches the provided sampleBankingData.csv). For the full project,
download the real Banking77 dataset from:
    https://huggingface.co/datasets/PolyAI/banking77
and point --data at train.csv (same two-column format).

The fine-grained labels (e.g. "card_arrival") are mapped to the 6 coarse
routing categories used by the Agent Router (billing, refund,
technical_support, product, complaint, general_faq) via FINE_TO_COARSE in
backend/agents/intent_detection.py. Add more mappings there as you bring in
more of the real Banking77 label set (77 labels total).

Usage:
    python -m backend.training.train_intent_classifier --data datasets/sampleBankingData.csv
"""
import argparse
import os
import sys
import csv
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split

from backend.config import settings
from backend.agents.intent_detection import FINE_TO_COARSE


def load_dataset(path: str):
    """Loads intent-training data. Handles:
    - The tab-separated sample file (text \t label, no header)
    - The real Banking77 train.csv/test.csv from Hugging Face / Kaggle, which
      is comma-separated with a header row: text,category
    - Large free-text fields (e.g. long complaint narratives) that exceed
      Python's default csv field-size limit
    - A friendly error if a JSON file is passed by mistake (that data belongs
      to prepare_complaint_data.py, not this script)
    """
    if path.lower().endswith(".json"):
        raise SystemExit(
            f"'{path}' looks like a JSON file. This script trains the intent "
            f"classifier on CSV/TSV text+label data (e.g. Banking77 or "
            f"sampleBankingData.csv). For the CFPB complaint JSON export, use:\n"
            f"    python -m backend.training.prepare_complaint_data --data {path}"
        )

    # Some datasets (e.g. long complaint narratives) have fields well over the
    # 131072-char default limit. Raise it as high as the platform allows.
    max_int = sys.maxsize
    while True:
        try:
            csv.field_size_limit(max_int)
            break
        except OverflowError:
            max_int = int(max_int / 10)

    with open(path, newline="", encoding="utf-8") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters="\t,")
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = "\t"

        reader = csv.reader(f, delimiter=delimiter)
        rows = list(reader)

    if not rows:
        return [], []

    # Skip a header row like "text,category" or "text,label"
    first_row_lower = [c.strip().lower() for c in rows[0][:2]]
    if first_row_lower[:2] in (["text", "category"], ["text", "label"], ["text", "intent"]):
        rows = rows[1:]

    texts, labels = [], []
    for row in rows:
        if len(row) < 2:
            continue
        text, fine_label = row[0].strip(), row[1].strip()
        if not text or not fine_label:
            continue
        texts.append(text)
        labels.append(fine_label)
    return texts, labels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="datasets/sampleBankingData.csv")
    parser.add_argument("--out", default=settings.INTENT_MODEL_DIR)
    args = parser.parse_args()

    texts, fine_labels = load_dataset(args.data)
    print(f"Loaded {len(texts)} examples covering {len(set(fine_labels))} fine-grained intents.")

    if len(texts) < 10:
        print("WARNING: very small sample dataset detected. This is fine for a quick "
              "pipeline smoke-test, but download the full Banking77 dataset "
              "(https://huggingface.co/datasets/PolyAI/banking77) for real training.")

    # Build coarse label for every example (falls back to 'general_faq' if the
    # fine-grained label isn't in our mapping yet)
    coarse_labels = [FINE_TO_COARSE.get(lbl, "general_faq") for lbl in fine_labels]

    # The provided sample file is a tiny excerpt (often a single fine-grained
    # intent). A classifier needs >=2 classes, so seed a few synthetic
    # examples per remaining category. Remove this block once you train on
    # the full Banking77 dataset, which already covers all categories.
    if len(set(coarse_labels)) < 2:
        seed_examples = {
            "billing": ["I was charged twice for my subscription", "Why is my invoice higher this month?"],
            "refund": ["I want a refund for my last order", "Please refund my payment, item was defective"],
            "technical_support": ["I can't log into my account", "The app keeps crashing on startup"],
            "product": ["What features does the premium plan include?", "Is this product available in blue?"],
            "complaint": ["This service is unacceptable and I am extremely frustrated", "I want to file a formal complaint"],
            "general_faq": ["What are your business hours?", "What is your shipping policy?"],
        }
        for label, examples in seed_examples.items():
            texts.extend(examples)
            coarse_labels.extend([label] * len(examples))
        print("NOTE: seeded synthetic examples for missing categories (sample data was too small).")

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
        ("clf", LogisticRegression(max_iter=1000)),
    ])

    num_classes = len(set(coarse_labels))
    # Stratified splitting requires the test partition to contain at least
    # one example of every class. With small datasets, a fixed 0.25 test_size
    # can round down below num_classes and crash — so size the test set
    # explicitly and skip the split entirely if there still isn't enough data.
    min_test_size = num_classes
    can_stratify = num_classes > 1 and len(texts) >= num_classes * 2

    if can_stratify:
        test_size = max(min_test_size, round(len(texts) * 0.25))
        test_size = min(test_size, len(texts) - num_classes)  # leave enough for training too
        if test_size >= num_classes:
            X_train, X_test, y_train, y_test = train_test_split(
                texts, coarse_labels, test_size=test_size, random_state=42, stratify=coarse_labels
            )
        else:
            can_stratify = False

    if not can_stratify:
        print("NOTE: dataset too small/imbalanced to hold out a stratified test "
              "split — evaluating on the training set instead. This is expected "
              "for the sample data; use the full Banking77 dataset for a real split.")
        X_train, y_train = texts, coarse_labels
        X_test, y_test = texts, coarse_labels

    pipeline.fit(X_train, y_train)
    acc = pipeline.score(X_test, y_test)
    print(f"Validation accuracy: {acc:.2f}")

    os.makedirs(args.out, exist_ok=True)
    joblib.dump(pipeline, os.path.join(args.out, "intent_classifier.joblib"))
    # label_map is identity here since predict_proba already returns coarse labels
    joblib.dump({c: c for c in set(coarse_labels)}, os.path.join(args.out, "label_map.joblib"))
    print(f"Model saved to {args.out}")


if __name__ == "__main__":
    main()