# Architecture Overview – Facts-Only MF Assistant

This document explains how the system is organised, the responsibility of each component, and how data flows end-to-end—from document ingestion to answering a user question in the UI.

---

## 1. High-Level System Diagram

```
 ┌─────────────────┐    ingest data    ┌───────────────────────────────────────────────┐
 │ Raw Sources      │ ───────────────▶ │ Ingestion Pipeline (scripts/ingest_data.py)    │
 │ (PDF/HTML/CSV)   │                  │  • Docling extraction & chunking               │
 └─────────────────┘                  │  • OpenAI embeddings                           │
                                      │  • MongoDB metadata store                      │
                                      │  • Pinecone vector index                       │
                                      └───────────────────────────────────────────────┘
                                                    │
                                                    │ query vectors & metadata
                                                    ▼
                                  ┌───────────────────────────────────────────────┐
                                  │ Backend API (FastAPI / backend/app)          │
                                  │  • Safety filter                             │
                                  │  • Retrieval-Augmented Generation            │
                                  │  • Citation formatting                       │
                                  └───────────────────────────────────────────────┘
                                                    │
                                                    │ JSON responses
                                                    ▼
                                ┌────────────────────────────────────────────────┐
                                │ Frontend UI (React)                            │
                                │  • Chat interface + examples                   │
                                │  • Citation + disclaimer presentation          │
                                └────────────────────────────────────────────────┘
```

---

## 2. Component Responsibilities

### 2.1 Data Layer

| Component | Location | Responsibility |
|-----------|----------|----------------|
| Raw sources | `backend/data/raw/` | Store original AMC/SEBI/AMFI PDFs or HTML pages before processing |
| Processed text | `backend/data/processed/` | Cleaned plain-text extracted via Docling; used for chunking |
| Source registry | `backend/data/sources.csv` | Metadata per document (URL, scheme, section, last_updated, file name) |
| MongoDB | Configured via `.env` | Persists chunked text with metadata (`documents` collection) |
| Pinecone index | `mf-assistant-index` | Stores embeddings (1536-dim) for semantic search |

### 2.2 Ingestion & Processing

| Script | Purpose |
|--------|---------|
| `process_documents.py` | Batch convert PDFs → text via Docling and store in `processed/` |
| `scrape_amc.py` | Optional helper to fetch HTML content from AMC/AMFI websites |
| `ingest_data.py` | Master pipeline: reads `sources.csv`, chunks text, creates embeddings (OpenAI), writes to MongoDB + Pinecone |
| `setup_pinecone.py` | One-time helper to create/verify the serverless Pinecone index |

### 2.3 Backend (FastAPI)

| Module | Responsibility |
|--------|----------------|
| `app/main.py` | API surface: `/health`, `/query`, `/example-questions`. Orchestrates safety filter + RAG pipeline |
| `app/safety_filter.py` | Keyword-based detection of advisory/portfolio questions. Returns safe refusal with educational link |
| `app/retrieval.py` | VectorRetriever class: handles Pinecone client, embeddings generation, semantic search |
| `app/rag_pipeline.py` | RAGPipeline class: ties retrieval + GPT-4 generation + citation assembly |
| `app/models.py` | Pydantic schemas for requests/responses (`QueryRequest`, `QueryResponse`, `Citation`, `DocumentChunk`) |

### 2.4 Frontend (React + MUI)

| Component | Responsibility |
|-----------|----------------|
| `src/App.js` | Page layout; renders header, chat interface, disclaimer |
| `components/ChatInterface.js` | Manages conversation state, handles input, calls backend `/query`, displays responses with citations |
| `components/Disclaimer.js` | Persistent compliance banner (“Facts-only. No investment advice.”) |
| `services/api.js` | Fetch helpers for `/query` and `/example-questions` endpoints |
| `index.js / index.css` | React bootstrapping + base styles |

---

## 3. Data Flow Walkthrough

### 3.1 Corpus Ingestion

1. **Gather sources:** Add metadata rows to `backend/data/sources.csv` pointing to processed text file, URL, scheme, last updated month.
2. **Preprocess documents:** Place plaintext exports (via Docling or manual conversion) in `backend/data/processed/`.
3. **Ingest:** Run `python backend/scripts/ingest_data.py`.
   - Reads each source entry.
   - Splits text into overlapping chunks (default 500 tokens, 50 overlap).
   - Generates embeddings with OpenAI `text-embedding-ada-002`.
   - Inserts chunk metadata + content into MongoDB (`documents` collection).
   - Upserts vectors + metadata into Pinecone index (`mf-assistant-index`).
4. **Result:** MongoDB holds the text for citation display, Pinecone enables fast semantic retrieval. Both share the same document IDs (`<url>_<chunk_index>`).

### 3.2 Query Handling (Runtime)

1. **User input:** React frontend posts `{ question: "..." }` to `/query`.
2. **Backend intake:** FastAPI endpoint validates request.
3. **Safety filter:** `is_advisory_question` scans text for recommendation/portfolio keywords. If advisory:
   - Returns refusal template with educational link.
   - Bypasses the RAG pipeline.
4. **RAG flow:** For factual questions:
   - `VectorRetriever.retrieve` computes query embedding (OpenAI) and queries Pinecone for top-3 matches.
   - `RAGPipeline.generate_answer` constructs a prompt with retrieved context and calls GPT-4.
   - Response is truncated to ≤3 sentences, focusing on factual statements.
5. **Citation assembly:** Uses highest scoring chunk for citation metadata (URL, title, section, last_updated).
6. **Response:** JSON payload returned to frontend:
   ```json
   {
     "answer": "...",
     "citation": {
       "url": "...",
       "title": "...",
       "section": "...",
       "last_updated": "Nov 2024"
     },
     "is_advisory": false
   }
   ```

### 3.3 Frontend Presentation

1. Chat interface adds user message to local state.
2. Displays assistant message with:
   - Answer text (rendered within a `Paper` component).
   - Citation link + “Last updated” line.
   - Optional educational link for refusals.
3. Disclaimer component stays pinned at the bottom to reinforce compliance.

---

## 4. Sequence Diagram (Answering a Factual Question)

```
User          Browser UI        Frontend API        FastAPI Backend         Pinecone      MongoDB      OpenAI
 |  Ask Q  --->  |                  |                   |                      |            |            |
 |               |  POST /query     |                   |                      |            |            |
 |               |----------------->| fetch()           |                      |            |            |
 |               |                  |------------------>| validate request     |            |            |
 |               |                  |                   | safety_filter        |            |            |
 |               |                  |                   |----advisory?-------->|            |            |
 |               |                  |                   |        no            |            |            |
 |               |                  |                   | retrieve(query)      |            |            |
 |               |                  |                   |--------------------->| similarity |            |
 |               |                  |                   |<---------------------| top chunks |            |
 |               |                  |                   | build prompt         |            |            |
 |               |                  |                   |--------------------->|            | embeddings |
 |               |                  |                   |<---------------------|            | vector     |
 |               |                  |                   | chat completion      |            |------------|
 |               |                  |                   |----prompt----------->|            |            |
 |               |                  |                   |<---answer------------|            |            |
 |               |                  |                   | assemble citation    |------------| fetch meta |
 |               |                  |                   | return JSON          |            |            |
 |               |<-----------------| parse JSON        |                      |            |            |
 | display answer|                  | update UI         |                      |            |            |
```

---

## 5. Error Handling & Guardrails

| Layer | Safeguard |
|-------|-----------|
| Frontend | Shows friendly error message if fetch fails; disables send while awaiting response |
| Backend | Validates empty questions → HTTP 400; try/except wraps RAG pipeline returning HTTP 500 on failure |
| Safety filter | Prevents advisory or performance comparison replies; redirects user to educational resources |
| Pinecone integration | Upsert retries with both tuple and dict formats; alerts on connection errors |
| Ingestion | Logs progress per file; prints warning if Pinecone upsert fails |

---

## 6. Extensibility Guidelines

1. **Add more schemes/AMCs:**  
   - Place new processed text files in `backend/data/processed/`.  
   - Add rows to `sources.csv` with accurate metadata.  
   - Re-run `python scripts/ingest_data.py`.

2. **Change prompts/compliance rules:**  
   - Modify prompt in `RAGPipeline.generate_answer`.  
   - Adjust advisory keyword list in `safety_filter.py`.

3. **Switch LLM or embeddings provider:**  
   - Update OpenAI client usage in `retrieval.py` and `rag_pipeline.py`.  
   - Ensure Pinecone index dimension matches new embedding model.

4. **Deploy to production:**  
   - Run FastAPI with a production server (e.g., Uvicorn + Gunicorn).  
   - Build React app (`npm run build`) and serve via CDN or static hosting.  
   - Configure environment variables securely (GitHub secrets, Kubernetes, etc.).

---

## 7. Key Decisions & Rationale

- **Docling** selected for robust PDF → text conversion preserving structure.  
- **MongoDB + Pinecone** combo separates responsibilities: MongoDB for metadata retrieval, Pinecone for semantic search.  
- **OpenAI GPT-4 + ADA embeddings** for high-quality answers with small corpus.  
- **Rule-based safety filter** complements LLM guardrails to guarantee compliance.  
- **React + MUI** for quick UI scaffolding with accessible components.

---

## 8. Summary

The Facts-Only MF Assistant is a classic Retrieval-Augmented Generation system customised for mutual fund FAQs. Ingestion scripts compile verified source material into MongoDB/Pinecone. The backend enforces compliance before combining retrieval with GPT-4 generation. The frontend provides a guided chat experience with explicit citations and disclaimers, ensuring users receive “facts-only” responses at all times.

