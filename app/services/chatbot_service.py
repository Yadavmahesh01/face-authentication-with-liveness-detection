from app.services.retrieval_service import RetrievalService
from app.services.prompt_service import PromptService
from app.services.llm_service import LLMService


class ChatbotService:
    """
    Production-grade RAG chatbot service for banking statements.
    
    Pipeline:
    1. Retrieve relevant chunks via semantic search (top_k=8)
    2. Build grounded prompt with retrieved context
    3. Generate response via LLM with anti-hallucination settings
    4. Return structured response with sources
    """

    def __init__(self):
        self.retrieval_service = RetrievalService()
        self.prompt_service = PromptService()
        self.llm_service = LLMService()

    def ask(
        self,
        db,
        employee_id: str,
        question: str
    ) -> dict:
        """
        Process user question through RAG pipeline.
        
        Args:
            db: Database session
            employee_id: Authenticated user identifier
            question: User's natural language query
            
        Returns:
            Dict with:
                - success: bool
                - answer: str (LLM-generated response)
                - sources: list (metadata of retrieved chunks)
        """
        print("=" * 80)
        print("RAG PIPELINE STARTED")
        print("=" * 80)
        print(f"Employee: {employee_id}")
        print(f"Question: {question}")
        print()

        # ----------------------------------
        # Step 1: Retrieve context from DB if <= 150 txs (for absolute accuracy)
        # ----------------------------------
        from app.models.bank_statement import BankStatement
        statements = db.query(BankStatement).filter(BankStatement.user_id == employee_id).all()
        total_txs = sum(len(s.transactions) for s in statements)
        
        retrieved_chunks = []
        is_db_sourced = False
        
        if statements and total_txs <= 150:
            print(f"Using DB-driven structured context ({total_txs} transactions)")
            is_db_sourced = True
            context_lines = []
            for s in statements:
                context_lines.append(f"### Bank Statement Summary")
                context_lines.append(f"- Bank Name: {s.bank_name}")
                context_lines.append(f"- Account Holder: {s.account_holder}")
                context_lines.append(f"- Account Number: {s.account_number}")
                context_lines.append(f"- Statement Period: {s.statement_period}")
                context_lines.append(f"- Opening Balance: ₹{s.opening_balance:.2f}")
                context_lines.append(f"- Closing Balance: ₹{s.closing_balance:.2f}")
                context_lines.append("")
                context_lines.append(f"#### Transactions List for {s.bank_name} during period {s.statement_period}:")
                context_lines.append("Date | Description | Debit (Withdrawal/Charge) | Credit (Deposit/Payroll/Refund) | Running Balance | Category")
                context_lines.append("---|---|---|---|---|---")
                
                # Sort transactions chronologically
                sorted_txs = sorted(s.transactions, key=lambda tx: tx.transaction_date or "")
                for tx in sorted_txs:
                    debit_val = f"₹{tx.debit:.2f}" if tx.debit else "—"
                    credit_val = f"₹{tx.credit:.2f}" if tx.credit else "—"
                    balance_val = f"₹{tx.balance:.2f}" if tx.balance else "—"
                    context_lines.append(f"{tx.transaction_date} | {tx.description} | {debit_val} | {credit_val} | {balance_val} | {tx.category}")
                context_lines.append("\n")
                
            full_context = "\n".join(context_lines)
            retrieved_chunks = [{
                "score": 1.0,
                "metadata": {
                    "chunk": full_context,
                    "statement_id": statements[0].id if statements else None,
                    "chunk_index": 0
                }
            }]
        else:
            # Fallback to FAISS semantic search
            print(f"Using FAISS semantic search fallback (Total TXs: {total_txs})")
            retrieved_chunks = self.retrieval_service.retrieve(
                employee_id=employee_id,
                question=question,
                top_k=8
            )

        # Handle case: No relevant information found
        if not retrieved_chunks:
            print("⚠️  No relevant chunks retrieved. Returning fallback response.")
            return {
                "success": False,
                "answer": (
                    "I don't have any relevant information in your uploaded bank statements to answer this question. "
                    "Please make sure you've uploaded your statements, or try rephrasing your question."
                ),
                "sources": []
            }

        # ----------------------------------
        # Step 2: Build Grounded Prompt
        # ----------------------------------
        print("=" * 80)
        print("BUILDING PROMPT")
        print("=" * 80)
        
        prompt = self.prompt_service.build_prompt(
            employee_id=employee_id,
            question=question,
            retrieved_chunks=retrieved_chunks
        )
        
        print(f"Prompt length: {len(prompt)} characters")
        print()

        # ----------------------------------
        # Step 3: Generate LLM Response
        # ----------------------------------
        print("=" * 80)
        print("GENERATING LLM RESPONSE")
        print("=" * 80)
        
        answer = self.llm_service.generate(prompt)
        
        print(f"Response length: {len(answer)} characters")
        print("=" * 80)
        print()

        # ----------------------------------
        # Step 4: Return Structured Response
        # ----------------------------------
        return {
            "success": True,
            "answer": answer,
            "sources": [
                {
                    "statement_id": s.id,
                    "chunk_index": 0,
                    "chunk": f"Verified structured transaction ledger for {s.bank_name} ({s.statement_period}) loaded from database.",
                    "similarity_score": 1.0
                }
                for s in statements
            ] if is_db_sourced else [
                {
                    "statement_id": item["metadata"].get("statement_id"),
                    "chunk_index": item["metadata"].get("chunk_index"),
                    "chunk": item["metadata"].get("chunk", ""),
                    "similarity_score": round(item["score"], 4)
                }
                for item in retrieved_chunks
            ]
        }