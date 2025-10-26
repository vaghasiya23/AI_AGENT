import fitz  # PyMuPDF for PDF
from pptx import Presentation
import easyocr
import os

# -------- PDF Extraction --------
def extract_text_from_pdf(pdf_path):
    text = ""
    doc = fitz.open(pdf_path)
    for page in doc:
        text += page.get_text()
    return text

# -------- PPTX Extraction --------
def extract_text_from_pptx(pptx_path):
    text = ""
    prs = Presentation(pptx_path)
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text

# -------- Image Extraction --------
def extract_text_from_image(img_path):
    reader = easyocr.Reader(['en'])
    results = reader.readtext(img_path, detail=0)
    return " ".join(results)

# -------- Universal Ingestor --------
def ingest_file(file_path):
    ext = os.path.splitext(file_path)[-1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".pptx":
        return extract_text_from_pptx(file_path)
    elif ext in [".png", ".jpg", ".jpeg"]:
        return extract_text_from_image(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


"""testing"""
extracted_text = ingest_file("data/Lec6.pdf")
# print(extracted_text[:1000])  

# Save extracted text into a file
with open("./backend/ingested_text.txt", "w", encoding="utf-8") as f:
    f.write(extracted_text)

print("✅ Text saved to ./backend/ingested_text.txt")
