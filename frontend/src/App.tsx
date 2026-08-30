import React, { useState, useEffect } from 'react';
import { ActiveView, DocumentInfo, HealthStatus, RAGSettings, ThemeMode } from './types';
import { fetchDocuments, fetchHealthStatus, deleteDocument } from './services/api';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { ChatInterface } from './components/ChatInterface';
import { DocumentView } from './components/DocumentView';
import { EvaluationView } from './components/EvaluationView';
import { SettingsView } from './components/SettingsView';

export const App: React.FC = () => {
  // Theme state with localStorage persistence (Default: 'dark')
  const [theme, setTheme] = useState<ThemeMode>(() => {
    const saved = localStorage.getItem('intelliretrieve_theme') as ThemeMode;
    return saved || 'dark';
  });

  const [activeView, setActiveView] = useState<ActiveView>('chat');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [health, setHealth] = useState<HealthStatus | null>(null);

  const [settings, setSettings] = useState<RAGSettings>({
    top_k: 5,
    bm25_weight: 0.4,
    vector_weight: 0.6,
    enable_reranking: false,
  });

  // Sync dataset theme attribute to <html> tag
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('intelliretrieve_theme', theme);
  }, [theme]);

  const loadData = async () => {
    try {
      const docs = await fetchDocuments();
      setDocuments(docs);
      const h = await fetchHealthStatus();
      setHealth(h);
    } catch (e) {
      console.error('Error loading backend health & documents:', e);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleToggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  const handleDeleteDocument = async (docId: string, filename: string) => {
    if (!confirm(`Delete '${filename}' from knowledge base?`)) return;
    try {
      await deleteDocument(docId);
      loadData();
    } catch (e) {
      console.error('Error deleting document:', e);
    }
  };

  return (
    <div className="app-layout">
      <Sidebar
        activeView={activeView}
        onSelectView={setActiveView}
        onNewChat={() => setActiveView('chat')}
        documents={documents}
        onDeleteDocument={handleDeleteDocument}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />

      <div className="main-wrapper">
        <Header
          activeView={activeView}
          health={health}
          theme={theme}
          onToggleTheme={handleToggleTheme}
          onToggleMobileMenu={() => setMobileOpen(!mobileOpen)}
        />

        {activeView === 'chat' && <ChatInterface settings={settings} />}
        {activeView === 'documents' && <DocumentView documents={documents} onRefresh={loadData} />}
        {activeView === 'evaluation' && <EvaluationView />}
        {activeView === 'settings' && (
          <SettingsView
            settings={settings}
            onUpdateSettings={setSettings}
            theme={theme}
            onToggleTheme={handleToggleTheme}
            health={health}
          />
        )}
      </div>
    </div>
  );
};

export default App;
