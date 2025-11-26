# utils/sentiment_model.py

import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# 3-label model: [negative, neutral, positive]
MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"


def load_sentiment_model():
    """
    Load tokenizer + model and move model to CPU/GPU device.
    Returns: (tokenizer, model, device)
    """
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    model.eval()
    return tokenizer, model, device


def compute_batch_polarity(texts, tokenizer, model, device):
    """
    Compute polarity and label for a batch of texts.

    Returns:
        polarities: list of floats in [-1, +1]
        labels: list of "negative" | "neutral" | "positive"
    """
    if not texts:
        return [], []

    inputs = tokenizer(
        texts,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=256,
    ).to(device)

    with torch.no_grad():
        logits = model(**inputs).logits
        probs = F.softmax(logits, dim=1).cpu().numpy()

    polarities = []
    labels = []

    for p in probs:
        # Model labels: [negative, neutral, positive]
        p_neg = float(p[0])
        p_neu = float(p[1])
        p_pos = float(p[2])

        polarity = p_pos - p_neg  # in [-1, +1]
        polarities.append(polarity)

        if p_pos >= max(p_neg, p_neu):
            labels.append("positive")
        elif p_neg >= max(p_pos, p_neu):
            labels.append("negative")
        else:
            labels.append("neutral")

    return polarities, labels
