from PyPDF2 import PdfReader
import os

def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()

def extract_texts_from_folder(folder: str) -> dict:
    results = {}
    for filename in os.listdir(folder):
        if filename.endswith(".pdf"):
            path = os.path.join(folder, filename)
            results[filename] = extract_text_from_pdf(path)
    return results