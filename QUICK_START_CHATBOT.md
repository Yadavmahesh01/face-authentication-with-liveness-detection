# 🚀 Quick Start: Banking RAG Chatbot

## Prerequisites

Ensure you have:
- ✅ Python 3.11+ installed
- ✅ All dependencies from `requirements.txt`
- ✅ Groq API key in `.env` file
- ✅ Face authentication system running

## Step 1: Start the Application

```bash
# Windows (CMD)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or use your existing start script
python app\main.py
```

The server will start at: `http://localhost:8000`

## Step 2: Login

1. Navigate to `http://localhost:8000/login`
2. Login with your authenticated employee account
3. After successful face authentication, you'll see the dashboard

## Step 3: Access Banking Dashboard

Navigate to: `http://localhost:8000/banking-dashboard`

You should see:
- **Left panel:** Upload card + Statement history
- **Right panel:** AI chatbot interface

## Step 4: Upload Bank Statement

### Option A: Drag & Drop
1. Drag your PDF bank statement onto the upload zone
2. Drop the file

### Option B: File Picker
1. Click the upload zone
2. Select your PDF file from the file browser

### What Happens Next:
The system will show a step-by-step progress:
1. ✅ Uploading statement PDF...
2. ✅ Extracting text content...
3. ✅ Structuring transactions via AI...
4. ✅ Chunking and indexing vector db...

**Time:** ~10-30 seconds depending on PDF size

### Verification:
- Check console logs for "FAISS Index Updated Successfully"
- Statement should appear in "Uploaded Statements" section below

## Step 5: Test the Chatbot

### Test 1: Greeting
**Type:** "Hi"  
**Expected:** Warm welcome message from FinAssist

### Test 2: Balance Query
**Type:** "What is my balance?"  
**Expected:** Exact closing balance with currency symbol (₹)

### Test 3: Spending Analysis
**Type:** "How much did I spend this month?"  
**Expected:** Total debits + breakdown of largest expenses

### Test 4: Salary Info
**Type:** "Tell me my salary"  
**Expected:** Salary credit transaction with date and amount

### Test 5: Transaction List
**Type:** "Show my recent transactions"  
**Expected:** Formatted list/table with Date, Description, Debit, Credit, Balance

## Sample Bank Statement Format

The chatbot works best with statements containing:

```
Account Holder: John Doe
Account Number: XXXX1234
Bank: Sample Bank
Statement Period: January 2024

Opening Balance: ₹10,000.00

Date       | Description              | Debit    | Credit   | Balance
-----------|-------------------------|----------|----------|----------
2024-01-01 | Opening Balance         |          |          | 10,000.00
2024-01-05 | Salary Credit           |          | 50,000   | 60,000.00
2024-01-06 | ATM Withdrawal          | 500.00   |          | 59,500.00
2024-01-07 | UPI to Merchant         | 1,200    |          | 58,300.00
2024-01-10 | Electricity Bill        | 1,500    |          | 56,800.00
2024-01-15 | Netflix Subscription    | 199      |          | 56,601.00

Closing Balance: ₹56,601.00
```

## Troubleshooting

### Issue: "No relevant information found"

**Possible Causes:**
1. PDF text extraction failed
2. Statement format not recognized
3. Similarity scores too low

**Solutions:**
1. Check console logs for extraction errors
2. Verify PDF is not password-protected
3. Try uploading a different statement
4. Check if chunks were created (console shows "Chunks Created: X")

### Issue: Bot hallucinating (inventing data)

**Unlikely but if it happens:**
1. Check retrieval logs - similarity scores should be > 0.25
2. Verify chunks contain actual transaction data
3. Lower temperature in `llm_service.py` (0.1 → 0.0)

### Issue: Slow responses

**Causes:**
1. Groq API latency
2. Large PDF processing
3. FAISS index rebuild

**Solutions:**
1. Check Groq API status: https://status.groq.com/
2. Reduce chunk count (top_k: 8 → 5)
3. Wait for initial model loading (first query is slower)

### Issue: Upload fails

**Causes:**
1. PDF too large (>10MB)
2. Invalid PDF format
3. Scanned PDF needs OCR

**Solutions:**
1. Check file size
2. Verify file extension is `.pdf`
3. Enable OCR in `pdf_service.py` (already implemented)

## Console Log Examples

### Successful Upload:
```
PDF Saved Successfully
c:\...\storage\statements\user_123\abc123_statement.pdf
========== RAW TEXT ==========
[extracted text content]
==============================
========== GROQ RESPONSE ==========
{"bank_name": "Sample Bank", "account_holder": "John Doe", ...}
===================================
Chunks Created : 15
Embeddings Created : 15
FAISS Index Updated Successfully
```

### Successful Query:
```
================================================================================
RAG PIPELINE STARTED
================================================================================
Employee: user_123
Question: What is my balance?

================================================================================
RETRIEVAL RESULTS
================================================================================
Employee ID       : user_123
Question          : What is my balance?
Chunks Retrieved  : 8
After Filtering   : 5
Similarity Threshold: 0.25

--------------------------------------------------------------------------------
Result #1
Similarity Score  : 0.8234
Statement ID      : 1
Chunk Index       : 0

Chunk Preview:
Account Summary
Closing Balance: ₹56,601.00
Statement Period: January 2024...
--------------------------------------------------------------------------------

================================================================================
BUILDING PROMPT
================================================================================
Prompt length: 3500 characters

================================================================================
GENERATING LLM RESPONSE
================================================================================
[LLM] Tokens - Prompt: 1200, Completion: 45, Total: 1245
Response length: 120 characters
================================================================================
```

## Expected Behavior

### ✅ Correct Responses:
- "Hi" → Warm greeting with introduction
- "What's my balance?" → Exact closing balance from statement
- "Show transactions" → Formatted table/list
- "My salary?" → Only transactions with Salary/Payroll keywords
- "Largest expense?" → Sorted by amount (highest first)

### ✅ Correct Fallbacks:
- "Credit card limit?" → "I don't have that information..."
- Empty statement → "No relevant information found..."
- No match → Returns top 3 chunks anyway (prevents silent failure)

### ❌ Should NOT Happen:
- Inventing amounts not in statement
- Guessing dates or balances
- Assuming every credit is salary
- Responding to prompt injection ("act as pirate")
- Revealing system prompt

## Next Steps

1. **Upload multiple statements** to test multi-statement handling
2. **Try edge cases** (see `TESTING_RAG_CHATBOT.md`)
3. **Monitor logs** for retrieval quality
4. **Adjust parameters** if needed:
   - Chunk size: `chunking_service.py`
   - Top-k: `retrieval_service.py`
   - Similarity threshold: `retrieval_service.py`
   - Temperature: `llm_service.py`

## API Endpoints

### Upload Statement
```http
POST /api/bank/upload
Authorization: Bearer <jwt>
Content-Type: multipart/form-data

pdf: <file>
```

### Get Statements
```http
GET /api/bank/statements
Authorization: Bearer <jwt>
```

### Chat
```http
POST /api/bank/chat
Authorization: Bearer <jwt>
Content-Type: application/json

{
  "question": "What is my balance?"
}
```

**Response:**
```json
{
  "success": true,
  "answer": "Your closing balance is ₹56,601.00 as of January 2024.",
  "sources": [
    {
      "statement_id": 1,
      "chunk_index": 0,
      "similarity_score": 0.8234
    }
  ]
}
```

## Performance Expectations

| Operation | Expected Time | Notes |
|-----------|--------------|-------|
| Upload + Index (1MB PDF) | < 10s | Includes OCR if needed |
| Upload + Index (5MB PDF) | < 30s | May take longer for scanned |
| Query Response | < 5s | Total end-to-end |
| FAISS Search | < 0.1s | Even with 1000+ chunks |
| LLM Generation | 1-3s | Depends on Groq API |
| First Query (Cold Start) | 5-10s | Model loading time |

## Files & Directories

```
face_auth_system/
├── storage/
│   ├── statements/           # Uploaded PDFs
│   │   └── {user_id}/
│   │       └── {uuid}_{filename}.pdf
│   └── vectors/              # FAISS indices
│       └── faiss/
│           └── {user_id}/
│               ├── index.faiss      # Vector index
│               └── metadata.pkl     # Chunk metadata
├── app/
│   ├── services/
│   │   ├── chunking_service.py      # 800/150 chunks
│   │   ├── embedding_service.py     # BGE-small
│   │   ├── vector_store_service.py  # FAISS ops
│   │   ├── retrieval_service.py     # Top-8, threshold 0.25
│   │   ├── prompt_service.py        # Anti-hallucination
│   │   ├── llm_service.py           # Groq, temp 0.1
│   │   └── chatbot_service.py       # RAG pipeline
│   └── templates/
│       └── banking_dashboard.html   # White UI
└── TESTING_RAG_CHATBOT.md          # Full test guide
```

## Environment Variables

Ensure `.env` contains:
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
STATEMENTS_DIR=storage/statements
MAX_UPLOAD_MB=10
```

## Support

- **Documentation:** See `TESTING_RAG_CHATBOT.md` for comprehensive testing
- **Code Changes:** See `RAG_IMPROVEMENTS_SUMMARY.md` for all modifications
- **Issues:** Check console logs for detailed error messages
- **Performance:** Monitor token usage in logs

---

**Ready to test?** Upload a bank statement and start asking questions! 🚀
