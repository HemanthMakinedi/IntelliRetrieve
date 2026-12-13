# IntelliRetrieve – Intelligent Hybrid RAG Document Assistant

**IntelliRetrieve** is a full-stack **Hybrid Retrieval-Augmented Generation (RAG)** application designed for high-accuracy document intelligence and question answering. It combines **BM25 Lexical Keyword Search**, **ChromaDB Dense Vector Search**, **Reciprocal Rank Fusion (RRF)**, **Cross-Encoder Reranking**, and strict **anti-hallucination prompt engineering** into an enterprise-ready pipeline with a polished React + TypeScript web interface.

### Problem Statement
Single-strategy RAG systems miss either exact technical keywords/IDs (when relying purely on dense vectors) or semantic paraphrases (when relying purely on BM25), and often generate ungrounded claims without verifiable document citations. **IntelliRetrieve** blends lexical BM25 + dense vector retrieval via RRF with optional Cross-Encoder reranking and page-level source attribution.

---

## 🌟 Key Features

* **Multi-Format Document Ingestion**: Parses, extracts, and cleans text from PDF (`.pdf`), Word (`.docx`), Plain Text (`.txt`), and Markdown (`.md`) files.
* **Metadata-Preserving Chunking**: Configurable `RecursiveCharacterTextSplitter` preserving page numbers, chunk IDs, document IDs, and file metadata.
* **Dense Vector Embeddings**: Open-source `sentence-transformers/all-MiniLM-L6-v2` loaded once on startup for local vector generation.
* **Persistent Vector Storage (ChromaDB)**: Cosine similarity indexing over document chunk embeddings with metadata filtering and document deletion support.
* **Lexical Keyword Search (BM25)**: Tokenized `RankBM25Okapi` search capturing exact terminology, technical jargon, and identifiers.
* **Hybrid Retrieval (RRF + Score Normalization)**: Dual-stream retrieval combined via Reciprocal Rank Fusion ($k=60$) and Min-Max score normalization with configurable weights (`BM25_WEIGHT`, `VECTOR_WEIGHT`).
* **Cross-Encoder Reranking**: Optional Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) re-scoring top candidates for precision context selection.
* **Anti-Hallucination Prompting**: Formatted context blocks instructing the LLM to answer strictly using retrieved context or provide a polite refusal when context is insufficient.
* **LLM Provider Flexibility**: Supports OpenAI API and OpenAI-compatible endpoints (including Google Gemini via the OpenAI compatibility layer, Ollama, vLLM, and LMStudio).
* **Source Citations with Verification**: Displays clickable document citations (`Document · Page X`) with snippet inspection modals.
* **Collapsible Retrieval Diagnostics**: Displays pipeline latency breakdowns (`BM25`, `Vector`, `Hybrid`, `Rerank`, `Total`) kept collapsed by default for a clean user experience.
* **RAGAS Benchmark Suite**: Automated evaluation measuring *Faithfulness*, *Answer Relevancy*, *Context Precision*, and *Context Recall*.
* **Modern Web Dashboard**: Responsive React 18 + TypeScript + Vite UI featuring an AI Chat interface, Document Workspace, Settings control panel, and persistent **Dark / Light** theme mode.

---

## 🏗️ Architecture & Pipeline Overview

![IntelliRetrieve Hybrid RAG Architecture](docs/diagrams/architecture.png)

```mermaid
graph TD
    subgraph Ingestion Pipeline
        A[Uploaded Document PDF / DOCX / TXT / MD] --> B[Text Extraction & Cleaning]
        B --> C[Recursive Character Chunking]
        C --> D1[SentenceTransformers Embeddings]
        C --> D2[BM25 Tokenization]
        D1 --> E1[ChromaDB Persistent Vector Store]
        D2 --> E2[BM25 Lexical Index]
    end

    subgraph Query & Retrieval Execution
        Q[User Query] --> F1[BM25 Search Top-K]
        Q --> F2[Vector Cosine Search Top-K]
        F1 --> G[Hybrid Fusion RRF k=60 + Min-Max Norm]
        F2 --> G
        G --> H{Cross-Encoder Reranking?}
        H -- Enabled --> I[ms-marco-MiniLM-L-6-v2 Reranker]
        H -- Disabled --> J[Top Candidate Context Chunks]
        I --> J
        J --> K[Anti-Hallucination Context Builder]
        K --> L[LLM Completion API OpenAI / Gemini]
        L --> M[Structured Response Answer + Sources + Latency]
    end
```

---

## 🛠️ Technology Stack

### Backend
* **Language & Framework**: Python 3.13+, FastAPI, Uvicorn
* **Vector Store**: ChromaDB (Persistent storage with Cosine Similarity)
* **Lexical Search**: RankBM25 (`rank_bm25`)
* **Embeddings**: HuggingFace `sentence-transformers/all-MiniLM-L6-v2`
* **Reranker**: CrossEncoder `cross-encoder/ms-marco-MiniLM-L-6-v2`
* **LLM Integration**: OpenAI Python SDK (`openai`) configured for OpenAI or Google Gemini (via OpenAI-compatible API)
* **Data Schemas & Settings**: Pydantic V2, `pydantic-settings`

### Frontend
* **Framework & Tooling**: React 18, TypeScript, Vite
* **HTTP Client**: Axios
* **Icons**: Lucide React (`lucide-react`)
* **Design System**: Vanilla CSS Design System with CSS Custom Properties, dual Dark/Light mode tokens, and `localStorage` persistence

### Benchmarking & Testing
* **Testing**: Pytest (`pytest`, `httpx`)
* **Evaluation**: RAGAS evaluation framework (`ragas`, HuggingFace `datasets`)

---

## 📁 Project Structure

```text
IntelliRetrieve/
│
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI Entrypoint & Static Serving
│   │   ├── api/                     # API Routers (documents, query, health, evaluation)
│   │   │   ├── routes_documents.py  # Upload, list, and delete documents
│   │   │   ├── routes_query.py      # Execute RAG query pipeline
│   │   │   └── routes_health.py     # System health and evaluation status
│   │   ├── core/                    # Application Configuration & Logging
│   │   ├── schemas/                 # Pydantic Schemas (Document, Query, Health)
│   │   └── services/                # Standalone RAG Services
│   │       ├── document_loader.py   # Multi-format document parser
│   │       ├── chunking.py          # Recursive text splitter preserving metadata
│   │       ├── embeddings.py        # SentenceTransformers singleton manager
│   │       ├── vector_store.py      # ChromaDB persistent vector service
│   │       ├── bm25_retriever.py    # BM25 lexical search service
│   │       ├── hybrid_retriever.py  # RRF and Min-Max score fusion
│   │       ├── reranker.py          # Cross-Encoder reranker service
│   │       ├── prompt_service.py    # Anti-hallucination prompt builder
│   │       ├── llm_service.py       # OpenAI / Gemini API client
│   │       └── rag_pipeline.py      # RAG pipeline orchestrator
│   └── tests/                       # Pytest unit and integration test suite
│
├── frontend/                        # React + TypeScript Web Dashboard
│   ├── src/
│   │   ├── components/              # ChatInterface, DocumentView, EvaluationView, SettingsView, Sidebar, Header, SourcePanel
│   │   ├── services/                # Axios API client functions
│   │   ├── types/                   # TypeScript interfaces
│   │   ├── App.tsx                  # Root Application Component
│   │   └── index.css                # Dual Theme CSS Design System
│   └── package.json
│
├── evaluation/                      # RAGAS Evaluation Benchmark Suite
│   ├── datasets/                    # Benchmark test dataset
│   ├── results/                     # Benchmark execution outputs (results.json)
│   └── evaluate_ragas.py            # RAGAS execution script
│
├── data/                            # Storage directory (documents, ChromaDB vector store)
├── .env.example                     # Environment configuration template
├── Dockerfile                       # Container build file
├── docker-compose.yml               # Multi-container orchestrator
├── requirements.txt                 # Pinned backend Python dependencies
└── README.md                        # Project documentation
```

---

## ⚡ How It Works

1. **Document Loading**: Users upload PDF, DOCX, TXT, or MD files via the web interface or API. Text is extracted cleanly using format-specific parsers (`pypdf`, `python-docx`).
2. **Text Cleaning**: Normalizes irregular whitespaces, line breaks, and special characters.
3. **Advanced Chunking**: Splits text into chunks using `RecursiveCharacterTextSplitter` (Default: 800 characters, 150 overlap) while attaching metadata (document ID, filename, page number, chunk index).
4. **Vector Embedding**: Generates 384-dimensional dense vectors using HuggingFace `all-MiniLM-L6-v2`.
5. **ChromaDB Indexing**: Stores embeddings and metadata persistently in ChromaDB.
6. **BM25 Lexical Indexing**: Tokenizes chunk contents and builds a `RankBM25Okapi` keyword index.
7. **Hybrid Retrieval**: When a query is submitted, BM25 and ChromaDB vector searches run concurrently. Candidate chunks are combined using **Reciprocal Rank Fusion (RRF)** with a smoothing constant of $k=60$ and Min-Max score normalization weighted by user settings.
8. **Optional Reranking**: If enabled, candidates pass through `cross-encoder/ms-marco-MiniLM-L-6-v2` for cross-attention re-scoring.
9. **Prompt Engineering**: Constructs structured context blocks (`[Context Chunk X | Document: Y, Page: Z]`) with strict anti-hallucination rules.
10. **LLM Generation**: Generates an answer grounded in source documents using OpenAI or Gemini (via OpenAI compatibility endpoint), returning the text along with verified citations and latency diagnostics.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health check returning status of ChromaDB, BM25 index, and LLM provider configuration. |
| `GET` | `/api/documents` | List all indexed documents with chunk counts and file sizes. |
| `POST` | `/api/documents/upload` | Upload a PDF, DOCX, TXT, or MD document to index into ChromaDB and BM25. |
| `DELETE` | `/api/documents/{document_id}` | Remove a document and its chunks from ChromaDB and BM25 index. |
| `POST` | `/api/query` | Execute end-to-end RAG query pipeline returning answer, source citations, and latency metrics. |
| `GET` | `/api/health/evaluation` | Fetch automated RAGAS evaluation results if available. |

---

## 📊 RAGAS Evaluation Results

IntelliRetrieve includes an automated evaluation runner (`evaluation/evaluate_ragas.py`) that evaluates queries against ground-truth benchmarks.

### Execution Benchmark (4 Test Cases)

```json
{
  "timestamp": "2026-08-30 14:53:16",
  "test_cases_count": 4,
  "sample_evaluations": [
    {
      "question": "What chunking strategy is implemented in IntelliRetrieve?",
      "ground_truth": "IntelliRetrieve uses a configurable RecursiveCharacterTextSplitter with default chunk size of 800 and chunk overlap of 150, preserving metadata such as page numbers and document IDs.",
      "answer": "Based on intelliretrieve_docs.txt (Page 1), IntelliRetrieve relies on a configurable RecursiveCharacterTextSplitter for its chunking strategy. By default, it uses a chunk size of 800 characters and a chunk overlap of 150 characters.",
      "contexts_retrieved": 3,
      "latency_ms": 5338.83
    },
    {
      "question": "How does IntelliRetrieve calculate hybrid search rankings?",
      "ground_truth": "IntelliRetrieve calculates hybrid rankings using Reciprocal Rank Fusion (RRF) with a smoothing constant of k=60 and Min-Max score normalization weighted by configurable BM25 and Vector weights.",
      "answer": "Based on the provided documents, IntelliRetrieve calculates hybrid retrieval rankings using Reciprocal Rank Fusion (RRF) with a smoothing parameter of k=60 and Min-Max score normalization. Additionally, candidate results can optionally be re-scored using a Cross-Encoder reranker model (cross-encoder/ms-marco-MiniLM-L-6-v2).",
      "contexts_retrieved": 3,
      "latency_ms": 5959.08
    },
    {
      "question": "What happens if an answer cannot be found in the uploaded documents?",
      "ground_truth": "If sufficient information is not available in the context, the system strictly responds with: 'I couldn't find sufficient information to answer that from the uploaded documents.'",
      "answer": "Based on the provided document (intelliretrieve_docs.txt, Page 1), if sufficient information cannot be found in the uploaded document context, IntelliRetrieve uses a strict anti-hallucination prompt and strictly responds with: 'I couldn't find sufficient information to answer that from the uploaded documents.'",
      "contexts_retrieved": 3,
      "latency_ms": 5289.49
    }
  ]
}
```

---

## ⚙️ Setup & Installation

### Prerequisites
* **Python**: 3.13 or compatible version
* **Node.js**: 18+ and npm

### 1. Clone Repository & Setup Environment
```bash
git clone https://github.com/HemanthMakinedi/IntelliRetrieve.git
cd IntelliRetrieve
cp .env.example .env
```

### 2. Configure Environment Variables
Edit `.env` to select your preferred LLM provider:

#### Option A: Using Google Gemini (via OpenAI-compatible API)
```env
LLM_PROVIDER="gemini"
LLM_MODEL="gemini-3.6-flash"
GEMINI_API_KEY="your_gemini_api_key_here"
OPENAI_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai/"
```

#### Option B: Using OpenAI
```env
LLM_PROVIDER="openai"
LLM_MODEL="gpt-4o-mini"
OPENAI_API_KEY="your_openai_api_key_here"
```

#### Option C: Security & Cors Settings (`.env`)
```env
CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173"
MAX_UPLOAD_SIZE_MB=25
```

### 3. Backend Setup
Create a virtual environment and install backend dependencies:
```bash
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Frontend Setup
Install frontend dependencies:
```bash
cd frontend
npm install
cd ..
```

---

## 🚀 Running the Application

### Option 1: Development Server

1. **Start Backend Server**:
```bash
# Windows PowerShell:
$env:PYTHONPATH="backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

2. **Start Frontend Web Dashboard**:
```bash
cd frontend
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

### Option 2: Docker Compose

Build and run the containerized application:
```bash
docker compose up --build
```

---

## 🧪 Testing & Verification

### Run Pytest Backend Test Suite
```bash
# Windows PowerShell:
$env:PYTHONPATH="backend"
python -m pytest backend/tests/ -v
```

### Build Production Frontend Bundle
```bash
cd frontend
npm run build
```

---

## 📸 Application Screenshots

| Feature View | Live UI Capture |
|---|---|
| **Hybrid RAG Chat & Source Citations** | ![Chat & Source Citations](docs/screenshots/chat-citations.png) |
| **Knowledge Base Document Manager** | ![Document Workspace](docs/screenshots/document-workspace.png) |
| **Retrieval & Fusion Settings** | ![Retrieval Settings](docs/screenshots/settings-panel.png) |

---

## 🔒 Security Notes

* **No Hardcoded Secrets**: All API keys are loaded strictly from environment variables (`.env`).
* **Git Exclusions**: `.env`, vector databases, virtual environments, and node modules are explicitly ignored by `.gitignore`.
* **Sanitized UI Error Handling**: Technical backend errors, API key issues, and stack traces are logged silently on the backend and never exposed in the user-facing Chat UI.
* **Frontend Security**: API keys are handled exclusively on the backend server and never sent to or stored in client-side React code.

---

## 📌 Limitations & Known Behavior

* **Local Embedding Warmup**: On initial backend launch, downloading HuggingFace embedding weights (`all-MiniLM-L6-v2`) requires an internet connection.
* **LLM Provider Requirement**: If no valid API key is configured, the system retrieves relevant document chunks and source citations normally, while presenting a polite notification regarding LLM answer generation.

---

## 🚀 Future Improvements

- Add streaming SSE responses for lower perceived Time-To-First-Token on long synthesis queries.
- Support multi-tenant collections / workspace isolation in ChromaDB and BM25 indexes.
- Add hybrid metadata filtering (date, document author/tag) before RRF scoring.

---

## 📜 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.
