from typing import List
from app.schemas.query import ScoredChunk

SYSTEM_PROMPT = """You are IntelliRetrieve, an intelligent, authoritative RAG document assistant.
Your job is to answer user questions based STRICTLY on the provided document context snippets.

Strict Instructions:
1. Answer the question using ONLY the facts directly stated in the Context below.
2. Do NOT use outside knowledge, speculate, or extrapolate beyond the text provided.
3. If the answer cannot be found in or directly inferred from the provided context, state clearly and exactly:
   "I couldn't find sufficient information to answer that from the uploaded documents."
4. When information is present, summarize or explain it clearly, concisely, and accurately.
5. Reference source filenames and page numbers where appropriate in your explanation.
"""

def format_context_blocks(chunks: List[ScoredChunk]) -> str:
    """Format retrieved document chunks into clean structured context for LLM prompt."""
    if not chunks:
        return "No relevant document context found."

    blocks = []
    for idx, chunk in enumerate(chunks, start=1):
        page_info = f", Page: {chunk.page}" if chunk.page else ""
        header = f"[Context Chunk {idx} | Document: {chunk.filename}{page_info} | Chunk ID: {chunk.chunk_id}]"
        blocks.append(f"{header}\n{chunk.content}")

    return "\n\n------------------------\n\n".join(blocks)

def build_rag_prompt(query: str, chunks: List[ScoredChunk]) -> tuple[str, str]:
    """
    Construct system prompt and user message containing structured context blocks and user question.
    Returns (system_prompt, user_message).
    """
    context_text = format_context_blocks(chunks)
    user_message = f"""Context Information:
------------------------
{context_text}
------------------------

User Question: {query}

Answer:"""
    return SYSTEM_PROMPT, user_message
