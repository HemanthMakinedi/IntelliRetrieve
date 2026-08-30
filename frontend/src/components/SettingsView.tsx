import React from 'react';
import { Sliders, Moon, Sun, Layers, Cpu, ShieldCheck } from 'lucide-react';
import { RAGSettings, ThemeMode, HealthStatus } from '../types';

interface SettingsViewProps {
  settings: RAGSettings;
  onUpdateSettings: (newSettings: RAGSettings) => void;
  theme: ThemeMode;
  onToggleTheme: () => void;
  health: HealthStatus | null;
}

export const SettingsView: React.FC<SettingsViewProps> = ({
  settings,
  onUpdateSettings,
  theme,
  onToggleTheme,
  health
}) => {
  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Settings & Configuration</h1>
        <p className="page-description">
          Fine-tune RAG retrieval parameters, theme preferences, and system performance.
        </p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', maxWidth: '720px' }}>
        {/* Retrieval Controls */}
        <div style={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: '12px', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Sliders size={18} color="var(--accent-primary)" />
            Retrieval Parameters
          </h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', fontSize: '0.9rem' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.4rem' }}>
                <span style={{ fontWeight: 500 }}>Top-K Candidate Contexts</span>
                <span style={{ fontWeight: 700, color: 'var(--accent-primary)' }}>{settings.top_k}</span>
              </div>
              <input
                type="range"
                min="1"
                max="15"
                value={settings.top_k}
                onChange={(e) => onUpdateSettings({ ...settings, top_k: parseInt(e.target.value) || 5 })}
                style={{ width: '100%', accentColor: 'var(--accent-primary)', cursor: 'pointer' }}
              />
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                Number of relevant document chunks retrieved per user query.
              </div>
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.4rem' }}>
                <span style={{ fontWeight: 500 }}>BM25 Weight ({settings.bm25_weight})</span>
                <span style={{ fontWeight: 500 }}>Vector Weight ({settings.vector_weight})</span>
              </div>
              <input
                type="range"
                min="0.0"
                max="1.0"
                step="0.05"
                value={settings.bm25_weight}
                onChange={(e) => {
                  const val = parseFloat(e.target.value);
                  onUpdateSettings({
                    ...settings,
                    bm25_weight: val,
                    vector_weight: parseFloat((1.0 - val).toFixed(2))
                  });
                }}
                style={{ width: '100%', accentColor: 'var(--accent-cyan)', cursor: 'pointer' }}
              />
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                Controls Reciprocal Rank Fusion (RRF) and Min-Max Score Normalization balance between keyword search and semantic vector search.
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: '0.5rem', borderTop: '1px solid var(--border-subtle)' }}>
              <div>
                <div style={{ fontWeight: 500, display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                  <Layers size={16} color="var(--accent-emerald)" />
                  <span>Cross-Encoder Reranking</span>
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                  Re-score hybrid candidate chunks using ms-marco-MiniLM-L-6-v2 CrossEncoder.
                </div>
              </div>
              <input
                type="checkbox"
                checked={settings.enable_reranking}
                onChange={(e) => onUpdateSettings({ ...settings, enable_reranking: e.target.checked })}
                style={{ accentColor: 'var(--accent-emerald)', width: '18px', height: '18px', cursor: 'pointer' }}
              />
            </div>
          </div>
        </div>

        {/* Appearance */}
        <div style={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: '12px', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            {theme === 'dark' ? <Moon size={18} color="var(--accent-primary)" /> : <Sun size={18} color="var(--accent-primary)" />}
            Appearance & Theme
          </h3>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div style={{ fontWeight: 500, fontSize: '0.9rem' }}>Theme Mode</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                Active theme is saved in localStorage. Currently using {theme} mode.
              </div>
            </div>

            <button
              onClick={onToggleTheme}
              style={{
                backgroundColor: 'var(--bg-elevated)',
                border: '1px solid var(--border-strong)',
                color: 'var(--text-primary)',
                padding: '0.5rem 1rem',
                borderRadius: '8px',
                cursor: 'pointer',
                fontWeight: 600,
                fontSize: '0.85rem'
              }}
            >
              Switch to {theme === 'dark' ? 'Light' : 'Dark'} Mode
            </button>
          </div>
        </div>

        {/* System & Model Environment */}
        <div style={{ backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-subtle)', borderRadius: '12px', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Cpu size={18} color="var(--accent-cyan)" />
            Model & System Environment
          </h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span>Embedding Model:</span>
              <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontFamily: 'JetBrains Mono, monospace' }}>
                {health?.embedding_model || 'sentence-transformers/all-MiniLM-L6-v2'}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span>Vector Database:</span>
              <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontFamily: 'JetBrains Mono, monospace' }}>
                ChromaDB (Cosine Similarity)
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span>Lexical Search:</span>
              <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontFamily: 'JetBrains Mono, monospace' }}>
                RankBM25Okapi
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span>LLM Provider Status:</span>
              <span style={{ fontWeight: 600, color: health?.llm_configured ? 'var(--accent-emerald)' : '#f59e0b' }}>
                {health?.llm_configured ? 'LLM Provider: Connected' : 'LLM Provider: Not configured'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
