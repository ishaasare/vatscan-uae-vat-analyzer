from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from services.pdf_extractor import extract_text_from_pdf
from services.vat_analyzer import analyze_invoice
from services.excel_exporter import export_to_excel
from typing import List
import os
import shutil

load_dotenv()

app = FastAPI(title="VATScan API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

analyses_store = []

@app.get("/")
def root():
    return {"message": "VATScan API running"}

@app.post("/upload-invoices")
async def upload_invoices(files: List[UploadFile] = File(...)):
    global analyses_store
    analyses_store = []

    for file in files:
        # save file
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # extract text
        text = extract_text_from_pdf(file_path)

        # analyze
        result = analyze_invoice(text)

        analyses_store.append({
            "filename": file.filename,
            "analysis": result
        })

    return {
        "success": True,
        "total": len(analyses_store),
        "analyses": analyses_store
    }

@app.get("/export-excel")
def export_excel():
    if not analyses_store:
        return {"success": False, "error": "No analyses found. Upload invoices first."}

    output_path = "vat_report.xlsx"
    export_to_excel(analyses_store, output_path)

    return FileResponse(
        path=output_path,
        filename="vat_report.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )