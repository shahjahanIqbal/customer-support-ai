# Multi-Agent AI Customer Support Assistant

A web-based, multi-agent customer support system built with **Retrieval-Augmented
Generation (RAG)**. Specialized AI agents (Billing, Technical, Product,
Complaint, FAQ) are coordinated by an Intent Detection Agent and an Agent
Router, backed by a ChromaDB vector store over a fictional company
("TechMart Electronics") knowledge base.

> Capstone project implementing the architecture in `Multi_Agent_AI.docx`.

---

## 1. Architecture

```
Customer → Web Chat (Next.js) → Backend API (FastAPI)
                                     │
                     ┌───────────────┴───────────────┐
                     ▼                                ▼
            Intent Detection Agent          Conversation Memory (MongoDB)
                     │
                     ▼
                Agent Router
                     │
   ┌────────┬────────┼────────┬──────────┐
   ▼        ▼        ▼        ▼          ▼
Billing  Technical  Product  Complaint   FAQ
   │        │        │        │          │
   └────────┴────────┴────────┴──────────┘
                     │
                     ▼
          Retrieval System (RAG) → ChromaDB → knowledge_base/*.pdf
                     │
                     ▼
            Response Aggregator → Final Response
```

## 2. Tech Stack

| Layer | Choice |
|---|---|
| Frontend | React (Next.js) + Tailwind CSS + Axios |
| Backend | Python FastAPI |
| Orchestration | LangChain (LangGraph-ready) |
| Vector DB | **ChromaDB** (persisted locally) |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` (local) or via Hugging Face Inference API |
| LLM | Hugging Face Inference API (Llama 3 8B Instruct) — swappable for OpenAI / Gemini |
| Conversation memory / users | MongoDB (falls back to in-memory store if unavailable) |
| Auth | JWT (PyJWT + passlib/bcrypt) |
| Intent classifier | scikit-learn (TF-IDF + Logistic Regression), trained on Banking77-style data |

## 3. Folder Structure

```
customer-support-ai/
├── frontend/            # Next.js + Tailwind chat UI
├── backend/
│   ├── agents/           # billing, technical, product, complaint, faq, router, intent_detection
│   ├── rag/               # ingest.py, retriever.py, llm_client.py
│   ├── embeddings/        # embedder.py (HF + local sentence-transformers)
│   ├── vectorstore/       # chroma_store.py (ChromaDB wrapper)
│   ├── database/          # mongo_client.py (conversation memory + users)
│   ├── auth/              # JWT auth handler + FastAPI dependency
│   ├── api/                # auth_routes, chat_routes, analytics_routes
│   ├── models/             # Pydantic schemas
│   ├── training/           # train_intent_classifier.py, prepare_complaint_data.py
│   └── main.py              # FastAPI entrypoint
├── knowledge_base/        # FAQ, RefundPolicy, ShippingPolicy, Warranty, Pricing,
│                           # Products, InstallationGuide, UserManual (PDFs)
├── datasets/               # sample Banking-intent + CFPB complaint data
├── requirements.txt
├── .env.example
└── README.md
```

## 4. Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 20+
- (Optional) MongoDB running locally or an Atlas connection string
- (Optional) Docker

### Backend

```bash
cd customer-support-ai
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and set HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# (Get a free key at https://huggingface.co/settings/tokens)

# 1) Build the vector store from the knowledge base PDFs
python -m backend.rag.ingest

# 2) (Optional but recommended) Train the intent classifier on real data.
#    The provided sampleBankingData.csv is a tiny excerpt for pipeline testing —
#    download the full Banking77 dataset for real accuracy:
#    https://huggingface.co/datasets/PolyAI/banking77
python -m backend.training.train_intent_classifier --data datasets/sampleBankingData.csv

# 3) (Optional) Process the CFPB consumer complaint sample into a flat CSV
python -m backend.training.prepare_complaint_data --data datasets/sampleConsumerFinanceData.json

# 4) Run the API
uvicorn backend.main:app --reload --port 8000
```

Interactive API docs: http://localhost:8000/docs

### Frontend

```bash
cd customer-support-ai/frontend
npm install
# Create .env.local with: NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
npm run dev
```

Visit http://localhost:3000

### Docker (optional)

```bash
docker compose up --build
```

## 5. Hugging Face API Key (placeholder)

This project uses Hugging Face models for both embeddings and (optionally)
the LLM. A placeholder is wired into `backend/config.py` and `.env.example`:

```
HUGGINGFACE_API_KEY=hf_YOUR_HUGGINGFACE_API_KEY_HERE
```

Replace it with a real token from https://huggingface.co/settings/tokens.
Embeddings default to running **locally** via `sentence-transformers` (no API
key needed for that part) — set `EMBEDDING_BACKEND=hf_api` in `.env` if you'd
rather call the Hugging Face Inference API instead. The chat LLM (`LLM_PROVIDER=huggingface`)
does require a valid key; without one, agents still respond using retrieved
context with a graceful fallback message (see `backend/rag/llm_client.py`).

## 6. Datasets

- **`datasets/sampleBankingData.csv`** — sample banking-intent utterances
  (Banking77-style, tab-separated `text \t intent`), used by
  `train_intent_classifier.py`. Swap in the full [Banking77 dataset](https://huggingface.co/datasets/PolyAI/banking77)
  for production-quality intent detection across all 77 fine-grained intents.
- **`datasets/sampleConsumerFinanceData.json`** — sample CFPB Consumer
  Complaint Database export (Elasticsearch-style), processed by
  `prepare_complaint_data.py` into a flat CSV for the Complaint Agent /
  Analytics Dashboard. Full dataset: https://www.consumerfinance.gov/data-research/consumer-complaints/
- **`knowledge_base/*.pdf`** — the fictional TechMart Electronics company
  knowledge base (FAQ, Refund/Shipping/Warranty policies, Pricing, Product
  catalog, Installation Guide, User Manual) ingested into ChromaDB for RAG.

## 7. How Multi-Agent Routing Works (example)

> Query: *"I paid yesterday but Premium is still locked."*

1. **Intent Detection Agent** classifies this as both `billing` and `technical_support`.
2. **Agent Router** invokes `BillingAgent` (checks payment/subscription context) **and** `TechnicalAgent` (checks account/unlock issues) — matching the example in the project spec.
3. Each agent retrieves relevant chunks from ChromaDB (Pricing/RefundPolicy for Billing; UserManual/InstallationGuide for Technical).
4. The **Response Aggregator** merges both agents' answers into one reply.
5. The turn is saved to **Conversation Memory** (MongoDB) for history/analytics.

## 8. Evaluation Criteria Coverage

| Component | Where it's implemented |
|---|---|
| Frontend Design | `frontend/` — Next.js + Tailwind chat UI, auth forms, agent badges |
| Backend APIs | `backend/api/` — auth, chat, analytics REST endpoints (FastAPI) |
| Multi-Agent Architecture | `backend/agents/` — 5 specialized agents + router + intent detection |
| RAG Implementation | `backend/rag/`, `backend/vectorstore/`, `backend/embeddings/` — ChromaDB + sentence-transformers |
| LLM Integration | `backend/rag/llm_client.py` — Hugging Face / OpenAI / Gemini, pluggable |
| Database Design | `backend/database/mongo_client.py`, Pydantic schemas in `backend/models/` |
| Documentation & Deployment | This README + `.env.example` + Docker files |

## 9. Deployment

- **Frontend** → Vercel (`vercel --prod` inside `frontend/`)
- **Backend** → Railway or Render (`uvicorn backend.main:app --host 0.0.0.0 --port $PORT`)
- **Database** → MongoDB Atlas (set `MONGO_URI` accordingly)

## 10. Suggested Enhancements (Bonus, not yet implemented)

Voice support, multilingual conversations, sentiment-based routing for
frustrated customers, automatic ticket creation, human-agent handoff,
email/WhatsApp integration, AI-generated conversation summaries, an admin
dashboard to update the knowledge base, and satisfaction feedback analytics.
