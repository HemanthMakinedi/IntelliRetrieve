import React from 'react';
import { FileText, X, Award, Hash, BookOpen } from 'lucide-react';
import { SourceCitation } from '../types';

interface SourcePanelProps {
  citation: SourceCitation | null;
  onClose: () => void;
}

export const SourcePanel: React.FC<SourcePanelProps> = ({ citation, onClose }) => {
  if (!citation) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <FileText size={18} color="var(--accent-primary)" />
            <h3 style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              {citation.document}
            </h3>
          </div>
          <button
            onClick={onClose}
            style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}
          >
            <X size={18} />
          </button>
        </div>

        <div style={{ display: 'flex', gap: '1rem', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          {citation.page && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
              <BookOpen size={14} color="var(--accent-cyan)" />
              <span>Page {citation.page}</span>
            </div>
          )}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
            <Hash size={14} color="var(--accent-primary)" />
            <span>Chunk: {citation.chunk_id}</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
            <Award size={14} color="var(--accent-emerald)" />
            <span>Score: {citation.score}</span>
          </div>
        </div>

        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-subtle)',
          borderRadius: '8px',
          padding: '1rem',
          fontSize: '0.875rem',
          lineHeight: '1.6',
          color: 'var(--text-primary)',
          maxHeight: '280px',
          overflowY: 'auto'
        }}>
          {citation.snippet}
        </div>

        <div style={{ display: 'flex', justifyContent: 'flex-end', paddingTop: '0.5rem' }}>
          <button
            onClick={onClose}
            style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              padding: '0.45rem 1rem',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '0.85rem'
            }}
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
