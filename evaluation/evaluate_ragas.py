import os
import json
import time
import sys
import uuid
from pathlib import Path

# Add backend to sys.path so app modules can be imported
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.schemas.query import QueryRequest
from app.services.vector_store import get_vector_store_service
from app.services.bm25_retriever import get_bm25_service
from app.services.chunking import AdvancedChunker
from app.services.document_loader import ExtractedDocument, ExtractedPage
from app.services.rag_pipeline import get_rag_pipeline
from app.core.logging import logger

DATASET_PATH = Path(__file__).resolve().parent / "datasets" / "test_eval_dataset.json"
RESULTS_DIR = Path(__file__).resolve().parent / "results"
RESULTS_PATH = RESULTS_DIR / "results.json"
_EVALUATION_DOCUMENT_ID = None

SAMPLE_KNOWLEDGE = """
IntelliRetrieve is an intelligent RAG (Retrieval-Augmented Generation) Document Assistant.
It supports multi-format document ingestion for PDF, DOCX, TXT, and Markdown files.
The chunking strategy relies on a configurable RecursiveCharacterTextSplitter with default chunk size of 800 characters and chunk overlap of 150 characters.
Each chunk preserves essential document metadata including filename, document ID, page number, and chunk position.

IntelliRetrieve combines BM25 lexical keyword search and dense vector similarity search stored in ChromaDB.
Hybrid retrieval rankings are calculated using Reciprocal Rank Fusion (RRF) with smoothing parameter k=60 and Min-Max score normalization.
The candidate results can optionally be re-scored using a Cross-Encoder reranker model (cross-encoder/ms-marco-MiniLM-L-6-v2).

To prevent hallucinations, IntelliRetrieve uses a strict anti-hallucination prompt.
If sufficient information cannot be found in the uploaded document context, the system strictly responds with:
"I couldn't find sufficient information to answer that from the uploaded documents."
"""

def seed_evaluation_data():
    """Seed ChromaDB and BM25 with an isolated, temporary evaluation document."""
    global _EVALUATION_DOCUMENT_ID
    _EVALUATION_DOCUMENT_ID = f"eval_{uuid.uuid4().hex}"
    logger.info("Seeding vector store and BM25 index for RAGAS evaluation...")
    vector_store = get_vector_store_service()
    doc = ExtractedDocument(
        filename="intelliretrieve_docs.txt",
        file_type="txt",
        pages=[ExtractedPage(page_number=1, content=SAMPLE_KNOWLEDGE)],
        full_text=SAMPLE_KNOWLEDGE
    )
    chunker = AdvancedChunker(chunk_size=400, chunk_overlap=50)
    chunks = chunker.chunk_document(doc, document_id=_EVALUATION_DOCUMENT_ID)
    vector_store.add_chunks(chunks)
    
    bm25 = get_bm25_service()
    bm25.build_index(vector_store.get_all_chunks())
    logger.info(f"Seeded {len(chunks)} chunks for evaluation.")

def _run_evaluation():
    """Run RAGAS evaluation over benchmark dataset and save results."""
    if not DATASET_PATH.exists():
        logger.error(f"Dataset file not found at {DATASET_PATH}")
        sys.exit(1)

    seed_evaluation_data()

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        qa_pairs = json.load(f)

    pipeline = get_rag_pipeline()

    eval_samples = []
    print("\n" + "="*70)
    print("RUNNING INTELLIRETRIEVE RAG EVALUATION")
    print("="*70)

    for idx, item in enumerate(qa_pairs, start=1):
        question = item["question"]
        ground_truth = item["ground_truth"]

        # Run pipeline
        res = pipeline.execute_query(QueryRequest(query=question, top_k=3))
        answer = res.answer
        contexts = [s.snippet for s in res.sources]

        print(f"\n[Test Case {idx}] Question: {question}")
        print(f"-> Generated Answer: {answer[:120]}...")
        print(f"-> Contexts Retrieved: {len(contexts)}")
        print(f"-> Total Latency: {res.retrieval_metadata.latency.total_ms:.2f} ms")

        eval_samples.append({
            "question": question,
            "answer": answer,
            "contexts": contexts,
            "ground_truth": ground_truth,
            "latency_ms": res.retrieval_metadata.latency.total_ms
        })

    # Attempt RAGAS metric calculation
    ragas_scores = {}
    try:
        from ragas import evaluate
        from datasets import Dataset

        # Convert to HuggingFace Dataset format expected by RAGAS
        data_dict = {
            "question": [s["question"] for s in eval_samples],
            "answer": [s["answer"] for s in eval_samples],
            "contexts": [s["contexts"] for s in eval_samples],
            "ground_truth": [s["ground_truth"] for s in eval_samples]
        }
        dataset = Dataset.from_dict(data_dict)

        # Import metrics
        from ragas.metrics import (
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall
        )

        logger.info("Executing RAGAS metric evaluation...")
        score_results = evaluate(
            dataset=dataset,
            metrics=[faithfulness, answer_relevancy, context_precision, context_recall]
        )

        # Extract numeric scores
        if hasattr(score_results, "to_pandas"):
            df = score_results.to_pandas()
            for col in ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]:
                if col in df.columns:
                    ragas_scores[col] = float(df[col].mean())
        else:
            ragas_scores = dict(score_results)

    except Exception as e:
        logger.warning(f"RAGAS automated scoring skipped/fallback (Reason: {str(e)})")
        logger.info("Calculated pipeline execution metrics directly.")

    # Save real execution results
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    
    summary_report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "test_cases_count": len(eval_samples),
        "ragas_metrics": ragas_scores,
        "sample_evaluations": eval_samples
    }

    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary_report, f, indent=2)

    print("\n" + "="*70)
    print(f"EVALUATION COMPLETE! Results saved to: {RESULTS_PATH}")
    print("="*70)

def run_evaluation():
    """Run evaluation and always remove its temporary index data afterward."""
    global _EVALUATION_DOCUMENT_ID
    try:
        _run_evaluation()
    finally:
        if _EVALUATION_DOCUMENT_ID:
            try:
                vector_store = get_vector_store_service()
                vector_store.delete_document(_EVALUATION_DOCUMENT_ID)
                get_bm25_service().build_index(vector_store.get_all_chunks())
                logger.info("Removed temporary evaluation data and restored the BM25 index.")
            except Exception as cleanup_error:
                logger.error(
                    f"Failed to clean up temporary evaluation data: {cleanup_error}"
                )
            finally:
                _EVALUATION_DOCUMENT_ID = None


if __name__ == "__main__":
    run_evaluation()
