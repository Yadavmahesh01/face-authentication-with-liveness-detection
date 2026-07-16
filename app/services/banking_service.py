from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException

from app.core.config import settings
from app.services.bank_storage_service import BankStorageService

from app.services.pdf_service import PdfService
from app.services.parser_service import ParserService
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class BankingService:

    def __init__(self):

        self.storage = Path(settings.STATEMENTS_DIR)

        self.storage.mkdir(
            parents=True,
            exist_ok=True
        )

        # PDF extraction service
        self.pdf_service = PdfService()
        self.parser_service = ParserService()
        self.storage_service = BankStorageService()
        self.chunking_service = ChunkingService()

        self.embedding_service = EmbeddingService()

        self.vector_store_service = VectorStoreService()

    def save_pdf(

    self,

    db,

    user_id,

    pdf_file

):

        original_name = Path(pdf_file.filename or "").name

        if not original_name.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF uploads are supported")

        if pdf_file.content_type not in (None, "", "application/pdf"):
            raise HTTPException(status_code=400, detail="Invalid PDF content type")

        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024

        # Create user folder
        user_folder = (
            self.storage / user_id
        )

        user_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        # Path of uploaded PDF
        save_path = (
            user_folder /
            f"{uuid4().hex}_{original_name}"
        )

        # Save PDF
        total = 0
        with open(
            save_path,
            "wb"
        ) as buffer:

            while True:
                chunk = pdf_file.file.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    save_path.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=413,
                        detail=f"PDF is larger than {settings.MAX_UPLOAD_MB} MB"
                    )
                buffer.write(chunk)

        print("PDF Saved Successfully")
        print(save_path)

        # -----------------------------
        # Extract raw text using PyPDF
        # -----------------------------
        raw_text = self.pdf_service.extract_text(
            save_path
        )
        print("========== RAW TEXT ==========")

        print(raw_text)

        print("==============================")
        # ---------------------------------------------------
# Parse Bank Statement
# ---------------------------------------------------

        statement_json = self.parser_service.parse_statement(
    raw_text
)

# ---------------------------------------------------
# Save Statement in Database
# ---------------------------------------------------

        statement = self.storage_service.save_statement(db=db,user_id=user_id,statement_json=statement_json,pdf_path=str(save_path))

# ---------------------------------------------------
# Chunk Document
# ---------------------------------------------------

        chunks = self.chunking_service.create_chunks(raw_text)

        print(f"Chunks Created : {len(chunks)}")

# ---------------------------------------------------
# Generate Embeddings
# ---------------------------------------------------

        embeddings = self.embedding_service.create_embeddings(
    chunks
)

        print(f"Embeddings Created : {len(embeddings)}")

# ---------------------------------------------------
# Save into FAISS
# ---------------------------------------------------

        self.vector_store_service.add_chunks(

    employee_id=user_id,

    embeddings=embeddings,

    chunks=chunks,

    statement_id=statement.id

)

        print("FAISS Index Updated Successfully")

# ---------------------------------------------------
# Return
# ---------------------------------------------------

        return {

    "success": True,

    "pdf_path": str(save_path),

    "statement": statement_json

}