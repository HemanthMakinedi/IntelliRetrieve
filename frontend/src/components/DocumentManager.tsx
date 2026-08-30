import React, { useState } from 'react';
import { Upload, FileText, Trash2, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { DocumentInfo } from '../types';
import { uploadDocument, deleteDocument } from '../services/api';

interface DocumentManagerProps {
  documents: DocumentInfo[];
  onRefresh: () => void;
}

export const DocumentManager: React.FC<DocumentManagerProps> = ({ documents, onRefresh }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError(null);
    setSuccess(null);

    try {
      const res = await uploadDocument(file);
      setSuccess(`Indexed '${res.filename}' (${res.chunk_count} chunks)`);
      onRefresh();
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Failed to upload document.';
      setError(msg);
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleDelete = async (docId: string, filename: string) => {
    if (!confirm(`Are you sure you want to delete '${filename}'?`)) return;

    try {
      await deleteDocument(docId);
      onRefresh();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete document.');
    }
  };

  return (
    <div className="card">
      <div className="card-title">
        <FileText size={16} /> Knowledge Base Documents
      </div>

      <label className="upload-dropzone">
        <input
          type="file"
          accept=".pdf,.docx,.txt,.md"
          onChange={handleFileChange}
          style={{ display: 'none' }}
          disabled={uploading}
        />
        {uploading ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
            <Loader2 className="animate-spin" size={20} color="#06b6d4" />
            <span style={{ fontSize: '0.85rem' }}>Processing & Indexing...</span>
          </div>
        ) : (
          <div>
            <Upload size={24} color="#06b6d4" style={{ marginBottom: '0.35rem' }} />
            <div style={{ fontSize: '0.85rem', fontWeight: 600 }}>Click to Upload Document</div>
            <div style={{ fontSize: '0.75rem', color: '#9ca3af' }}>PDF, DOCX, TXT, MD</div>
          </div>
        )}
      </label>

      {error && (
        <div style={{ margin: '0.75rem 0', fontSize: '0.8rem', color: '#ef4444', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
          <AlertCircle size={14} /> {error}
        </div>
      )}

      {success && (
        <div style={{ margin: '0.75rem 0', fontSize: '0.8rem', color: '#10b981', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
          <CheckCircle size={14} /> {success}
        </div>
      )}

      <div style={{ marginTop: '1rem' }}>
        <div style={{ fontSize: '0.8rem', color: '#9ca3af', marginBottom: '0.5rem', fontWeight: 500 }}>
          Indexed Documents ({documents.length})
        </div>

        {documents.length === 0 ? (
          <div style={{ fontSize: '0.8rem', color: '#6b7280', fontStyle: 'italic', textAlign: 'center', padding: '0.75rem' }}>
            No documents uploaded yet.
          </div>
        ) : (
          documents.map((doc) => (
            <div key={doc.document_id} className="doc-item">
              <div>
                <div style={{ fontWeight: 500, wordBreak: 'break-all' }}>{doc.filename}</div>
                <div style={{ fontSize: '0.7rem', color: '#9ca3af' }}>
                  {doc.chunk_count} chunks • {(doc.file_size_bytes / 1024).toFixed(1)} KB
                </div>
              </div>
              <button
                className="btn-icon"
                onClick={() => handleDelete(doc.document_id, doc.filename)}
                title="Delete Document"
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
