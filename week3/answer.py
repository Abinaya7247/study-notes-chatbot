import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# BASE = the main project folder (notes-chatbot), found from this file's location,
# so the script works no matter which folder I run it from.
BASE = Path(__file__).resolve().parent.parent

# Add week2 to Python's search path so I can reuse my Week 2 search function.
sys.path.append(str(BASE / "week2"))
from search import search  # type: ignore  (VS Code can't see week2, but this runs fine)

# Read the Gemini key from the .env file, so it is never written in the code.
load_dotenv(BASE / ".env")
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"  # model names change; check AI Studio if a 404 appears


def build_prompt(question, results):
    """Put the retrieved chunks into a prompt, each labelled with its source tag."""
    context = ""
    for r in results:
        tag = f"[{r['metadata']['source']} p.{r['metadata']['page']}]"
        context += f"{tag}\n{r['text']}\n\n"
    # "ONLY the notes" stops outside knowledge; the exact refusal sentence
    # makes a missing answer easy to detect.
    return (
        "You are a study assistant. Answer the question using ONLY the notes below.\n"
        "After each fact, cite the source tag like [file.pdf p.3].\n"
        "If the answer is not in the notes, reply exactly: I could not find this in the notes.\n\n"
        f"NOTES:\n{context}\n"
        f"QUESTION: {question}\nANSWER:"
    )


def answer(question, k=3):
    """Retrieve the top k chunks, ask Gemini, and return the answer plus the chunks used."""
    results = search(question, k)
    prompt = build_prompt(question, results)
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text, results


if __name__ == "__main__":
    q = input("Ask a question: ")
    text, sources = answer(q)
    print("\n" + text)
    print("\nSources used:")
    for s in sources:
        print("-", s["metadata"]["source"], "page", s["metadata"]["page"])