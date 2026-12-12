import json
from pathlib import Path
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parent.parent   # the notes-chatbot folder

chunks = json.load(open(BASE / "week1" / "chunks.json", encoding="utf-8"))
index = faiss.read_index(str(BASE / "week2" / "notes.index"))
model = SentenceTransformer("all-MiniLM-L6-v2")

def search(question, k=3):
    q = model.encode([question], normalize_embeddings=True)
    q = np.array(q, dtype="float32")
    scores, ids = index.search(q, k)
    results = []
    for score, i in zip(scores[0], ids[0]):
        results.append({"score": float(score), **chunks[i]})
    return results


if __name__ == "__main__":
    question = input("Ask a question: ")
    for r in search(question):
        print(f"\n[{r['metadata']['source']} p.{r['metadata']['page']}] score={r['score']:.2f}")
        print(r["text"][:300], "...")