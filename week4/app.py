import json
import os
import sys
from pathlib import Path

import faiss
import numpy as np
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# BASE = the main project folder (study-notes-chatbot), found from this file's
# location, so the app works no matter which folder I start it from.
BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

# Reuse my Week 1 cleaning and chunking code, so an uploaded file is processed
# in exactly the same way as my own notes.
sys.path.append(str(BASE / "week1"))
from build_chunks import chunk_text, clean_page, find_repeated_lines  # type: ignore

MODEL = "gemini-3.5-flash-lite"   # model names change; check AI Studio if a 404 appears
NOT_FOUND = "I could not find this in the notes."

st.set_page_config(page_title="Study-Notes Chatbot", page_icon="📚")


def get_api_key():
    """Local run: key comes from .env. Streamlit Cloud: key comes from Secrets."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return None


@st.cache_resource
def load_everything():
    """Load chunks, FAISS index, embedding model and Gemini client once.
    Streamlit re-runs this whole file on every click, so caching avoids
    reloading the heavy model each time."""
    chunks = json.load(open(BASE / "week1" / "chunks.json", encoding="utf-8"))
    index = faiss.read_index(str(BASE / "week2" / "notes.index"))
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    client = genai.Client(api_key=get_api_key())
    return chunks, index, embedder, client


def embed(texts):
    """Turn a list of texts into normalised vectors (cosine similarity = inner product)."""
    vectors = embedder.encode(texts, normalize_embeddings=True)
    return np.array(vectors, dtype="float32")


def read_upload(uploaded_file):
    """Return the text of each page of an uploaded PDF (a TXT file counts as one page)."""
    if uploaded_file.name.lower().endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return [(page.extract_text() or "") for page in reader.pages]
    return [uploaded_file.getvalue().decode("utf-8", errors="ignore")]


def make_chunks(file_name, pages):
    """Clean the pages and cut them into overlapping chunks with source metadata."""
    repeated = find_repeated_lines(pages)
    result = []
    for page_number, raw_text in enumerate(pages, start=1):
        cleaned = clean_page(raw_text, repeated)
        if len(cleaned.split()) < 20:      # skip nearly empty pages
            continue
        for piece in chunk_text(cleaned):
            result.append({"text": piece,
                           "metadata": {"source": file_name, "page": page_number}})
    return result


def search(question, k, extra_chunks, extra_index, only_uploaded):
    """Find the k closest chunks, from my notes and from any uploaded files."""
    q = embed([question])
    hits = []
    if not (only_uploaded and extra_index is not None):
        scores, ids = index.search(q, k)
        hits += [{"score": float(s), **chunks[i]} for s, i in zip(scores[0], ids[0])]
    if extra_index is not None:
        scores, ids = extra_index.search(q, min(k, extra_index.ntotal))
        hits += [{"score": float(s), **extra_chunks[i]} for s, i in zip(scores[0], ids[0])]
    hits.sort(key=lambda h: h["score"], reverse=True)   # best matches first
    return hits[:k]


def build_prompt(question, results):
    """Paste the retrieved chunks into a strict prompt, each with its source tag."""
    context = ""
    for r in results:
        tag = f"[{r['metadata']['source']} p.{r['metadata']['page']}]"
        context += f"{tag}\n{r['text']}\n\n"
    return (
        "You are a study assistant. Answer the question using ONLY the notes below.\n"
        "After each fact, cite the source tag like [file.pdf p.3].\n"
        f"If the answer is not in the notes, reply exactly: {NOT_FOUND}\n\n"
        f"NOTES:\n{context}\n"
        f"QUESTION: {question}\nANSWER:"
    )


def ask_gemini(question, results):
    """Call Gemini. Return a friendly message instead of crashing on API errors."""
    try:
        response = client.models.generate_content(
            model=MODEL, contents=build_prompt(question, results)
        )
        return response.text
    except Exception as error:
        return f"Sorry, the Gemini API gave an error. Please try again in a minute.\n\n`{error}`"


def show_sources(sources):
    """Show each retrieved chunk in a collapsible box with its file, page and score."""
    for s in sources:
        label = (f"Source: {s['metadata']['source']} p.{s['metadata']['page']} "
                 f"(match {s['score']:.2f})")
        with st.expander(label):
            st.write(s["text"])


# ---------- Page ----------
st.title("📚 Study-Notes Chatbot")
st.caption("Ask questions about my Operating Systems notes, or upload your own. "
           "Answers cite their sources.")

if not get_api_key():
    st.error("GEMINI_API_KEY not found. Add it to the .env file (local) or to Secrets (Streamlit Cloud).")
    st.stop()

chunks, index, embedder, client = load_everything()

if index.ntotal != len(chunks):
    st.error(f"week2/notes.index has {index.ntotal} vectors but week1/chunks.json has "
             f"{len(chunks)} chunks. Re-run build_chunks.py and build_index.py.")
    st.stop()

# Session state = the app's memory between re-runs.
if "messages" not in st.session_state:
    st.session_state.messages = []
if "upload_cache" not in st.session_state:
    st.session_state.upload_cache = {}   # file id -> (chunks, vectors)

with st.sidebar:
    st.header("Settings")
    k = st.slider("Chunks to retrieve (k)", min_value=2, max_value=8, value=5)

    st.header("Upload your notes")
    uploads = st.file_uploader("PDF or TXT files", type=["pdf", "txt"],
                               accept_multiple_files=True)

    # Process each new upload once; forget files the user removed.
    current = {}
    for f in uploads or []:
        file_id = f"{f.name}-{f.size}"
        if file_id not in st.session_state.upload_cache:
            with st.spinner(f"Reading {f.name}..."):
                try:
                    new_chunks = make_chunks(f.name, read_upload(f))
                except Exception:
                    new_chunks = []
                if new_chunks:
                    vectors = embed([c["text"] for c in new_chunks])
                else:
                    vectors = np.zeros((0, index.d), dtype="float32")
            st.session_state.upload_cache[file_id] = (new_chunks, vectors)
        current[file_id] = st.session_state.upload_cache[file_id]
        if not current[file_id][0]:
            st.warning(f"No readable text in {f.name} (a scanned PDF?).")
    st.session_state.upload_cache = current

    extra_chunks = [c for file_chunks, _ in current.values() for c in file_chunks]
    extra_index = None
    if extra_chunks:
        extra_vectors = np.vstack([v for _, v in current.values()])
        extra_index = faiss.IndexFlatIP(extra_vectors.shape[1])
        extra_index.add(extra_vectors)
        st.success(f"{len(extra_chunks)} chunks added from your upload")
    only_uploaded = st.checkbox("Search only my uploaded files", disabled=extra_index is None)

    st.divider()
    st.caption(f"Model: {MODEL}")
    st.caption(f"Course notes loaded: {len(chunks)} chunks")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# Redraw the whole conversation so far.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            show_sources(msg["sources"])

# New question
question = st.chat_input("Ask about your notes...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the notes..."):
            results = search(question, k, extra_chunks, extra_index, only_uploaded)
            reply = ask_gemini(question, results)
        st.markdown(reply)
        if NOT_FOUND.rstrip(".") in reply:
            st.caption("No answer was found in the retrieved chunks.")
        show_sources(results)

    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "sources": results}
    )
