import React from 'react';
import { Menu, ShieldCheck, AlertCircle, Database } from 'lucide-react';
import { ActiveView, HealthStatus, ThemeMode } from '../types';
import { ThemeToggle } from './ThemeToggle';

interface HeaderProps {
  activeView: ActiveView;
  health: HealthStatus | null;
  theme: ThemeMode;
  onToggleTheme: () => void;
  onToggleMobileMenu: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  activeView,
  health,
  theme,
  onToggleTheme,
  onToggleMobileMenu,
}) => {
  const getViewTitle = () => {
    switch (activeView) {
      case 'chat':
        return 'Document Assistant Chat';
      case 'documents':
        return 'Knowledge Base Documents';
      case 'evaluation':
        return 'RAGAS Benchmark Evaluation';
      case 'settings':
        return 'Retrieval & System Settings';
      default:
        return 'IntelliRetrieve';
    }
  };

  return (
    <header className="top-header">
      <div className="header-title">
        <button
          className="retrieval-toggle-btn"
          onClick={onToggleMobileMenu}
          style={{ display: 'none' }} // Visible on mobile via CSS
        >
          <Menu size={20} />
        </button>
        <span style={{ fontWeight: 600, fontSize: '1rem', color: 'var(--text-primary)' }}>
          {getViewTitle()}
        </span>
        <span className="view-badge">RAG Pipeline</span>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
        {health && (
          <div className="status-pill success" title={`Storage: ${health.embedding_model}`}>
            <Database size={12} />
            <span>ChromaDB ({health.chunks_indexed} chunks)</span>
          </div>
        )}

        {health && (
          <div
            className={`status-pill ${health.llm_configured ? 'success' : 'warning'}`}
            title={health.llm_configured ? 'LLM Provider: Connected' : 'LLM Provider: Not configured'}
          >
            {health.llm_configured ? <ShieldCheck size={12} /> : <AlertCircle size={12} />}
            <span>LLM: {health.llm_configured ? 'Connected' : 'Not configured'}</span>
          </div>
        )}

        <ThemeToggle theme={theme} onToggle={onToggleTheme} />
      </div>
    </header>
  );
};
