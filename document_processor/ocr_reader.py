# create a class that uses pytesseract to read text from images,text files and pdfs
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
# pdf2image does NOT read PDFs by itself
# It depends on an external system tool called Poppler
# On Windows, Poppler is NOT installed by default
from PIL import Image
import os
MIN_TEXT_LENGTH = 20

# ocr reader
import pytesseract
from PIL import Image

def ocr_reader(file_path):

    # Open the image file
    img = Image.open(file_path)

    # Use pytesseract to do OCR on the image
    text = pytesseract.image_to_string(img)
    return text
 
 # # PDF Reader Implementation

from pdf2image import convert_from_path
import pdfplumber
import pytesseract

POPPLER_PATH = r"C:\poppler\Library\bin"  # 👈 adjust if different

MIN_TEXT_LENGTH = 20


def extract_text_from_pdf(pdf_path):
    final_text = []

    # ✅ Explicit poppler path
    images = convert_from_path(
        pdf_path,
        poppler_path=POPPLER_PATH
    )

    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()

            if page_text and len(page_text.strip()) > MIN_TEXT_LENGTH:
                final_text.append(page_text)
            else:
                ocr_text = pytesseract.image_to_string(images[i])
                final_text.append(ocr_text)

    return "\n".join(final_text)

# text file reader

def text_file_reader(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    return content
