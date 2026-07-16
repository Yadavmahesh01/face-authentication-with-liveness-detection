import os
from pathlib import Path
import uuid

IS_VERCEL = "VERCEL" in os.environ

if IS_VERCEL:
    class OCRService:
        """Mock OCR Service for Vercel Serverless environment."""
        def __init__(self):
            print("[OCRService] Running on VERCEL — Mock Mode enabled (no EasyOCR/pdf2image).")
            self.temp_dir = None

        def extract_text(self, pdf_path):
            return "This is a mock statement text. PDF text extraction is bypassed on Vercel."
else:
    import easyocr
    from pdf2image import convert_from_path
    from app.core.config import settings

    class OCRService:
        def __init__(self):
            self.reader = easyocr.Reader(
                ["en"],
                gpu=False
            )
            self.temp_dir = Path(settings.TEMP_DIR)
            self.temp_dir.mkdir(
                parents=True,
                exist_ok=True
            )

        def extract_text(self, pdf_path):
            images = convert_from_path(
                pdf_path
            )
            text = ""
            for image in images:
                temp_file = (
                    self.temp_dir /
                    f"{uuid.uuid4()}.jpg"
                )
                image.save(
                    temp_file,
                    "JPEG"
                )
                result = self.reader.readtext(
                    str(temp_file),
                    detail=0
                )
                text += "\n".join(result)
                text += "\n"
                if temp_file.exists():
                    temp_file.unlink()
            return text