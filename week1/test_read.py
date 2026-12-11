from pypdf import PdfReader

reader = PdfReader("pdfs/intro.pdf")   # use your own file name
print("Total pages:", len(reader.pages))
print(reader.pages[0].extract_text()[:300])