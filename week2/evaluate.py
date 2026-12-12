import json
from pathlib import Path
from search import search
from tfidf_search import tfidf_search

BASE = Path(__file__).resolve().parent.parent

questions = json.load(open(BASE / "week2" / "eval_questions.json", encoding="utf-8"))


def is_hit(results, item):
    return any(
        r["metadata"]["source"] == item["source"] and r["metadata"]["page"] == item["page"]
        for r in results
    )


def evaluate(name, search_fn):
    hits = 0
    missed = []
    for item in questions:
        results = search_fn(item["question"], k=3)
        if is_hit(results, item):
            hits += 1
        else:
            missed.append((item, results))
    print(f"{name} hit@3: {hits / len(questions):.3f}  ({hits}/{len(questions)})")
    return missed


missed_emb = evaluate("Embeddings", search)
missed_tfidf = evaluate("TF-IDF", tfidf_search)

print("\nMISSED by embeddings:")
for item, results in missed_emb:
    got = ", ".join(f"{r['metadata']['source']} p.{r['metadata']['page']}" for r in results)
    print(f"- {item['question']}")
    print(f"    expected: {item['source']} p.{item['page']}  |  got: {got}")