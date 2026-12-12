import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parent.parent

chunks = json.load(open(BASE / "week1" / "chunks.json", encoding="utf-8"))
texts = [c["text"] for c in chunks]
vectorizer = TfidfVectorizer(stop_words="english")
matrix = vectorizer.fit_transform(texts)


def tfidf_search(question, k=3):
    q = vectorizer.transform([question])
    scores = cosine_similarity(q, matrix)[0]
    top = scores.argsort()[::-1][:k]
    return [{"score": float(scores[i]), **chunks[i]} for i in top]