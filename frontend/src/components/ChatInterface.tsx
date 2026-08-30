import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, Loader2 } from 'lucide-react';
import { QueryResponse, RAGSettings, SourceCitation } from '../types';
import { sendQuery } from '../services/api';
import { EmptyState } from './EmptyState';
import { ChatMessage } from './ChatMessage';
import { SourcePanel } from './SourcePanel';

interface Message {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  response?: QueryResponse;
  timestamp: string;
  isError?: boolean;
}

interface ChatInterfaceProps {
  settings: RAGSettings;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({ settings }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedCitation, setSelectedCitation] = useState<SourceCitation | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (queryToSend?: string) => {
    const q = (queryToSend || input).trim();
    if (!q || loading) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      sender: 'user',
      text: q,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!queryToSend) setInput('');
    setLoading(true);

    try {
      const res = await sendQuery(q, settings);
      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: res.answer,
        response: res,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      console.error('RAG query error:', err);
      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: "I'm unable to generate an answer right now. Please check the AI provider configuration and try again.",
        isError: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-workspace">
      {messages.length === 0 ? (
        <EmptyState onSelectPrompt={(promptText) => handleSend(promptText)} />
      ) : (
        <div className="messages-scroll">
          {messages.map((msg) => (
            <ChatMessage
              key={msg.id}
              sender={msg.sender}
              text={msg.text}
              response={msg.response}
              isError={msg.isError}
              onSelectCitation={(citation) => setSelectedCitation(citation)}
            />
          ))}

          {loading && (
            <div className="message-row assistant">
              <div className="message-avatar assistant"><Bot size={16} /></div>
              <div className="message-body">
                <div className="bubble-text" style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', color: 'var(--text-muted)' }}>
                  <Loader2 className="animate-spin" size={18} color="var(--accent-primary)" />
                  <span>Searching BM25 & ChromaDB vector indexes...</span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      )}

      {/* Source Citation Modal */}
      <SourcePanel citation={selectedCitation} onClose={() => setSelectedCitation(null)} />

      {/* Input Bar */}
      <div className="input-container">
        <div className="input-box">
          <textarea
            className="textarea-input"
            placeholder="Ask a question about your uploaded documents..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={loading}
            rows={2}
          />
          <div className="input-actions">
            <span className="input-hint">Press Enter to send, Shift+Enter for new line</span>
            <button
              className="send-button"
              onClick={() => handleSend()}
              disabled={loading || !input.trim()}
              title="Send Message"
            >
              <Send size={16} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
