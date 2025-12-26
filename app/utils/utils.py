import os
import tempfile
from io import BytesIO

import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from PIL import Image

# ================= CONFIG =================
MIN_TEXT_LENGTH = 20
POPPLER_PATH = r"C:\poppler\Library\bin"  # change if needed
# =========================================

def get_clean_collection_name(filename):
    """
    Generates a valid ChromaDB collection name from a filename.
    Rules: Alphanumeric, underscores, hyphens. No spaces or dots.
    Example: "My File.pdf" -> "doc_My_File_pdf"
    """
    # Replace common separators with underscore
    clean_name = filename.replace(".", "_").replace(" ", "_").replace("-", "_")
    clean_name = clean_name.replace("/", "_").replace("\\", "_")
    
    # Ensure it starts with a letter and is alphanumeric
    clean_name = "".join(c if c.isalnum() or c == '_' else "" for c in clean_name)
    return f"doc_{clean_name}"
    

# COLLECTION_NAME = get_clean_collection_name(PDF_FILENAME)

class DocumentTextExtractor:
    """
    Reads text from:
    - Text files
    - PDFs (normal + scanned)
    - Images
    Accepts Django UploadedFile object
    """

    def __init__(self, uploaded_file):
        self.uploaded_file = uploaded_file
        self.filename = uploaded_file.name.lower()
        self.extension = os.path.splitext(self.filename)[1]

    # ---------- PUBLIC METHOD ----------
    def extract_text(self) -> str:
        if self.extension in [".txt"]:
            return self._read_text_file()

        elif self.extension in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
            return self._read_image()

        elif self.extension == ".pdf":
            return self._read_pdf()

        else:
            raise ValueError("Unsupported file type")

    # ---------- INTERNAL HELPERS ----------
    def _read_text_file(self) -> str:
        return self.uploaded_file.read().decode("utf-8", errors="ignore")

    def _read_image(self) -> str:
        image = Image.open(self.uploaded_file)
        return pytesseract.image_to_string(image)

    def _read_pdf(self) -> str:
        """
        1. Save PDF temporarily (pdfplumber & pdf2image need path)
        2. Try text extraction
        3. Fallback to OCR per page if needed
        """
        final_text = []

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(self.uploaded_file.read())
            tmp_path = tmp.name

        try:
            images = convert_from_path(
                tmp_path,
                poppler_path=POPPLER_PATH
            )

            with pdfplumber.open(tmp_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text()

                    if page_text and len(page_text.strip()) > MIN_TEXT_LENGTH:
                        final_text.append(page_text)
                    else:
                        ocr_text = pytesseract.image_to_string(images[i])
                        final_text.append(ocr_text)

        finally:
            os.remove(tmp_path)

        return "\n".join(final_text).strip()



