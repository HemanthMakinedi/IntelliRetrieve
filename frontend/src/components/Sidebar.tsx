import React from 'react';
import {
  MessageSquare, FileText, BarChart2, Sliders, Plus,
  ChevronLeft, ChevronRight, Cpu, Trash2
} from 'lucide-react';
import { ActiveView, DocumentInfo } from '../types';

interface SidebarProps {
  activeView: ActiveView;
  onSelectView: (view: ActiveView) => void;
  onNewChat: () => void;
  documents: DocumentInfo[];
  onDeleteDocument: (docId: string, filename: string) => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeView,
  onSelectView,
  onNewChat,
  documents,
  onDeleteDocument,
  collapsed,
  onToggleCollapse,
  mobileOpen,
  onCloseMobile
}) => {
  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''} ${mobileOpen ? 'mobile-open' : ''}`}>
      <div className="sidebar-header">
        <div className="brand-logo" onClick={() => onSelectView('chat')} style={{ cursor: 'pointer' }}>
          <div className="brand-icon">
            <Cpu size={18} />
          </div>
          {!collapsed && <span>IntelliRetrieve</span>}
        </div>
        <button
          className="retrieval-toggle-btn"
          onClick={onToggleCollapse}
          title={collapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
          style={{ padding: '0.25rem' }}
        >
          {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
        </button>
      </div>

      <div className="nav-section">
        <button
          className="nav-item new-chat-btn"
          onClick={() => {
            onNewChat();
            onSelectView('chat');
            onCloseMobile();
          }}
        >
          <Plus size={18} />
          {!collapsed && <span>New Chat</span>}
        </button>

        <button
          className={`nav-item ${activeView === 'chat' ? 'active' : ''}`}
          onClick={() => { onSelectView('chat'); onCloseMobile(); }}
        >
          <MessageSquare size={18} />
          {!collapsed && <span>Chat</span>}
        </button>

        <button
          className={`nav-item ${activeView === 'documents' ? 'active' : ''}`}
          onClick={() => { onSelectView('documents'); onCloseMobile(); }}
        >
          <FileText size={18} />
          {!collapsed && <span>Documents</span>}
        </button>

        <button
          className={`nav-item ${activeView === 'evaluation' ? 'active' : ''}`}
          onClick={() => { onSelectView('evaluation'); onCloseMobile(); }}
        >
          <BarChart2 size={18} />
          {!collapsed && <span>Evaluation</span>}
        </button>

        <button
          className={`nav-item ${activeView === 'settings' ? 'active' : ''}`}
          onClick={() => { onSelectView('settings'); onCloseMobile(); }}
        >
          <Sliders size={18} />
          {!collapsed && <span>Settings</span>}
        </button>
      </div>

      {!collapsed && (
        <div className="sidebar-docs">
          <div className="sidebar-docs-title">
            Indexed Files ({documents.length})
          </div>

          {documents.length === 0 ? (
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', padding: '0.5rem', fontStyle: 'italic' }}>
              No files uploaded yet.
            </div>
          ) : (
            documents.map((doc) => (
              <div
                key={doc.document_id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0.45rem 0.55rem',
                  borderRadius: '6px',
                  fontSize: '0.8rem',
                  color: 'var(--text-secondary)',
                  marginBottom: '0.25rem'
                }}
              >
                <div style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '170px' }}>
                  <span style={{ fontWeight: 500 }}>{doc.filename}</span>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                    {doc.chunk_count} chunks
                  </div>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onDeleteDocument(doc.document_id, doc.filename);
                  }}
                  style={{
                    background: 'none',
                    border: 'none',
                    color: 'var(--text-muted)',
                    cursor: 'pointer',
                    padding: '0.2rem'
                  }}
                  title="Delete Document"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))
          )}
        </div>
      )}
    </aside>
  );
};
