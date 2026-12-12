import json
import re
from collections import Counter
from pathlib import Path
from pypdf import PdfReader

PDF_FOLDER = Path("pdfs")
OUTPUT_FILE = Path("week1/chunks.json")
#CHUNK_SIZE = 400   # words per chunk
#OVERLAP = 50       # shared words
CHUNK_SIZE = 150   # was 400
OVERLAP = 30       # was 50

def read_pages(pdf_path):
    """Return a list of page texts for one PDF."""
    reader = PdfReader(str(pdf_path))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return pages


def find_repeated_lines(pages):
    """Lines that appear on more than half of the pages are headers/footers."""
    counter = Counter()
    for text in pages:
        unique_lines = set(line.strip() for line in text.split("\n") if line.strip())
        counter.update(unique_lines)
    limit = max(2, len(pages) // 2)
    return {line for line, count in counter.items() if count > limit}


def clean_page(text, repeated_lines):
    """Remove page numbers, headers and footers, and extra spaces."""
    good_lines = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if re.fullmatch(r"\d+", line):          # only a number
            continue
        if line in repeated_lines:              # header or footer
            continue
        good_lines.append(line)
    cleaned = " ".join(good_lines)
    return re.sub(r"\s+", " ", cleaned)


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    """Split text into overlapping chunks of words."""
    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        piece = words[start:start + chunk_size]
        chunks.append(" ".join(piece))
        if start + chunk_size >= len(words):   # reached the end
            break
    return chunks


def main():
    all_chunks = []
    for pdf_path in sorted(PDF_FOLDER.glob("*.pdf")):
        pages = read_pages(pdf_path)
        repeated = find_repeated_lines(pages)
        count_for_this_pdf = 0
        for page_number, raw_text in enumerate(pages, start=1):
            cleaned = clean_page(raw_text, repeated)
            if len(cleaned.split()) < 20:      # skip nearly empty pages
                continue
            for piece in chunk_text(cleaned):
                all_chunks.append({
                    "text": piece,
                    "metadata": {"source": pdf_path.name, "page": page_number},
                })
                count_for_this_pdf += 1
        print(f"{pdf_path.name}: {len(pages)} pages -> {count_for_this_pdf} chunks")

    OUTPUT_FILE.write_text(json.dumps(all_chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(all_chunks)} chunks to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
