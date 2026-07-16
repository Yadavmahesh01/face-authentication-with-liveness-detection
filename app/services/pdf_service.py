from pathlib import Path

from pypdf import PdfReader

from app.services.ocr_service import OCRService


class PdfService:

    def __init__(self):

        self.ocr = None
    def get_ocr(self):

     if self.ocr is None:

        print("Loading OCRService...")

        self.ocr = OCRService()

     return self.ocr    

    def extract_text(
        self,
        pdf_path: Path
    ):

        reader = PdfReader(str(pdf_path))

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:

                text += page_text + "\n"

        # -----------------------------
        # Check if PyPDF extracted enough text
        # -----------------------------

        if len(text.strip()) > 300:

            print("Digital PDF detected")

            return text

        print("Scanned PDF detected")

        return self.get_ocr().extract_text(pdf_path)