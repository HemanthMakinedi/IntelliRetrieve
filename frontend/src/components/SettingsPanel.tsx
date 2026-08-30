import React from 'react';
import { Sliders, Layers } from 'lucide-react';
import { RAGSettings } from '../types';

interface SettingsPanelProps {
  settings: RAGSettings;
  onChange: (newSettings: RAGSettings) => void;
}

export const SettingsPanel: React.FC<SettingsPanelProps> = ({ settings, onChange }) => {
  const handleTopKChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    onChange({ ...settings, top_k: parseInt(e.target.value) || 5 });
  };

  const handleBm25WeightChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = parseFloat(e.target.value);
    onChange({
      ...settings,
      bm25_weight: val,
      vector_weight: parseFloat((1.0 - val).toFixed(2)),
    });
  };

  const handleRerankToggle = (e: React.ChangeEvent<HTMLInputElement>) => {
    onChange({ ...settings, enable_reranking: e.target.checked });
  };

  return (
    <div className="card">
      <div className="card-title">
        <Sliders size={16} /> Retrieval Pipeline Controls
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', fontSize: '0.85rem' }}>
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>Top-K Context Candidates:</span>
            <span style={{ fontWeight: 600, color: '#06b6d4' }}>{settings.top_k}</span>
          </div>
          <input
            type="range"
            min="1"
            max="15"
            value={settings.top_k}
            onChange={handleTopKChange}
            style={{ width: '100%', accentColor: '#06b6d4' }}
          />
        </div>

        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
            <span>BM25 Weight ({settings.bm25_weight})</span>
            <span>Vector Weight ({settings.vector_weight})</span>
          </div>
          <input
            type="range"
            min="0.0"
            max="1.0"
            step="0.05"
            value={settings.bm25_weight}
            onChange={handleBm25WeightChange}
            style={{ width: '100%', accentColor: '#8b5cf6' }}
          />
          <div style={{ fontSize: '0.7rem', color: '#9ca3af', marginTop: '0.2rem' }}>
            Reciprocal Rank Fusion & Min-Max Normalization Balance
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: '0.35rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <Layers size={14} color="#10b981" />
            <span>Cross-Encoder Reranking</span>
          </div>
          <input
            type="checkbox"
            checked={settings.enable_reranking}
            onChange={handleRerankToggle}
            style={{ accentColor: '#10b981', width: '16px', height: '16px', cursor: 'pointer' }}
          />
        </div>
      </div>
    </div>
  );
};
