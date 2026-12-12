import json
from pathlib import Path
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parent.parent

chunks = json.load(open(BASE / "week1" / "chunks.json", encoding="utf-8"))
texts = [c["text"] for c in chunks]

model = SentenceTransformer("all-MiniLM-L6-v2")   # small and free
embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
embeddings = np.array(embeddings, dtype="float32")

index = faiss.IndexFlatIP(embeddings.shape[1])    # inner product = cosine for normalized vectors
index.add(embeddings)

faiss.write_index(index, str(BASE / "week2" / "notes.index"))
print("Indexed", index.ntotal, "chunks")