import React, { useState } from 'react';
import { Upload, FileText, Trash2, CheckCircle, AlertCircle, Loader2, HardDrive } from 'lucide-react';
import { DocumentInfo } from '../types';
import { uploadDocument, deleteDocument } from '../services/api';

interface DocumentViewProps {
  documents: DocumentInfo[];
  onRefresh: () => void;
}

export const DocumentView: React.FC<DocumentViewProps> = ({ documents, onRefresh }) => {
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
      setSuccess(`Successfully indexed '${res.filename}' (${res.chunk_count} chunks)`);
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
    if (!confirm(`Are you sure you want to delete '${filename}' from the knowledge base?`)) return;

    try {
      await deleteDocument(docId);
      onRefresh();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete document.');
    }
  };

  const totalChunks = documents.reduce((acc, d) => acc + d.chunk_count, 0);
  const totalSizeKB = (documents.reduce((acc, d) => acc + d.file_size_bytes, 0) / 1024).toFixed(1);

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Knowledge Base Documents</h1>
        <p className="page-description">
          Upload documents to index into ChromaDB and BM25 search engines for grounding RAG responses.
        </p>
      </div>

      {/* Upload Drop Zone */}
      <div style={{ marginBottom: '2rem' }}>
        <label className="upload-dropzone" style={{ display: 'block', cursor: 'pointer' }}>
          <input
            type="file"
            accept=".pdf,.docx,.txt,.md"
            onChange={handleFileChange}
            style={{ display: 'none' }}
            disabled={uploading}
          />
          {uploading ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.75rem', padding: '1rem' }}>
              <Loader2 className="animate-spin" size={24} color="var(--accent-primary)" />
              <div>
                <div style={{ fontWeight: 600 }}>Extracting & Embedding Document...</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Creating vectors & updating BM25 index</div>
              </div>
            </div>
          ) : (
            <div style={{ padding: '1rem' }}>
              <Upload size={32} color="var(--accent-primary)" style={{ marginBottom: '0.5rem' }} />
              <div style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                Drop documents here or click to browse
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                Supported formats: PDF, DOCX, TXT, Markdown
              </div>
            </div>
          )}
        </label>

        {error && (
          <div style={{ marginTop: '0.75rem', fontSize: '0.85rem', color: '#ef4444', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <AlertCircle size={16} /> {error}
          </div>
        )}

        {success && (
          <div style={{ marginTop: '0.75rem', fontSize: '0.85rem', color: 'var(--accent-emerald)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <CheckCircle size={16} /> {success}
          </div>
        )}
      </div>

      {/* Storage Metrics Header Card */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
        <div style={{ backgroundColor: 'var(--bg-surface)', padding: '1rem', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Indexed Documents</div>
          <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)' }}>{documents.length}</div>
        </div>
        <div style={{ backgroundColor: 'var(--bg-surface)', padding: '1rem', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Total Chunks in ChromaDB</div>
          <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--accent-primary)' }}>{totalChunks}</div>
        </div>
        <div style={{ backgroundColor: 'var(--bg-surface)', padding: '1rem', borderRadius: '10px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Storage Size</div>
          <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>{totalSizeKB} KB</div>
        </div>
      </div>

      {/* Document Inventory Table */}
      {documents.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '3rem 1rem', backgroundColor: 'var(--bg-surface)', borderRadius: '12px', border: '1px solid var(--border-subtle)' }}>
          <HardDrive size={36} color="var(--text-muted)" style={{ marginBottom: '0.75rem' }} />
          <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>No documents in knowledge base</div>
          <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
            Upload a document above to begin retrieving answers.
          </div>
        </div>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Document Name</th>
              <th>Format</th>
              <th>Status</th>
              <th>Chunks</th>
              <th>Size</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.document_id}>
                <td style={{ fontWeight: 500 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <FileText size={16} color="var(--accent-primary)" />
                    <span>{doc.filename}</span>
                  </div>
                </td>
                <td>
                  <span style={{ textTransform: 'uppercase', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>
                    {doc.file_type}
                  </span>
                </td>
                <td>
                  <span className="status-pill success">
                    <CheckCircle size={12} /> Indexed
                  </span>
                </td>
                <td>{doc.chunk_count}</td>
                <td>{(doc.file_size_bytes / 1024).toFixed(1)} KB</td>
                <td>
                  <button
                    onClick={() => handleDelete(doc.document_id, doc.filename)}
                    style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', padding: '0.35rem' }}
                    title="Delete Document"
                  >
                    <Trash2 size={16} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
};
