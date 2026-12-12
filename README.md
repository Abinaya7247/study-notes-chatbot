# 📚 Study-Notes Chatbot
 
A chatbot that answers questions from my own course notes and **shows exactly where each answer came from** (file name and page). It uses retrieval-augmented generation (RAG): it finds the most relevant pieces of my notes first, then asks Gemini to answer using only those pieces.
 
**🔴 Live app:** [TODO_LIVE_APP]https://study-notes-chatbot.streamlit.app)
**🎬 Demo video:** [TODO_VIDEO_URL](https://drive.google.com/file/d/11OPM_ju3yUrX_qXjDHZ7sJ10z3OitF2Q/view?usp=drivesdk)
 
> If the live app shows a "sleeping" page, click the button to wake it up. Free apps go to sleep after about 12 hours without visitors, and it takes a minute to start.
 
![Chat app screenshot](week4/screenshots/chat_answer.png)
 
## What it can do
 
- Answer questions from my Operating Systems notes, with a citation like `[cpu-sched.pdf p.3]`
- Show the exact chunks used in an expandable box under every answer
- Say **"I could not find this in the notes."** when the notes do not contain the answer, instead of making something up
- Keep the chat history on screen
- Let a user **upload their own PDF or TXT notes** and ask questions about them
- Let the user change how many chunks are retrieved (k) with a slider
 
## How it works
 
```
PDFs -> clean + cut into chunks (150 words, 30 overlap) -> embeddings (MiniLM) -> FAISS index
Question -> embedding -> top k similar chunks -> strict prompt -> Gemini -> answer + sources
```
 
1. **Week 1: Prepare the notes.** `pypdf` reads the PDFs. Page numbers and repeated headers/footers are removed. Each page is cut into overlapping chunks that keep their source file and page number (`chunks.json`).
2. **Week 2: Search.** Each chunk is turned into a vector with `all-MiniLM-L6-v2` and stored in a FAISS index. A TF-IDF keyword search is the baseline.
3. **Week 3: Answer with sources.** The top chunks go into a prompt that says "use ONLY the notes", and Gemini writes a cited answer.
4. **Week 4: Chat app.** A Streamlit interface with chat history, source boxes and a file upload button.
 
## Results
 
**Week 2: search quality** (40 questions, hit@3 = the correct file and page is in the top 3 results)
 
| Method | Chunk size / overlap | hit@3 |
|---|---|---|
| Embeddings (MiniLM + FAISS) | 400 / 50 words | 0.675 |
| TF-IDF | 400 / 50 words | 0.875 |
| Embeddings (MiniLM + FAISS) | 150 / 30 words | **0.800** |
| TF-IDF | 150 / 30 words | 0.850 |
 
Smaller chunks helped the embedding search, because the model only reads about 256 tokens. I kept 150-word chunks.
 
**Week 3: answer quality** (15 questions scored by hand)
 
| Score | Count |
|---|---|
| correct | 11 |
| partial | 1 |
| wrong | 3 |
 
All 3 wrong answers were safe "I could not find this in the notes" answers, not invented facts. Raising k from 3 to 5 fixed one of them. Details are in [`week3/README.md`](week3/README.md).
 
## Tech stack
 
Python, pypdf, sentence-transformers (`all-MiniLM-L6-v2`), FAISS, scikit-learn (TF-IDF baseline), Google Gemini API (`gemini-3.5-flash-lite`), Streamlit.
 
## Project structure
 
```
study-notes-chatbot/
├── README.md
├── requirements.txt
├── week1/      PDF extraction, cleaning, chunking (build_chunks.py, chunks.json)
├── week2/      embeddings, FAISS index, TF-IDF baseline, evaluation
├── week3/      Gemini answering with citations, 15-question evaluation
└── week4/      Streamlit chat app (app.py), screenshots
```
 
## Run it on your computer
 
You need Python 3.10 or newer and a free Gemini API key from Google AI Studio.
 
```
git clone https://github.com/Abinaya7247/study-notes-chatbot.git
cd study-notes-chatbot
python -m venv venv
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```
 
Create a file named `.env` in the project folder with one line:
 
```
GEMINI_API_KEY=your_key_here
```
 
Start the app from the project folder:
 
```
streamlit run week4/app.py
```
 
It opens at `http://localhost:8501`. The prepared notes (`week1/chunks.json`) and the search index (`week2/notes.index`) are already in the repository. To rebuild them from your own PDFs, put the PDFs in a `pdfs/` folder and run:
 
```
python week1/build_chunks.py
python week2/build_index.py
```
 
## Keeping the API key safe
 
The key is never written in the code or committed to GitHub. Locally it is read from a `.env` file (listed in `.gitignore`). On the deployed app it is stored in Streamlit Community Cloud Secrets.
 
## Known limitations
 
- **Each question is answered on its own.** The chat history is shown on screen, but earlier messages are not sent to Gemini, so follow-up questions like "explain that more simply" do not work.
- **MLFQ questions fail more often.** Two of my three wrong answers came from the MLFQ chapter, where several rules are close together and repeated in a summary. My guess is that the 150-word chunks split these rules, but I did not verify this.
- **Hit@3 is strict.** My evaluation accepts only one correct page per question, although some answers span two pages or appear in summaries too.
- **Small test sets.** With 40 and 15 questions, one question changes the score by several points.
- **Scanned PDFs** (pages that are pictures) give no text and cannot be read.
- Uploaded files are kept only for the current browser session.
 
## What I would improve next
 
- Send recent chat messages to Gemini so follow-up questions work
- Allow several correct pages per evaluation question
- Try chunking by headings or paragraphs instead of fixed word counts
- Combine embedding and keyword search (hybrid search)
- Add OCR for scanned PDFs
 
## Credits
 
The course notes are chapters from *Operating Systems: Three Easy Pieces* by Remzi H. Arpaci-Dusseau and Andrea C. Arpaci-Dusseau, which is freely available at [ostep.org](https://pages.cs.wisc.edu/~remzi/OSTEP/). Built as part of the Altrion Machine Learning track.
 
