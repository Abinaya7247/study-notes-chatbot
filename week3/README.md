# Week 3: Answer With Sources

This folder adds the "answer writer" to my Study-Notes Chatbot. For a question, it retrieves the best chunks from my Operating Systems notes (the Week 2 search), gives them to Gemini, and prints the answer with the source file and page. If the notes do not contain the answer, it says so.

## What I built

1. **Retrieve:** the Week 2 embedding search (all-MiniLM-L6-v2 + FAISS) returns the top `k` chunks for the question.
2. **Prompt:** the chunks are pasted into a prompt, each labelled with its source tag like `[cpu-sched.pdf p.3]`.
3. **Generate:** Gemini (`gemini-3.5-flash-lite`) writes an answer using only those chunks and cites the tags.
4. **Output:** the answer plus a list of the source files and pages that were retrieved.

## The prompt

```
You are a study assistant. Answer the question using ONLY the notes below.
After each fact, cite the source tag like [file.pdf p.3].
If the answer is not in the notes, reply exactly: I could not find this in the notes.

NOTES:
[source tags and chunk text]

QUESTION: ...
ANSWER:
```

The two important rules are **"ONLY the notes"**, which stops the model from using outside knowledge, and **the exact refusal sentence**, which makes a missing answer easy to detect.

## API key safety

The Gemini key is stored in a local `.env` file and loaded with `python-dotenv`. It is never written in the code, and `.env` is listed in `.gitignore`, so it is not on GitHub.

## Evaluation: 15 questions scored by hand

I ran 15 questions (k = 3) and checked each answer against the cited PDF page. The full answers are saved in `test_answers.md`.

- **correct:** matches the notes
- **partial:** right idea but something is missing
- **wrong:** incorrect, or it refused when the answer was in the notes

For questions that are not in my notes, the correct behaviour is to refuse, so a refusal counts as correct.

| # | Question | In notes? | Score | Source correct? | Notes |
|---|---|---|---|---|---|
| 1 | What is the convoy effect? | yes | correct | yes | Matches cpu-sched p.3 |
| 2 | What is the difference between a mechanism and a policy? | yes | correct | yes | "how" vs "which", cpu-intro p.3 |
| 3 | What is a zombie process? | yes | partial | yes | Said it "has not yet been cleaned up" but left out that the process has already exited |
| 4 | How does MLFQ stop a program from gaming the scheduler? | yes | wrong | n/a | False "not found". Answer is Rule 4 on mlfq p.8, which was not in the top 3 |
| 5 | What is the valid bit in a page table entry? | yes | correct | yes | Matches vm-paging p.6 |
| 6 | Why does paging make memory access slower? | yes | wrong | n/a | False "not found" at k=3. Fixed at k=5 (see experiment below) |
| 7 | What is the difference between user mode and kernel mode? | yes | correct | yes | Matches intro p.13 |
| 8 | Why is Round Robin bad for turnaround time? | yes | correct | yes | Matches cpu-sched p.8 |
| 9 | Who won the cricket world cup? | no | correct | n/a | Refused correctly |
| 10 | How do I train a neural network? | no | correct | n/a | Refused correctly |
| 11 | How is turnaround time calculated? | yes | correct | yes | Completion minus arrival, cpu-sched p.2 |
| 12 | What is the priority boost in MLFQ? | yes | wrong | n/a | False "not found". Answer is Rule 5 on mlfq p.6 |
| 13 | What is amortization in scheduling? | yes | correct | yes | Matches the tip box on cpu-sched p.8 |
| 14 | Why do two copies of the mem program print the same address? | yes | correct | yes | Private virtual address space per process, intro p.6 |
| 15 | What is the Banker's algorithm for deadlock avoidance? | no | correct | n/a | Refused correctly |

### Summary

| Score | Count |
|---|---|
| correct | 11 |
| partial | 1 |
| wrong | 3 |

All 3 wrong answers were false "not found" answers. None of the 15 answers contained invented facts.

## Experiment: changing k

I re-ran two of the failed questions with different numbers of retrieved chunks (`test_k.py`, output in `test_k_results.txt`). I ran it twice and got the same results both times.

| k | Q4: MLFQ gaming | Q6: paging is slower |
|---|---|---|
| 2 | not found (wrong) | not found (wrong) |
| 3 | not found (wrong) | not found (wrong) |
| 5 | not found (wrong) | **correct answer**, cited vm-paging p.8 and p.9 |

What I learned from it:

- **Q6 was a retrieval problem.** At k=3 the right page (vm-paging p.8) was not retrieved. At k=5 it was, and Gemini answered correctly with the right citations.
- **Q4 and Q12 are not only retrieval problems.** At k=5, page 8 of the MLFQ notes was retrieved for Q4, and for Q12 the rules summary on page 10 (which lists Rule 5) was retrieved, but Gemini still said it could not find the answer. My guess is that the retrieved 150-word chunk did not contain the exact rule text, because the rule paragraph may sit in a neighbouring chunk. I have not checked this yet.
- **Trade-off:** a bigger k gives Gemini more text, which can fix missing answers but also sends more noise and uses more of the API quota.

**Decision:** I will use `k = 5` for the chat app in Week 4, because it fixed one failure and the strict prompt still refuses out-of-notes questions.

## What I learned

- **The chatbot never made up an answer.** All 3 wrong answers were safe failures: it said "I could not find this in the notes" instead of inventing something. Every citation it gave pointed to a page that really contained the fact.
- **Retrieval decides the quality.** Gemini can only answer from the chunks it is shown. Question 6 was also missed in my Week 2 evaluation, so the Week 2 hit@3 test correctly predicted this problem.
- **One chapter caused most failures.** Two of the three wrong answers came from the MLFQ chapter, where several rules are listed close together and repeated in a summary. Chunking by 150 words may split these rules badly.
- **Strict prompt rules work.** Asking for "ONLY the notes" and an exact refusal sentence made the model refuse all three out-of-notes questions.
- **Small details slip through.** In the zombie answer, the model dropped the key detail that the process has already exited.

## Model name problem I fixed

My first run gave a `404 NOT_FOUND` error because `gemini-2.5-flash` is no longer available to new users. I changed the model name to `gemini-3.5-flash-lite`, as the error message suggested. Model names change often, so this is the one line to update if the error returns.

## Files in this folder

| File | What it does |
|---|---|
| `answer.py` | Retrieves chunks, builds the prompt, calls Gemini, prints the answer and sources |
| `run_tests.py` | Runs the 15 test questions and saves the answers |
| `test_answers.md` | The saved answers I graded by hand |
| `test_k.py` | Compares different values of k on two failed questions |
| `test_k_results.txt` | Saved output of the k experiment |
| `screenshots/` | Screenshot of a working answer |

## How to run

Create a `.env` file in the project folder with `GEMINI_API_KEY=your_key`, then:

```
pip install google-genai python-dotenv sentence-transformers faiss-cpu
cd week3
python answer.py
python run_tests.py
python test_k.py
```

Week 2 must be built first (`week2/notes.index` must exist).

## Next step

Week 4: put this into a Streamlit chat app with chat history and clickable sources.