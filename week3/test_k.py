import time
from answer import answer

tests = [
    "How does MLFQ stop a program from gaming the scheduler?",
    "Why does paging make memory access slower?",
]

for k in (2, 3, 5):
    print(f"\n===== k={k} =====")
    for q in tests:
        text, sources = answer(q, k=k)
        found = ", ".join(f"{s['metadata']['source']} p.{s['metadata']['page']}" for s in sources)
        print("\nQ:", q)
        print(text)
        print("Retrieved:", found)
        time.sleep(5)    # avoids rate-limit errors