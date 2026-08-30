import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Cpu, Clock } from 'lucide-react';
import { RetrievalMetadata } from '../types';

interface RetrievalDetailsProps {
  metadata: RetrievalMetadata;
}

export const RetrievalDetails: React.FC<RetrievalDetailsProps> = ({ metadata }) => {
  const [expanded, setExpanded] = useState(false);

  const { latency, top_k_used, bm25_weight, vector_weight, reranker_enabled, total_candidates } = metadata;

  return (
    <div style={{ marginTop: '0.5rem' }}>
      <button
        className="retrieval-toggle-btn"
        onClick={() => setExpanded(!expanded)}
      >
        <Clock size={12} />
        <span>Retrieval details ({latency.total_ms}ms)</span>
        {expanded ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
      </button>

      {expanded && (
        <div className="retrieval-details-box" style={{ marginTop: '0.35rem' }}>
          <div className="latency-chips">
            <span className="chip-latency">BM25: {latency.bm25_ms} ms</span>
            <span className="chip-latency">Vector: {latency.vector_ms} ms</span>
            <span className="chip-latency">Hybrid: {latency.hybrid_ms} ms</span>
            <span className="chip-latency">
              Reranker: {reranker_enabled ? `${latency.rerank_ms} ms` : '—'}
            </span>
            <span className="chip-latency" style={{ color: 'var(--accent-primary)', fontWeight: 600 }}>
              Total: {latency.total_ms} ms
            </span>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.35rem', paddingTop: '0.25rem', borderTop: '1px solid var(--border-subtle)' }}>
            <div>Top-K Used: {top_k_used}</div>
            <div>Candidates Evaluated: {total_candidates}</div>
            <div>BM25 Weight: {bm25_weight}</div>
            <div>Vector Weight: {vector_weight}</div>
            <div>Cross-Encoder Reranker: {reranker_enabled ? 'Enabled' : 'Disabled'}</div>
            <div>Fusion: RRF (k=60) + Min-Max Norm</div>
          </div>
        </div>
      )}
    </div>
  );
};
