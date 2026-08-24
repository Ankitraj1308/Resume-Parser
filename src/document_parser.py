import pymupdf as fitz
import docx
import io
import os
from typing import Dict, Any
from src.utils import clean_text

def extract_text_from_pdf(file_bytes: bytes) -> Dict[str, Any]:
    """
    Extracts text from PDF bytes using PyMuPDF (fitz).
    Detects scanned or image-only PDFs.
    """
    try:
        pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
        num_pages = pdf_doc.page_count
        full_text = ""
        
        for page_num in range(num_pages):
            page = pdf_doc.load_page(page_num)
            full_text += page.get_text("text") + "\n"
        
        pdf_doc.close()
        cleaned = clean_text(full_text)
        
        # Check if PDF is scanned or image-only (minimal text extracted)
        is_scanned = False
        if len(cleaned) < 30 and num_pages > 0:
            is_scanned = True
        
        return {
            "text": cleaned,
            "num_pages": num_pages,
            "file_type": "PDF",
            "is_scanned": is_scanned,
            "error": None
        }
    except Exception as e:
        return {
            "text": "",
            "num_pages": 0,
            "file_type": "PDF",
            "is_scanned": False,
            "error": f"Failed to parse PDF file: {str(e)}"
        }

def extract_text_from_docx(file_bytes: bytes) -> Dict[str, Any]:
    """
    Extracts text from DOCX bytes using python-docx.
    """
    try:
        docx_file = io.BytesIO(file_bytes)
        doc = docx.Document(docx_file)
        full_text = []
        
        # Extract paragraph text
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                full_text.append(paragraph.text.strip())
        
        # Extract text from tables if present
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    full_text.append(" | ".join(row_text))
                    
        combined_text = "\n".join(full_text)
        cleaned = clean_text(combined_text)
        
        return {
            "text": cleaned,
            "num_pages": 1,  # DOCX page count estimation
            "file_type": "DOCX",
            "is_scanned": False,
            "error": None
        }
    except Exception as e:
        return {
            "text": "",
            "num_pages": 0,
            "file_type": "DOCX",
            "is_scanned": False,
            "error": f"Failed to parse DOCX file: {str(e)}"
        }

def parse_document(file_name: str, file_bytes: bytes) -> Dict[str, Any]:
    """
    Main entry point for document parsing. Accepts filename and bytes,
    routes to PDF or DOCX extractor based on extension.
    """
    ext = os.path.splitext(file_name)[1].lower()
    
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in [".docx", ".doc"]:
        if ext == ".doc":
            return {
                "text": "",
                "num_pages": 0,
                "file_type": "DOC",
                "is_scanned": False,
                "error": "Legacy .doc format is not directly supported. Please convert your file to .docx or .pdf."
            }
        return extract_text_from_docx(file_bytes)
    else:
        return {
            "text": "",
            "num_pages": 0,
            "file_type": ext.upper().replace('.', ''),
            "is_scanned": False,
            "error": f"Unsupported file format '{ext}'. Please upload a PDF (.pdf) or Word document (.docx)."
        }
