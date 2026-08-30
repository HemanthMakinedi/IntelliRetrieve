import React from 'react';
import { Sparkles, FileText, Search, Zap, HelpCircle } from 'lucide-react';

interface EmptyStateProps {
  onSelectPrompt: (prompt: string) => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ onSelectPrompt }) => {
  const suggestions = [
    {
      icon: <Sparkles size={16} color="var(--accent-primary)" />,
      title: 'Main Objectives',
      prompt: 'What are the main objectives and findings described in the document?'
    },
    {
      icon: <FileText size={16} color="var(--accent-cyan)" />,
      title: 'Architecture Overview',
      prompt: 'Summarize the system architecture and key components.'
    },
    {
      icon: <Search size={16} color="var(--accent-emerald)" />,
      title: 'Retrieval Strategy',
      prompt: 'What retrieval and hybrid fusion techniques are implemented?'
    },
    {
      icon: <Zap size={16} color="#f59e0b" />,
      title: 'Key Comparisons',
      prompt: 'Compare the different methodologies and approaches in the uploaded documents.'
    }
  ];

  return (
    <div className="empty-state">
      <div className="empty-icon">
        <HelpCircle size={28} />
      </div>
      <h1 className="empty-title">Ask anything about your documents</h1>
      <p className="empty-subtitle">
        IntelliRetrieve processes your documents using hybrid BM25 and ChromaDB vector search to generate accurate answers grounded strictly in source context.
      </p>

      <div className="prompts-grid">
        {suggestions.map((item, idx) => (
          <div
            key={idx}
            className="prompt-card"
            onClick={() => onSelectPrompt(item.prompt)}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
              {item.icon}
              <span>{item.title}</span>
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              "{item.prompt}"
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
