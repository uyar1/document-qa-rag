# Document Q&A — RAG Pipeline with AWS Deployment

Upload PDF documents and ask questions about their content using Retrieval-Augmented Generation (RAG).

**🔴 Live Demo:** [http://16.170.232.68:8000](http://16.170.232.68:8000) *(may be offline to save costs)*

## How It Works

```
         ┌──────────┐
         │ PDF Upload│
         └─────┬────┘
               │
    ┌──────────▼──────────┐
    │   Text Extraction    │
    │   (PyPDF)            │
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │   Chunking           │
    │   (1000 chars,       │
    │    200 overlap)      │
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │   Embedding          │
    │   (all-MiniLM-L6-v2, │
    │    runs locally)     │
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │   Vector Store       │
    │   (ChromaDB)         │
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │   User Question      │
    │   → Similarity Search│
    │   → Top-K Chunks     │
    │   → Claude API       │
    │   → Answer + Sources │
    └─────────────────────┘
```

## Tech Stack

- **Python 3.12** — Core language
- **FastAPI** — REST API
- **LangChain** — RAG orchestration
- **ChromaDB** — Vector database
- **HuggingFace Embeddings (all-MiniLM-L6-v2)** — Local text-to-vector conversion
- **Claude (Anthropic API)** — Answer generation
- **Docker** — Containerization
- **AWS EC2** — Cloud deployment

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                     Frontend                         │
│           (HTML/CSS/JS, served by FastAPI)           │
│     Drag & drop upload  ·  Chat interface            │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                  FastAPI Backend                      │
│                                                      │
│  POST /upload     → PDF extract → chunk → embed      │
│                     → store in ChromaDB              │
│                                                      │
│  POST /query      → embed question → similarity      │
│                     search → top-K chunks            │
│                     → Claude API → answer            │
└──────────────────────┬──────────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
    ┌────▼────┐  ┌─────▼─────┐ ┌────▼────┐
    │ChromaDB │  │ HuggingFace│ │ Claude  │
    │(vectors)│  │ Embeddings │ │  API    │
    │ local   │  │   local    │ │ remote  │
    └─────────┘  └───────────┘ └─────────┘
```

## Cloud Deployment (AWS)

The app is deployed on an **AWS EC2 t2.micro** instance running Amazon Linux 2023.

**Deployment steps:**
1. Launch EC2 instance with SSH and HTTP access
2. Install Python 3.12 and dependencies (PyTorch CPU-only build for minimal footprint)
3. Clone repo, configure environment variables
4. Run uvicorn on port 8000 with public access

**Security configuration:**
- SSH (port 22) for administration
- HTTP (port 80, 443) and custom TCP (port 8000) for app access
- API keys stored in `.env` (not committed to repo)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Frontend UI |
| `GET` | `/docs` | Swagger API docs |
| `POST` | `/upload` | Upload a PDF for indexing |
| `POST` | `/query` | Ask a question about uploaded documents |

## Quick Start (Local)

### 1. Clone and install

```bash
git clone https://github.com/uyar1/document-qa-rag.git
cd document-qa-rag
python -m venv .venv
.venv\Scripts\activate       # Windows
pip install -r requirements.txt
pip install sentence-transformers
```

### 2. Set API keys

```bash
copy .env.example .env
# Edit .env with your Anthropic API key
```

### 3. Run

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000 — upload a PDF and start asking questions.

## Run with Docker

```bash
docker build -t document-qa-rag .
docker run -p 8000:8000 --env-file .env document-qa-rag
```

## Project Structure

```
document-qa-rag/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, serves frontend and API
│   └── rag.py           # RAG pipeline (ingest, embed, query)
├── static/
│   └── index.html       # Frontend UI (drag & drop, chat)
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## License

MIT
