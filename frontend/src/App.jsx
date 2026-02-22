import { useState, useEffect, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import ChatInterface from './components/ChatInterface';
import { startCouncil, streamCouncil, getConversations, getConversation, deleteConversation, getModels } from './api';
import './App.css';

export default function App() {
  const [conversations, setConversations] = useState([]);
  const [activeConv, setActiveConv] = useState(null);
  const [stage, setStage] = useState(0);
  const [loading, setLoading] = useState(false);
  const [models, setModels] = useState([]);
  const [stage1, setStage1] = useState([]);
  const [stage2, setStage2] = useState([]);
  const [stage3, setStage3] = useState(null);
  const [question, setQuestion] = useState('');
  const [eventSource, setEventSource] = useState(null);

  useEffect(() => {
    getConversations().then(setConversations).catch(() => {});
    getModels().then(setModels).catch(() => {});
  }, []);

  const resetStages = () => {
    setStage1([]); setStage2([]); setStage3(null); setStage(0); setQuestion('');
  };

  const loadConversation = async (id) => {
    try {
      const conv = await getConversation(id);
      setActiveConv(conv);
      setQuestion(conv.question || '');
      setStage1(conv.stage1 || []);
      setStage2(conv.stage2 || []);
      setStage3(conv.stage3 || null);
      setStage(conv.stage3 ? 3 : conv.stage2?.length ? 2 : conv.stage1?.length ? 1 : 0);
    } catch {}
  };

  const handleDelete = async (id) => {
    try {
      await deleteConversation(id);
      setConversations(c => c.filter(x => x.id !== id));
      if (activeConv?.id === id) { setActiveConv(null); resetStages(); }
    } catch {}
  };

  const handleNewCouncil = () => {
    if (eventSource) { eventSource.close(); setEventSource(null); }
    setActiveConv(null);
    resetStages();
    setLoading(false);
  };

  const handleSubmit = async (q) => {
    if (!q.trim() || loading) return;
    setLoading(true);
    resetStages();
    setQuestion(q);

    try {
      const { id } = await startCouncil(q, models.map(m => m.id || m));
      const es = streamCouncil(id, (event) => {
        switch (event.type) {
          case 'stage1_response':
            setStage(1);
            setStage1(prev => {
              const idx = prev.findIndex(r => r.model === event.model);
              if (idx >= 0) { const n = [...prev]; n[idx] = event; return n; }
              return [...prev, event];
            });
            break;
          case 'stage1_complete':
            setStage(1);
            break;
          case 'stage2_response':
            setStage(2);
            setStage2(prev => {
              const idx = prev.findIndex(r => r.model === event.model);
              if (idx >= 0) { const n = [...prev]; n[idx] = event; return n; }
              return [...prev, event];
            });
            break;
          case 'stage2_complete':
            setStage(2);
            break;
          case 'stage3_response':
            setStage(3);
            setStage3(event);
            break;
          case 'complete':
            setLoading(false);
            setStage(3);
            getConversations().then(setConversations).catch(() => {});
            break;
          case 'error':
            setLoading(false);
            break;
        }
      });
      setEventSource(es);
    } catch {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <Sidebar
        conversations={conversations}
        activeId={activeConv?.id}
        onSelect={loadConversation}
        onDelete={handleDelete}
        onNew={handleNewCouncil}
      />
      <div className="main-content">
        <ChatInterface
          question={question}
          stage={stage}
          stage1={stage1}
          stage2={stage2}
          stage3={stage3}
          loading={loading}
          onSubmit={handleSubmit}
        />
      </div>
    </div>
  );
}
