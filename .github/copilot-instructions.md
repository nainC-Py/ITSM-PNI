# ITSM CoPilot - AI Agent Instructions

## Architecture Overview

This is a **full-stack ITSM chatbot** with React (TypeScript) frontend + FastAPI (Python) backend. The system uses AI-powered intent classification to route queries to specialized services: similarity search (ChromaDB/FAISS), incident/problem lookups, or RAG-based Q&A.

**Key Components:**
- **Frontend:** React 18 + TypeScript + Material-UI, JWT auth, chat history management
- **Backend:** FastAPI async + PostgreSQL (SQLAlchemy async), Azure OpenAI integration
- **AI Services:** Intent classifier → Orchestrator → Specialized services (SimilaritySearch, RAG, LinkedIncidents)
- **Vector Stores:** ChromaDB for similarity search, FAISS for RAG retrieval

## Critical Paths & Import Resolution

**The backend has complex path resolution.** Every backend module uses this pattern at the top:

```python
import os, sys
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.dirname(current_dir)  # or current_dir if already in backend/
sys.path.insert(0, backend_dir)
```

Always add path setup when creating new backend files. Import from `config.py` for shared Azure clients (`client`, `embeddings`) and CSV paths.

## Development Workflows

**Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
# Create .env with DATABASE_URL, DATABASE_URL_ASYNC, AZURE_* keys
python init_db.py  # Creates tables + sample user (admin@example.com / password123)
python main.py     # Runs on http://localhost:8000
```

**Frontend Setup:**
```bash
npm install
npm start  # Runs on http://localhost:3000, proxies to :8000
```

**Database Ops:** `backend/init_db.py` is **SAFE for shared databases**. It only creates tables if they don't exist and never drops existing data. The database is shared with other applications/versions, so all operations preserve existing data. Run `python init_db.py` to set up tables for this application without affecting other apps.

## Data Flow: User Query → Response

1. **Frontend** (`ChatContext.tsx`) → `POST /chats/{chat_id}/messages` with user text
2. **FastAPI** (`main.py:send_message`) → `itsm_service.generate_response(query)`
3. **ITSMCoPilotService** → `orchestrator.process_query(query)`
4. **Orchestrator** (`orchestrator.py`):
   - Calls `intent(query)` from `utils/intent.py` (LLM-powered classifier)
   - Returns JSON: `{"intent": "find_similarinc"|"incident_details"|"rag_query", "extracted_params": {...}}`
   - Routes to `find_similarinc()`, `incident_details()`, `find_linkedinc()`, etc.
5. **Service Execution:**
   - **SimilaritySearch:** Uses ChromaDB to find similar incidents by vector similarity
   - **RAG:** FAISS retrieval → LangChain chain with chat history (see `services/RAG.py`)
   - **LinkedIncidents:** Joins CSV data by Problem Number
6. **Response Format:** `{"status": "success", "return_type": "text"|"csv", "answer": "...", "csv": "..."}`
7. **itsm_service** converts to JSON string with `{"text": "...", "content_type": "text"}`
8. **Frontend** parses JSON, renders markdown/CSV table (`MessageItem.tsx`, `DataTable.tsx`)

## Project-Specific Conventions

**Message Content Storage:** All messages stored as `content_type='text'` in DB, even CSV responses. CSV data is JSON-encoded in the text field as `{"text": "...", "content_type": "markdown", "csv": "..."}`. The frontend (`MessageItem.tsx`) parses this and conditionally renders DataTable.

**Async Everywhere:** FastAPI uses async/await with `AsyncSession`. Always use `async def` for route handlers and `await db.commit()`, `await db.refresh()`.

**Auth Pattern:** JWT tokens with `OAuth2PasswordRequestForm` (form-data, not JSON). Frontend sends `username` (actually email) + `password`. Token stored in localStorage, auto-injected via axios interceptor (`services/api.ts`).

**CSV Processing:** Use `CsvProcessor` from `utils/csv_processor.py` for incident/problem data. It loads `data/full_data.csv` and `data/Problem_Data.csv` into pandas DataFrames with caching.

**LLM Calls:** Always use `client` from `config.py` (Azure OpenAI). For embeddings, use `embeddings` from same file. Do NOT instantiate new clients—rate limits are managed globally.

## Key Files for Common Tasks

- **Add new intent:** Edit `backend/utils/intent.py` (update LLM prompt) + add handler in `orchestrator.py`
- **Modify API response format:** `backend/itsm_service.py` controls JSON wrapping
- **Change message rendering:** `src/components/MessageItem.tsx` (markdown vs CSV table logic)
- **Add API endpoint:** `backend/main.py` + update `src/services/api.ts` + TypeScript types in `src/types/index.ts`
- **Database schema change:** Edit `backend/models.py` → run `python init_db.py` (destructive!)
- **Frontend state management:** `src/contexts/ChatContext.tsx` and `AuthContext.tsx` (no Redux despite package.json)

## Testing & Debugging

**Backend logs:** All services use Python `logging`. Check console output for `🔧`, `✅`, `❌` emoji-prefixed messages (orchestrator, RAG, search).

**Frontend debugging:** React DevTools + check Network tab for `/messages` POST. Responses should be JSON strings, not plain text.

**Common issues:**
- **Import errors:** Missing `sys.path` setup in new backend files
- **401 Unauthorized:** Token expired (frontend redirects to `/login`)
- **ChromaDB errors:** Collection not found → run `backend/utils/embed_and_store.py` to build index
- **FAISS index missing:** Orchestrator expects `faiss_index/` at project root. RAG setup creates it on first run if missing.
- **KeyError: '__fields_set__':** Pydantic v1→v2 migration issue. FAISS index was pickled with old Pydantic. Solution: Delete `faiss_index/` directory and let it rebuild. The code now auto-detects this and rebuilds automatically.

## Dependencies & External Services

- **Azure OpenAI:** Required for LLM (`client`) and embeddings (`embeddings`). Set in `.env`.
- **PostgreSQL:** Async driver (`asyncpg`). Database must exist before running `init_db.py`.
- **ChromaDB:** Persists to `backend/data/chromadb/`. Sentence-transformers model downloaded on first use.
- **FAISS:** CPU-only version (`faiss-cpu`). Index stored at `faiss_index/` relative to project root.

## Code Style Notes

- **Python:** Async everywhere, f-strings for logging, type hints on function signatures
- **TypeScript:** Functional components, hooks, explicit types for API responses
- **No tests:** Project has test scripts in `package.json` but no actual test files
- **No linting config:** ESLint extends `react-app` defaults (see `package.json`)
