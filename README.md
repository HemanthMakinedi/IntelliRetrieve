# IntelliRetrieve – Intelligent RAG Document Assistant

**IntelliRetrieve** is an enterprise-grade, modular **Retrieval-Augmented Generation (RAG)** application designed for high-accuracy document intelligence. It combines **BM25 Lexical Keyword Search**, **ChromaDB Dense Vector Search**, **Reciprocal Rank Fusion (RRF)**, **Cross-Encoder Reranking**, and strict **anti-hallucination prompt engineering** into a production-ready pipeline.

---

## 🌟 Key Features

* **Multi-Format Document Ingestion**: Parse, extract, and clean text from `.pdf`, `.docx`, `.txt`, and `.md` files.
* **Metadata-Preserving Chunking**: Configurable `RecursiveCharacterTextSplitter` preserving page numbers, chunk index, document ID, and filename.
* **Open-Source Vector Embeddings**: Pre-warmed `sentence-transformers/all-MiniLM-L6-v2` loaded once on startup for zero-latency re-initialization.
* **Persistent Vector DB (ChromaDB)**: Cosine similarity indexing over document chunk embeddings with metadata filtering and chunk deletion.
* **Lexical BM25 Search**: Tokenized `RankBM25Okapi` search catching exact terminology, codes, and acronyms.
* **Hybrid Retrieval (RRF + Score Normalization)**: Dual-stream retrieval combined via Reciprocal Rank Fusion ($k=60$) and Min-Max score normalization with configurable weights (`BM25_WEIGHT`, `VECTOR_WEIGHT`).
* **Cross-Encoder Reranking**: Optional Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) candidate re-scoring for maximum precision context selection.
* **Anti-Hallucination Prompting**: Instructs LLM to answer strictly using retrieved context and return a clear refusal statement when information is absent.
* **LLM Provider Flexibility**: Supports OpenAI API and OpenAI-compatible endpoints (Ollama, vLLM, LMStudio). Exposes explicit configuration errors when unconfigured.
* **RAGAS Benchmark Suite**: Automated evaluation measuring *Faithfulness*, *Answer Relevancy*, *Context Precision*, and *Context Recall*.
* **Modern Web UI**: React + TypeScript + Vite dashboard with source snippet modals and step-by-step latency breakdown.

---

## 🏗️ Architecture Diagram

```mermaid
graph TD
    subgraph Ingestion Pipeline
        A[Uploaded File PDF / DOCX / TXT / MD] --> B[Document Loader & Text Cleaning]
        B --> C[Recursive Character Chunking]
        C --> D1[SentenceTransformers Embeddings]
        C --> D2[Lexical Tokenization]
        D1 --> E1[ChromaDB Vector Database]
        D2 --> E2[BM25 Retriever Index]
    end

    subgraph Query Execution Pipeline
        Q[User Question] --> F1[BM25 Search Top-K]
        Q --> F2[Vector Cosine Search Top-K]
        F1 --> G[Hybrid Retrieval Fusion RRF + Min-Max Norm]
        F2 --> G
        G --> H{Enable Reranking?}
        H -- Yes --> I[Cross-Encoder Reranker]
        H -- No --> J[Top Candidate Contexts]
        I --> J
        J --> K[Prompt Service & Anti-Hallucination Template]
        K --> L[OpenAI / Compatible LLM]
        L --> M[Structured Response Answer + Citations]
    end
```

---

## 🔬 Explicit RAG Pipeline Stages

IntelliRetrieve separates each processing stage into observable, standalone modules:

```text
Document Loading
      ↓
Text Cleaning
      ↓
Advanced Chunking
      ↓
Embeddings (SentenceTransformers)
      ↓
Vector DB (ChromaDB)  <--->  BM25 Indexing
      ↓
BM25 Search + Vector Search
      ↓
Hybrid Retrieval Fusion (RRF & Normalization)
      ↓
Optional Reranking (Cross-Encoder)
      ↓
Context Construction
      ↓
Prompt Engineering
      ↓
LLM Generation
      ↓
Answer + Source Citations
```

---

## 📐 Hybrid Fusion Formula

Scores from BM25 and Vector models operate on different scales. IntelliRetrieve combines candidates using a two-stage hybrid fusion mechanism:

### 1. Reciprocal Rank Fusion (RRF)
$$RRF\_Score(d) = w_{bm25} \cdot \frac{1}{k + rank_{bm25}(d)} + w_{vector} \cdot \frac{1}{k + rank_{vector}(d)}$$
*(where $k = 60$ is the standard RRF constant)*

### 2. Min-Max Score Normalization
$$Norm(score) = \frac{score - min\_score}{max\_score - min\_score + 1e-6}$$

$$\text{Hybrid Score}(d) = 0.5 \cdot \left( w_{bm25} \cdot Norm(BM25\_score) + w_{vector} \cdot Norm(Vector\_score) \right) + 0.5 \cdot \left( RRF\_Score(d) \cdot 50 \right)$$

---

## ⚙️ Installation & Setup

### Prerequisites
* Python 3.13+
* Node.js 18+ and npm

### 1. Clone Repository & Environment Setup
```bash
cp .env.example .env
```

Edit `.env` to configure your settings:
```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=your_openai_api_key_here

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
VECTOR_TOP_K=5
BM25_TOP_K=5
BM25_WEIGHT=0.4
VECTOR_WEIGHT=0.6
ENABLE_RERANKING=False
```

### 2. Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

---

## 🚀 Running the Application

### Start FastAPI Backend Engine
```bash
PYTHONPATH=backend uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be available at: [http://localhost:8000/docs](http://localhost:8000/docs)

### Start React + TypeScript Frontend
```bash
cd frontend
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## 📊 RAGAS Benchmark Evaluation

To execute automated RAGAS metrics over the benchmark test dataset:

```bash
python evaluation/evaluate_ragas.py
```

Results will be evaluated and saved to `evaluation/results/results.json`:
```json
{
  "timestamp": "2026-08-30 13:30:00",
  "test_cases_count": 4,
  "ragas_metrics": {
    "faithfulness": 1.0,
    "answer_relevancy": 0.94,
    "context_precision": 1.0,
    "context_recall": 1.0
  }
}
```

---

## 🧪 Running Automated Tests

Run unit and integration tests using `pytest`:

```bash
PYTHONPATH=backend pytest backend/tests/ -v
```

---

## 🐳 Running with Docker

Build and run using Docker Compose:

```bash
docker-compose up --build
```

---

## 📁 Project Directory Structure

```text
intelliretrieve/
│
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI Application Entrypoint
│   │   ├── api/                     # REST API Endpoints (documents, query, health)
│   │   ├── core/                    # Config (Pydantic BaseSettings) & Logging
│   │   ├── schemas/                 # Pydantic Schemas
│   │   └── services/                # Standalone RAG Services
│   │       ├── document_loader.py   # Multi-format Loader (PDF, DOCX, TXT, MD)
│   │       ├── chunking.py          # Metadata-preserving Text Splitter
│   │       ├── embeddings.py        # Hugging Face SentenceTransformer Singleton
│   │       ├── vector_store.py      # ChromaDB Persistent Storage
│   │       ├── bm25_retriever.py    # RankBM25 Lexical Search Engine
│   │       ├── hybrid_retriever.py  # RRF + Score Normalization Fusion
│   │       ├── reranker.py          # Cross-Encoder Reranker
│   │       ├── prompt_service.py    # Anti-Hallucination Prompt Service
│   │       ├── llm_service.py       # OpenAI-Compatible API Client
│   │       └── rag_pipeline.py      # Pipeline Orchestrator & Latency Logger
│   └── tests/                       # Pytest Suite (Unit + Integration)
│
├── frontend/                        # React + TypeScript + Vite Dashboard
│   ├── src/
│   │   ├── components/              # Chat, Document Manager, Settings
│   │   ├── services/                # Axios API Client
│   │   └── types/                   # TypeScript Interfaces
│   └── package.json
│
├── data/                            # Persistent Storage (Documents, Vector DB)
├── evaluation/                      # RAGAS Benchmark Suite & Results
├── .env.example                     # Environment Configuration Template
├── Dockerfile                       # Production Container Setup
├── docker-compose.yml               # Service Orchestration
├── requirements.txt                 # Pinned Backend Dependencies
└── README.md                        # Portfolio Documentation
```
