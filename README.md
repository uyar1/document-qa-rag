# Document Q&A — RAG Pipeline with AWS Deployment

Upload PDF documents and ask questions about their content using Retrieval-Augmented Generation (RAG).

## How It Works

```
         ┌──────────┐
         │  PDF Upload│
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
    │   (OpenAI)           │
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
- **OpenAI Embeddings** — Text-to-vector conversion
- **Claude (Anthropic)** — Answer generation
- **Docker** — Containerization
- **AWS (EC2 + S3)** — Cloud deployment

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/upload` | Upload a PDF for indexing |
| `POST` | `/query` | Ask a question about uploaded documents |

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/uyar1/document-qa-rag.git
cd document-qa-rag
python -m venv .venv
.venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

### 2. Set API keys

```bash
copy .env.example .env
# Edit .env with your actual API keys
```

### 3. Run

```bash
uvicorn app.main:app --reload
```

### 4. Use

Upload a PDF:
```bash
curl -X POST http://localhost:8000/upload -F "file=@document.pdf"
```

Ask a question:
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the main findings?"}'
```

Or open http://localhost:8000/docs for the interactive Swagger UI.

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
│   ├── main.py          # FastAPI endpoints
│   └── rag.py           # RAG pipeline (ingest, query)
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## License

MIT
