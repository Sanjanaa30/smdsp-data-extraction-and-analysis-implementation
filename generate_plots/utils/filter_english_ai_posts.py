import os
import pandas as pd
from langdetect import detect, LangDetectException

BASE_DIR = os.path.dirname(os.path.dirname(__file__))   # generate_plots
INPUT_FILE = os.path.join(BASE_DIR, "output", "ai_related_posts_sample.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "output", "EN_ai_related_posts_sample.csv")

def safe_detect_lang(text: str) -> str:
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"

df = pd.read_csv(INPUT_FILE)
df["lang"] = df["text"].astype(str).apply(safe_detect_lang)
df_en = df[df["lang"] == "en"]

df_en.to_csv(OUTPUT_FILE, index=False)
print(f"Saved English-only posts to {OUTPUT_FILE}")
