from dotenv import load_dotenv
load_dotenv()

import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import anthropic
import tempfile

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
CHROMA_DIR = os.getenv("CHROMA_DIR", "./chroma_db")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ---------------------------------------------------------------------------
# Vector store (persistent)
# ---------------------------------------------------------------------------
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = Chroma(
    collection_name="documents",
    embedding_function=embeddings,
    persist_directory=CHROMA_DIR,
)

# ---------------------------------------------------------------------------
# Text splitter
# ---------------------------------------------------------------------------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ". ", " ", ""],
)

# ---------------------------------------------------------------------------
# LLM client
# ---------------------------------------------------------------------------
llm_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def ingest_pdf(content: bytes, filename: str) -> int:
    """Extract text from a PDF, split into chunks, and store embeddings."""
    # Write to temp file (PyPDFLoader needs a file path)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        loader = PyPDFLoader(tmp_path)
        pages = loader.load()

        # Add filename as metadata
        for page in pages:
            page.metadata["source"] = filename

        chunks = splitter.split_documents(pages)
        vectorstore.add_documents(chunks)

        return len(chunks)
    finally:
        os.unlink(tmp_path)


def query_documents(question: str, top_k: int = 5) -> dict:
    """Retrieve relevant chunks and generate an answer using Claude."""
    # Retrieve similar chunks
    results = vectorstore.similarity_search(question, k=top_k)

    if not results:
        return {
            "answer": "No documents found. Please upload a PDF first.",
            "sources": [],
        }

    # Build context from retrieved chunks
    context = "\n\n---\n\n".join(
        f"[Source: {doc.metadata.get('source', 'unknown')}, "
        f"Page {doc.metadata.get('page', '?')}]\n{doc.page_content}"
        for doc in results
    )

    # Query Claude
    message = llm_client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Based on the following document excerpts, answer the question. "
                    f"If the answer is not in the provided context, say so clearly. "
                    f"Cite which source and page you used.\n\n"
                    f"Context:\n{context}\n\n"
                    f"Question: {question}"
                ),
            }
        ],
    )

    answer = message.content[0].text
    sources = list({doc.metadata.get("source", "unknown") for doc in results})

    return {"answer": answer, "sources": sources}
