import axios from 'axios';
import {
  DocumentInfo, DocumentUploadResponse, QueryResponse,
  HealthStatus, RAGSettings, EvaluationResponse
} from '../types';

const API_BASE_URL = '/api';

export const fetchHealthStatus = async (): Promise<HealthStatus> => {
  const response = await axios.get<HealthStatus>(`${API_BASE_URL}/health`);
  return response.data;
};

export const fetchDocuments = async (): Promise<DocumentInfo[]> => {
  const response = await axios.get<DocumentInfo[]>(`${API_BASE_URL}/documents`);
  return response.data;
};

export const uploadDocument = async (file: File): Promise<DocumentUploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await axios.post<DocumentUploadResponse>(
    `${API_BASE_URL}/documents/upload`,
    formData,
    {
      headers: { 'Content-Type': 'multipart/form-data' },
    }
  );
  return response.data;
};

export const deleteDocument = async (documentId: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/documents/${documentId}`);
};

export const sendQuery = async (
  query: string,
  settings: RAGSettings
): Promise<QueryResponse> => {
  const response = await axios.post<QueryResponse>(`${API_BASE_URL}/query`, {
    query,
    top_k: settings.top_k,
    enable_reranking: settings.enable_reranking,
    bm25_weight: settings.bm25_weight,
    vector_weight: settings.vector_weight,
  });
  return response.data;
};

export const fetchEvaluationResults = async (): Promise<EvaluationResponse> => {
  const response = await axios.get<EvaluationResponse>(`${API_BASE_URL}/health/evaluation`);
  return response.data;
};
