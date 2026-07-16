from pathlib import Path
import uuid

import easyocr
from pdf2image import convert_from_path

from app.core.config import settings


class OCRService:

    def __init__(self):

        self.reader = easyocr.Reader(
            ["en"],
            gpu=False
        )

        self.temp_dir = Path(
            settings.TEMP_DIR
        )

        self.temp_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def extract_text(
        self,
        pdf_path
    ):

        images = convert_from_path(
            pdf_path
        )

        text = ""

        for image in images:

            # ---------------------------------------
            # Create temporary image filename
            # ---------------------------------------

            temp_file = (
                self.temp_dir /
                f"{uuid.uuid4()}.jpg"
            )

            # ---------------------------------------
            # Save page as image
            # ---------------------------------------

            image.save(
                temp_file,
                "JPEG"
            )

            # ---------------------------------------
            # OCR
            # ---------------------------------------

            result = self.reader.readtext(
                str(temp_file),
                detail=0
            )

            text += "\n".join(result)
            text += "\n"

            # ---------------------------------------
            # Delete temporary image
            # ---------------------------------------

            if temp_file.exists():

                temp_file.unlink()

        return text