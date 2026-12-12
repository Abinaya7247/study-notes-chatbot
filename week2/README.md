# Week 2: Search That Works

This folder contains the search part of my Study-Notes Chatbot. Given a question, it finds the most relevant chunks from my Operating Systems notes (chapters from *Operating Systems: Three Easy Pieces*), and I measure how good the search is.

## What I built

- **Embedding search:** each chunk is turned into a vector with `all-MiniLM-L6-v2` (sentence-transformers) and stored in a FAISS index. A question is embedded the same way and the closest chunks are returned using cosine similarity.
- **Baseline:** TF-IDF keyword search with scikit-learn, so I can compare embeddings against a simple method.
- **Evaluation:** 40 questions written from my notes, each with the correct file and page. A search counts as a **hit@3** if the correct file and page appear in the top 3 results.

## Data

5 PDFs: `intro.pdf`, `cpu-intro.pdf`, `cpu-sched.pdf`, `cpu-sched-mlfq.pdf`, `vm-paging.pdf`.
After the Week 1 cleaning and chunking, the 150-word setting gave **240 chunks**.

## Results

| Method | Chunk size / overlap | hit@3 |
|---|---|---|
| Embeddings (MiniLM + FAISS) | 400 / 50 words | 0.675 (27/40) |
| TF-IDF | 400 / 50 words | 0.875 (35/40) |
| Embeddings (MiniLM + FAISS) | 150 / 30 words | **0.800 (32/40)** |
| TF-IDF | 150 / 30 words | 0.850 (34/40) |

Screenshots of the runs are in `screenshots/`:

![400-word chunks](screenshots/eval_400.png)
![150-word chunks](screenshots/eval_150.png)

## What I learned

- **Smaller chunks helped embeddings a lot.** The embedding score went from 0.675 to 0.800. `all-MiniLM-L6-v2` only reads about 256 tokens, so 400-word chunks were being cut off and the end of each chunk was ignored. 150-word chunks fit the model better.
- **TF-IDF stayed strong, but dropped slightly** (0.875 to 0.850). My questions reuse exact words from the notes, which is what keyword search is good at.
- **The gap between the methods got much smaller** (0.200 before, 0.050 after). With only 40 questions, one question is worth 2.5 points, so small differences should not be over-trusted.
- Every time the chunk size changes, the FAISS index must be rebuilt with `build_index.py`, otherwise results do not match the chunks.

## Decision

I am keeping **150-word chunks with 30-word overlap** for the next weeks. It gave the best embedding score, and embeddings (with their understanding of meaning) are what I want for the chatbot in Week 3. This is smaller than the suggested 300 to 500 words because of the model's 256-token limit.

## Questions the embedding search missed (150-word chunks)

| Question | Expected | Got | My guess |
|---|---|---|---|
| Why does the multi-threaded counter program give a wrong final value? | intro p.9 | intro p.8 (x3) | Near miss. The explanation starts at the end of page 8 and finishes on page 9, so the answer is split across two pages. |
| What is a process? | cpu-intro p.1 | cpu-intro p.10, p.2 | Page 10 has a summary box that repeats the definition, so it is a reasonable alternative answer. |
| What two problems is the Multi-Level Feedback Queue trying to solve? | mlfq p.1 | mlfq p.2, p.10, p.4 | The pages returned also talk about MLFQ goals and rules, so they compete with page 1. |
| What is an allotment in MLFQ? | mlfq p.3 | mlfq p.2, p.10 (x2) | The rules summary on page 10 mentions allotment again, so it scored higher than the definition on page 3. |
| What is starvation in MLFQ and how can a program game the scheduler? | mlfq p.5 | mlfq p.2, p.2, p.8 | Two questions in one. The answer spans pages 5 and 6, and page 8 also discusses gaming. |
| What is paging and what are page frames? | vm-paging p.1 | vm-paging p.5, p.3, p.2 | Later pages repeat the terms "page" and "page frame" many times. |
| How large is a linear page table for a 32-bit address space with 4KB pages? | vm-paging p.5 | vm-paging p.14, p.6, p.14 | The homework questions on page 14 talk about page table size, which distracts the search. |
| Why does paging make memory access slower? | vm-paging p.8 | vm-paging p.3, p.12, p.2 | The summary on page 12 also says paging makes the machine slower, so it competes with page 8. |

**Pattern:** most misses are not total failures. The search often returned a neighbouring page or a summary page that really does discuss the same topic. My evaluation only accepts one correct page per question, so hit@3 is stricter than it needs to be. A future improvement is to allow more than one acceptable page for each question.

## Files in this folder

| File | What it does |
|---|---|
| `build_index.py` | Creates embeddings for all chunks and saves the FAISS index (`notes.index`) |
| `search.py` | Embedding search function |
| `tfidf_search.py` | TF-IDF keyword search baseline |
| `eval_questions.json` | The 40 test questions with expected file and page |
| `evaluate.py` | Calculates hit@3 for both methods and lists missed questions |
| `results_400.txt`, `results_150.txt` | Saved output of the evaluation runs |
| `screenshots/` | Terminal screenshots of the results |

## How to run

From the project folder, with the virtual environment active:

```
pip install pypdf sentence-transformers faiss-cpu scikit-learn numpy
python week1/build_chunks.py
cd week2
python build_index.py
python evaluate.py
```

## Next step

Week 3: send the top chunks to Gemini so it answers using only my notes, and show the source file and page for every answer.