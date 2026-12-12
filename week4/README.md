# Week 4: The Chat App
 
A Streamlit chat app on top of my Week 1 to 3 pipeline. It answers questions from my Operating Systems notes, shows the sources under every answer, and lets the user upload their own notes.
 
**🔴 Live app:** https://study-notes-chatbot.streamlit.app

**🎬 Demo video:** https://drive.google.com/file/d/1TP62G9dNOBk9EDTvGYGjhx5GAiZZFfmW/view?usp=sharing

**📁 Full project README:** [../README.md](../README.md)
 
## This week's tasks
 
| Task | Where it is done |
|---|---|
| Streamlit chat app with message history | `app.py`: `st.chat_input`, `st.chat_message` and `st.session_state.messages` keep the conversation on screen |
| Expandable sources under each answer | `show_sources()` in `app.py`: one `st.expander` per chunk with file, page and match score |
| Document upload button | `st.file_uploader` in the sidebar: PDF or TXT files are cleaned, chunked and embedded with my Week 1 code, then searched together with my notes |
| Deploy and record a demo | Live link and video link above |
| Public repo, no keys | The key is in a local `.env` and in Streamlit Cloud Secrets. Neither is in the repository |
 
## Screenshots
 
![Answer with sources](screenshots/chat_answer.png)
![Question that is not in the notes](screenshots/not_in_notes.png)
![Answering from an uploaded file](screenshots/upload_answer.png)
 
## How the upload feature works
 
1. The user uploads a PDF or TXT file in the sidebar.
2. `app.py` reads it with `pypdf` and runs the same `clean_page` and `chunk_text` functions from `week1/build_chunks.py` (150-word chunks, 30-word overlap).
3. The chunks are embedded with the same MiniLM model and stored in a temporary FAISS index for that browser session.
4. For each question, the app searches my notes and the uploaded chunks, sorts all matches by score and sends the best k chunks to Gemini.
5. A checkbox lets the user search only the uploaded files.
 
Try it with `demo_notes_deadlock.txt`: the Banker's algorithm is **not** in my course notes, so the chatbot says it could not find it. After uploading this file, it answers and cites `demo_notes_deadlock.txt p.1`.
 
## Run it locally
 
From the main project folder (not from inside `week4`):
 
```
pip install -r requirements.txt
streamlit run week4/app.py
```
 
A `.env` file with `GEMINI_API_KEY=your_key` must be in the main project folder.
 
## Deploying
 
The app is deployed on Streamlit Community Cloud:
 
- Repository: `Abinaya7247/study-notes-chatbot`, branch `main`, main file path `week4/app.py`
- Python version set to 3.11 in Advanced settings
- `GEMINI_API_KEY` stored in the Secrets box as `GEMINI_API_KEY = "..."`
- `requirements.txt` sits next to `app.py` (and a copy in the project root)
 
## Problems I ran into
 
- **File paths broke when I ran scripts from different folders.** I fixed it by building every path from the script's own location (`Path(__file__).resolve().parent.parent`).
- **404 model error.** The old model name `gemini-2.5-flash` was no longer available, so I switched to `gemini-3.5-flash-lite`.
- **Streamlit re-runs the whole file on every click.** I used `st.cache_resource` to load the embedding model once and `st.session_state` to keep the chat history and the uploaded files.
 
## Files in this folder
 
| File | What it is |
|---|---|
| `app.py` | The Streamlit chat app |
| `requirements.txt` | Python packages needed to run it |
| `demo_notes_deadlock.txt` | Small sample file for testing the upload button |
| `screenshots/` | Screenshots of the app |
 
