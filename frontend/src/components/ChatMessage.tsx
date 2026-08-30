import React from 'react';
import { Bot, User, BookOpen, FileText } from 'lucide-react';
import { QueryResponse, SourceCitation } from '../types';
import { RetrievalDetails } from './RetrievalDetails';

interface ChatMessageProps {
  sender: 'user' | 'assistant';
  text: string;
  response?: QueryResponse;
  isError?: boolean;
  onSelectCitation: (citation: SourceCitation) => void;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
  sender,
  text,
  response,
  isError,
  onSelectCitation,
}) => {
  const isUser = sender === 'user';

  return (
    <div className={`message-row ${isUser ? 'user' : 'assistant'}`}>
      <div className={`message-avatar ${isUser ? 'user' : 'assistant'}`}>
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      <div className="message-body">
        <div
          className="bubble-text"
          style={isError ? { borderLeft: '3px solid #ef4444' } : {}}
        >
          {text}
        </div>

        {/* Source Citations Pill List */}
        {!isUser && response && response.sources && response.sources.length > 0 && (
          <div style={{ marginTop: '0.4rem' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '0.25rem', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <BookOpen size={12} /> Sources ({response.sources.length}):
            </div>
            <div className="sources-bar">
              {response.sources.map((src, idx) => (
                <div
                  key={idx}
                  className="source-chip"
                  onClick={() => onSelectCitation(src)}
                  title="Click to view context snippet"
                >
                  <FileText size={12} />
                  <span>{src.document}</span>
                  {src.page && <span>· p.{src.page}</span>}
                  <span style={{ opacity: 0.7, fontSize: '0.7rem' }}>({src.score})</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Collapsible Retrieval Diagnostics */}
        {!isUser && response && response.retrieval_metadata && (
          <RetrievalDetails metadata={response.retrieval_metadata} />
        )}
      </div>
    </div>
  );
};
