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



# import pdfplumber
# import pytesseract
# from pdf2image import convert_from_path
# # pdf2image does NOT read PDFs by itself
# # It depends on an external system tool called Poppler
# # On Windows, Poppler is NOT installed by default


# from PIL import Image
# import os

# MIN_TEXT_LENGTH = 20


# def extract_text_from_pdf(pdf_path):
#     """
#     Handles:
#     - Text-based PDFs
#     - Scanned PDFs
#     - Mixed PDFs (text + scanned pages)
#     """
#     final_text = []

#     # Convert all pages to images (needed for OCR pages)
#     images = convert_from_path(pdf_path)

#     with pdfplumber.open(pdf_path) as pdf:
#         for i, page in enumerate(pdf.pages):
#             page_text = page.extract_text()

#             if page_text and len(page_text.strip()) > MIN_TEXT_LENGTH:
#                 # ✅ Text-based page
#                 final_text.append(page_text)
#             else:
#                 # ✅ Scanned page → OCR
#                 ocr_text = pytesseract.image_to_string(images[i])
#                 final_text.append(ocr_text)

#     return "\n".join(final_text)


# import pdfplumber

# def extract_text_from_pdf(pdf_path):
#     text = ""
#     with pdfplumber.open(pdf_path) as pdf:
#         for page in pdf.pages:
#             page_text = page.extract_text()
#             if page_text and len(page_text.strip()) > 20:
#                 text += page_text + "\n"
#                 break
#             else:
#                 text += "[SCANNED_PAGE]\n"
#     return text
