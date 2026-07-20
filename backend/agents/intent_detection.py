"""
Module 3 - Intent Detection Agent.

Determines whether a customer query belongs to: Billing, Refund, Product,
Technical Support, Complaint, or General FAQ.

Primary path: a lightweight scikit-learn classifier trained on the sample
Banking77-style dataset (see backend/training/train_intent_classifier.py).
Fallback path: zero-shot classification via the Hugging Face Inference API
(facebook/bart-large-mnli) so the system still works before the classifier
has been trained.
"""
import os
import joblib
from backend.config import settings

MODEL_PATH = os.path.join(settings.INTENT_MODEL_DIR, "intent_classifier.joblib")
LABEL_MAP_PATH = os.path.join(settings.INTENT_MODEL_DIR, "label_map.joblib")

CANDIDATE_LABELS = ["billing", "refund", "technical_support", "product", "complaint", "general_faq"]

FINE_TO_COARSE = {
    "card_arrival": "technical_support",
    "card_payment_fee_charged": "billing",
    "transfer_not_received_by_recipient": "technical_support",
    "transfer_fee_charged": "billing",
    "declined_transfer": "technical_support",
    "pending_transfer": "technical_support",
}


def _load_local_classifier():
    if os.path.exists(MODEL_PATH) and os.path.exists(LABEL_MAP_PATH):
        clf = joblib.load(MODEL_PATH)
        label_map = joblib.load(LABEL_MAP_PATH)
        return clf, label_map
    return None, None


_clf, _label_map = _load_local_classifier()


def _zero_shot_hf(query: str):
    from huggingface_hub import InferenceClient

    client = InferenceClient(provider="hf-inference", api_key=settings.HUGGINGFACE_API_KEY)
    result = client.zero_shot_classification(
        model="facebook/bart-large-mnli",
        text=query,
        candidate_labels=CANDIDATE_LABELS,
        multi_label=True,
    )
    return [(label, score) for label, score in zip(result.labels, result.scores) if score > 0.3]


def _keyword_fallback(query: str):
    q = query.lower()
    hits = []
    keyword_map = {
        "billing": ["pay", "invoice", "subscription", "charge", "bill", "premium", "renew"],
        "refund": ["refund", "money back", "reimburse", "return my"],
        "technical_support": ["login", "password", "error", "bug", "install", "not working", "crash", "locked"],
        "product": ["feature", "price", "compare", "available", "spec"],
        "complaint": ["complain", "angry", "unacceptable", "frustrated", "disappointed", "terrible"],
        "general_faq": ["hours", "contact", "policy", "shipping", "warranty"],
    }
    for label, keywords in keyword_map.items():
        if any(k in q for k in keywords):
            hits.append((label, 0.6))
    return hits or [("general_faq", 0.4)]


def detect_intents(query: str):
    """Returns a list of (intent_label, confidence) tuples. May return
    multiple intents (e.g. billing + technical_support) to support Module 4's
    multi-agent routing example."""
    if _clf is not None:
        try:
            proba = _clf.predict_proba([query])[0]
            classes = _clf.classes_
            results = sorted(zip(classes, proba), key=lambda x: -x[1])
            top = [(_label_map.get(c, c), float(p)) for c, p in results if p > 0.15][:2]
            if top:
                return top
        except Exception:
            pass
    try:
        return _zero_shot_hf(query)
    except Exception:
        return _keyword_fallback(query)
