from answer import answer

questions = [
    "What is the convoy effect?",
    "What is the difference between a mechanism and a policy?",
    "What is a zombie process?",
    "How does MLFQ stop a program from gaming the scheduler?",
    "What is the valid bit in a page table entry?",
    "Why does paging make memory access slower?",
    "What is the difference between user mode and kernel mode?",
    "Why is Round Robin bad for turnaround time?",
    "Who won the cricket world cup?",              # not in notes
    "How do I train a neural network?", 
    "How is turnaround time calculated?",
    "What is the priority boost in MLFQ?",
    "What is amortization in scheduling?",
    "Why do two copies of the mem program print the same address?",
    "What is the Banker's algorithm for deadlock avoidance?",   # not in notes           # not in notes
]

with open("test_answers.md", "w", encoding="utf-8") as f:
    for q in questions:
        text, sources = answer(q)
        src = ", ".join(f"{s['metadata']['source']} p.{s['metadata']['page']}" for s in sources)
        f.write(f"## {q}\n\n{text}\n\nSources retrieved: {src}\n\n---\n\n")
        print("done:", q)