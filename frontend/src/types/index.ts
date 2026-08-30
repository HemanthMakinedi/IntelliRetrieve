export type ThemeMode = 'dark' | 'light';
export type ActiveView = 'chat' | 'documents' | 'evaluation' | 'settings';

export interface DocumentInfo {
  document_id: string;
  filename: string;
  file_type: string;
  chunk_count: number;
  upload_timestamp: string;
  file_size_bytes: number;
}

export interface DocumentUploadResponse {
  message: string;
  document_id: string;
  filename: string;
  chunk_count: number;
  status: string;
}

export interface SourceCitation {
  document: string;
  document_id: string;
  page?: number;
  chunk_id: string;
  chunk_index: number;
  score: number;
  snippet: string;
}

export interface RetrievalLatency {
  bm25_ms: number;
  vector_ms: number;
  hybrid_ms: number;
  rerank_ms: number;
  llm_ms: number;
  total_ms: number;
}

export interface RetrievalMetadata {
  top_k_used: number;
  reranker_enabled: boolean;
  bm25_weight: number;
  vector_weight: number;
  total_candidates: number;
  latency: RetrievalLatency;
}

export interface QueryResponse {
  query: string;
  answer: string;
  sources: SourceCitation[];
  retrieval_metadata: RetrievalMetadata;
}

export interface HealthStatus {
  status: string;
  app_name: string;
  version: string;
  documents_indexed: number;
  chunks_indexed: number;
  vector_store_status: string;
  bm25_status: string;
  llm_configured: boolean;
  embedding_model: string;
}

export interface RAGSettings {
  top_k: number;
  bm25_weight: number;
  vector_weight: number;
  enable_reranking: boolean;
}

export interface EvaluationSample {
  question: string;
  answer: string;
  contexts: string[];
  ground_truth: string;
  latency_ms: number;
}

export interface EvaluationResponse {
  status: 'available' | 'unavailable' | 'error';
  message?: string;
  llm_configured: boolean;
  timestamp?: string;
  test_cases_count?: number;
  ragas_metrics?: Record<string, number>;
  sample_evaluations?: EvaluationSample[];
}
