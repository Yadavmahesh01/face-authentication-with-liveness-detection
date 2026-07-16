from langchain_text_splitters import RecursiveCharacterTextSplitter


class ChunkingService:
    """
    Production-grade chunking service optimized for bank statements.
    
    Strategy:
    - Larger chunks (800 chars) to preserve full transaction context
    - Moderate overlap (150 chars) to maintain cross-chunk continuity
    - Custom separators prioritize statement structure
    """

    def __init__(
        self,
        chunk_size: int = 800,    # Optimized for bank statement structure
        chunk_overlap: int = 150,  # Sufficient to preserve context boundaries
    ):
        """
        Initialize chunking service with bank statement-optimized parameters.
        
        Args:
            chunk_size: Size of each chunk in characters (800 covers ~5-8 transactions)
            chunk_overlap: Overlap between chunks (150 chars ~ 2-3 transaction rows)
        """
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                "\n\n\n",      # Multiple newlines (section breaks)
                "\n\n",        # Double newlines (paragraph breaks)
                "\n",          # Single newline (transaction rows)
                ". ",          # Sentence end
                ", ",          # Comma separator
                " ",           # Word boundary
                ""             # Character-level fallback
            ],
            length_function=len,
            is_separator_regex=False,
        )

    def create_chunks(
        self,
        text: str,
    ) -> list[str]:
        """
        Create semantic chunks from bank statement text.
        
        Args:
            text: Raw extracted text from bank statement
            
        Returns:
            List of cleaned, non-empty text chunks
        """
        if not text or not text.strip():
            return []

        # Split text into chunks
        chunks = self.splitter.split_text(text)

        # Clean and filter chunks
        cleaned_chunks = []
        for chunk in chunks:
            cleaned = chunk.strip()
            # Only keep chunks with substantial content (>20 chars)
            if len(cleaned) > 20:
                cleaned_chunks.append(cleaned)

        return cleaned_chunks