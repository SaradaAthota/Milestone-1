# Facts-Only MF Assistant

A retrieval-augmented chatbot that answers factual questions about HDFC Mutual Fund schemes using verified public sources (AMC, SEBI, AMFI). All guidance is “facts-only” with citations and no investment advice.

---

## Overview

- **Product focus:** Groww — Mutual Fund FAQ assistant  
- **Primary goal:** Provide concise (≤3 sentences) factual answers with source citations and “Last updated” stamp  
- **Compliance:** Refuses advisory questions, never compares performance, never handles PII  

### Scope & Coverage

| AMC | Schemes |
| --- | ------- |
| HDFC Mutual Fund | HDFC Bluechip (Large Cap) · HDFC Flexi Cap · HDFC TaxSaver (ELSS) · HDFC Balanced Advantage |

**Data inputs (sample set – expand as needed):**
- Scheme factsheets, FAQs, SID/KIM excerpts, expense/exit load sections, riskometer notes
- Sources stored in `backend/data/sources.csv`

---

## Architecture & Tech Stack

- **Backend:** FastAPI · Python · Pydantic  
- **RAG pipeline:** Doc ingestion → OpenAI embeddings → Pinecone vector search → GPT-4 generation  
- **Storage:** MongoDB for text chunks + metadata, Pinecone for vectors  
- **Frontend:** React + Material UI  
- **Document processing:** Docling (PDF → text)  
- **CI/CD:** GitHub Actions (lint + build)  

### Project Structure

```
Milestone-1/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + routes
│   │   ├── rag_pipeline.py    # Retrieval + generation flow
│   │   ├── retrieval.py       # Pinecone similarity search
│   │   ├── safety_filter.py   # Advisory question guardrails
│   │   └── models.py          # Pydantic schemas
│   ├── scripts/
│   │   ├── setup_pinecone.py  # Optional helper to create index
│   │   ├── ingest_data.py     # Chunk + embed + upsert
│   │   ├── process_documents.py
│   │   └── scrape_amc.py
│   ├── data/
│   │   ├── raw/               # Place original PDFs/HTML
│   │   ├── processed/         # Clean text used for embeddings
│   │   └── sources.csv        # Metadata (URL, scheme, last_updated…)
│   ├── requirements.txt
│   └── env.example
├── frontend/
│   ├── src/
│   │   ├── App.js
│   │   ├── components/
│   │   │   ├── ChatInterface.js
│   │   │   └── Disclaimer.js
│   │   └── services/api.js
│   ├── package.json
│   └── public/
└── README.md  (this file)
```

---

## Prerequisites

| Component | Notes |
| --------- | ----- |
| Python 3.9+ | Recommended: 3.10 or 3.11 |
| Node.js 18 LTS | **Required** — `react-scripts@5` is not compatible with Node 20 |
| npm 9 or 10 | Installed with Node 18 |
| MongoDB | Atlas (cloud) or local installation |
| Pinecone | Free tier account with serverless index |
| OpenAI API key | Access to GPT-4 + text-embedding-ada-002 |

Verify versions:

```bash
python --version
node -v      # expect 18.x.x
npm -v
```

If you previously installed Node 20, use **nvm-windows** or reinstall Node 18 from https://nodejs.org/en/download.

---

## Backend Setup

```bash
cd backend
python -m venv venv
# Windows PowerShell
.\venv\Scripts\Activate.ps1
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Environment Variables (`backend/.env`)

```bash
cp env.example .env
```

Fill in the values below:

| Key | Description |
| --- | ----------- |
| `MONGODB_URI` | Atlas connection string or `mongodb://localhost:27017` |
| `MONGODB_DB_NAME` | Default: `mf_assistant` |
| `PINECONE_API_KEY` | From Pinecone console |
| `PINECONE_INDEX_NAME` | Default: `mf-assistant-index` |
| `OPENAI_API_KEY` | OpenAI secret key |
| `OPENAI_MODEL` | Default: `gpt-4` |
| `CORS_ORIGINS` | Defaults to `http://localhost:3000` |
| `EDUCATIONAL_LINK` | Safe-refusal fallback link |

`PINECONE_ENVIRONMENT` is optional for new serverless indexes.

---

## Pinecone Setup

### Option A — Automated script (recommended)

```bash
cd backend
python scripts/setup_pinecone.py
```

The script will:
1. Check connection with your API key  
2. Create `mf-assistant-index` (1536 dims, cosine) if missing  
3. Print index statistics  

### Option B — Manual (Pinecone console)

1. Log in to https://app.pinecone.io/  
2. Create serverless index  
   - **Name:** `mf-assistant-index`  
   - **Dimensions:** `1536` (for `text-embedding-ada-002`)  
   - **Metric:** `cosine`  
   - **Cloud/Region:** choose any free-tier option (e.g., AWS `us-east-1`)  
3. Generate an API key and add it to `.env`

If you see `The official Pinecone python package has been renamed…`, reinstall:

```bash
pip uninstall pinecone-client -y
pip install pinecone==3.0.0
```

---

## MongoDB Setup

### Option A — MongoDB Atlas (cloud, easiest)

1. Create free account at https://www.mongodb.com/cloud/atlas/register  
2. Deploy an **M0 shared** cluster (AWS, any region)  
3. Create a database user (e.g., `mf-assistant-user` + strong password)  
4. Add your IP to the access list (or `0.0.0.0/0` for development)  
5. Copy the connection string (Driver: Python, Version: 3.6+)  
6. Update `.env`:

```env
MONGODB_URI=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/mf_assistant?retryWrites=true&w=majority
MONGODB_DB_NAME=mf_assistant
```

**Quick test:**

```bash
cd backend
python -c "from pymongo import MongoClient; import os; from dotenv import load_dotenv; load_dotenv(); client = MongoClient(os.getenv('MONGODB_URI')); client.admin.command('ping'); print('✅ MongoDB Atlas connection successful!')"
```

### Option B — Local MongoDB (Windows)

1. Download Community Server MSI from https://www.mongodb.com/try/download/community  
2. Install with **“Install MongoDB as a Service”** checked  
3. Verify service:

```powershell
Get-Service MongoDB
Start-Service MongoDB    # if stopped
```

4. Use `MONGODB_URI=mongodb://localhost:27017` in `.env`

**Note:** `mongosh` is optional. To verify without it:

```powershell
cd backend
python -c "from pymongo import MongoClient; client = MongoClient('mongodb://localhost:27017'); print(client.list_database_names())"
```

---

## Data Ingestion

Convert the curated documents into embeddings stored in MongoDB + Pinecone.

```bash
cd backend
python scripts/ingest_data.py
```

Expected log:

```
Processing: backend/data/processed/hdfc_bluechip_factsheet.txt
Processed X chunks from ...
Ingestion complete!
```

If you see Pinecone upsert errors, the script retries automatically using the newer vector format.

---

## Starting the Application

### 1. Backend API (FastAPI)

Common command (virtual environment activated):

```bash
uvicorn app.main:app --reload --port 8000
```

If `uvicorn` is “not recognized”:

- Ensure the virtual environment is active (`.\venv\Scripts\Activate.ps1`)  
- Or run `python -m uvicorn app.main:app --reload --port 8000`  

Health check & docs:

- http://localhost:8000/health → `{"status":"healthy"}`
- http://localhost:8000/docs → interactive Swagger UI  

Keep this terminal open.

### 2. Frontend (React)

> **Node 18 required.** After switching versions, open a new terminal.

```bash
cd frontend
npm install          # run once after cleaning node_modules
npm start
```

If `react-scripts` is missing:

```powershell
Remove-Item node_modules -Recurse -Force
Remove-Item package-lock.json -Force
npm cache clean --force
npm install --legacy-peer-deps
npm install react-scripts@5.0.1 --save-dev
npx --yes react-scripts@5.0.1 start
```

The UI runs at http://localhost:3000

---

## Quick Verification Checklist

- [ ] Backend running on port 8000 (health check OK)  
- [ ] Frontend running on port 3000  
- [ ] Pinecone index shows vectors (`describe_index_stats`)  
- [ ] MongoDB has documents (e.g., `db.documents.countDocuments()`)  
- [ ] Sample queries return answers with citations  
- [ ] Advisory questions trigger safe refusal  

### Manual Test Flow

1. Ask factual question e.g. “What is the expense ratio of HDFC Bluechip Fund?”  
2. Confirm response ≤3 sentences + citation + “Last updated…”  
3. Ask “Should I buy HDFC Bluechip Fund?” → Expect refusal with educational link  
4. Check backend logs for 200 responses  
5. Ensure disclaimer banner present (“Facts-only. No investment advice.”)  

---

## Sample Q&A

| Question | Expected Answer (summary) | Citation |
| -------- | ------------------------- | -------- |
| What is the expense ratio of HDFC Bluechip Fund? | Regular: 1.75% · Direct: 0.75% | HDFC Bluechip Fund Factsheet |
| What is the ELSS lock-in period? | 3-year mandatory lock-in (SEBI) | HDFC TaxSaver Factsheet / SEBI FAQ |
| Minimum SIP for HDFC Flexi Cap Fund? | ₹500 per month (SIP); ₹5,000 lump sum | HDFC Flexi Cap Factsheet |
| Exit load for HDFC TaxSaver Fund? | Nil (ELSS lock-in applies) | HDFC TaxSaver Factsheet |
| Riskometer for HDFC Balanced Advantage Fund? | Moderate risk (3/6) | HDFC Balanced Advantage Factsheet |
| How to download capital gains statement? | Log in → Statements → Capital Gains → Download | HDFC MF FAQs |

Full sample answers (≤3 sentences each) with references are embedded in the application flow.

---

## RAG Workflow Summary

1. **Pre-processing:** Documents cleaned with Docling and split into overlapping chunks  
2. **Storage:** MongoDB holds chunk text + metadata (url, title, scheme, last_updated)  
3. **Embedding:** OpenAI `text-embedding-ada-002` → 1536-d vectors stored in Pinecone  
4. **Retrieval:** Pinecone similarity search returns top-k chunks  
5. **Generation:** GPT-4 composes factual answer (≤3 sentences) referencing retrieved context  
6. **Guardrails:** Safety filter intercepts advisory/portfolio intents and responds with refusal + educational link  

---

## Compliance & Safety Controls

- Uses only AMC / SEBI / AMFI sources  
- Every answer includes one citation URL + “Last updated from sources: <Month Year>”  
- Answers limited to factual content (no recommendations, no PII, no performance talk)  
- Advisory language triggers a refusal: “Facts-only. No investment advice.”  
- Disclaimer displayed in UI footer and within responses when needed  

---

## Known Limitations & Future Work

- Data set limited to sample documents (update `backend/data/processed` + re-run ingestion)  
- Manual refresh required to keep “Last updated” current  
- No authentication / rate limiting (prototype scope)  
- No automated CI deployment beyond lint/build checks  
- Additional AMCs or schemes require more documents + metadata updates  

---

## Troubleshooting Reference

| Issue | Resolution |
| ----- | ---------- |
| `uvicorn` not recognized | Activate virtualenv or run `python -m uvicorn ...` |
| Pinecone rename error | Install `pinecone==3.0.0`; uninstall `pinecone-client` |
| `react-scripts` not found | Delete `node_modules`, reinstall, ensure Node 18, run `npm install --legacy-peer-deps` |
| `npm error could not determine executable to run` | Usually caused by Node 20; switch to Node 18 or install local `react-scripts@5.0.1` |
| `mongosh` not recognized | Optional; verify MongoDB via Python or install MongoDB Shell separately |
| MongoDB connection failures | Check `.env`, ensure service running or Atlas IP whitelisted |
| OpenAI errors | Verify API key & quota; ensure environment variable is set |
| Pinecone upsert errors | Confirm index exists and uses 1536 dimensions |

---

## Deliverables & Key Files

- `backend/data/processed/` — sample HDFC factsheet & FAQ extracts  
- `backend/data/sources.csv` — metadata with URL/title/last_updated values  
- `backend/scripts/ingest_data.py` — data loader (re-run after adding documents)  
- `frontend/src/components/Disclaimer.js` — UI disclaimer (“Facts-only. No investment advice.”)  

---

## License & Disclaimer

Prototype project for educational purposes.  
All responses must be factual, cite official sources, and include the disclaimer “Facts-only. No investment advice.”

---

**Ready to use:** follow the setup steps above and run your factual mutual fund assistant. All documentation has been consolidated into this README. !*** End Patch

