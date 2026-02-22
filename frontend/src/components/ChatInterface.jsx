import { useState } from 'react';
import Stage1 from './Stage1';
import Stage2 from './Stage2';
import Stage3 from './Stage3';
import './ChatInterface.css';

const TABS = ['Stage 1: Independent', 'Stage 2: Peer Review', 'Stage 3: Synthesis'];

export default function ChatInterface({ question, stage, stage1, stage2, stage3, loading, onSubmit }) {
  const [input, setInput] = useState('');
  const [activeTab, setActiveTab] = useState(0);

  // Auto-switch to latest stage
  const displayTab = stage > 0 ? Math.min(activeTab, stage - 1) : activeTab;
  if (stage > 0 && activeTab < stage - 1 && stage > (activeTab + 1)) {
    // let user stay on their tab
  }

  const handleSend = () => {
    if (!input.trim()) return;
    onSubmit(input.trim());
    setInput('');
    setActiveTab(0);
  };

  const hasContent = question || stage > 0;

  return (
    <div className="chat-interface">
      {hasContent ? (
        <>
          <div className="question-bar">
            <div className="question-label">Question</div>
            <div className="question-text">{question}</div>
          </div>

          <div className="stage-tabs">
            {TABS.map((t, i) => (
              <button
                key={i}
                className={`stage-tab ${activeTab === i ? 'active' : ''} ${i < stage ? 'completed' : ''} ${i === stage - 1 && loading ? 'in-progress' : ''}`}
                onClick={() => setActiveTab(i)}
              >
                <span className="tab-indicator">
                  {i < stage - 1 || (i === stage - 1 && !loading) ? '✓' :
                   i === stage - 1 && loading ? <span className="dot-pulse" /> : (i + 1)}
                </span>
                {t}
              </button>
            ))}
          </div>

          <div className="stage-content">
            {activeTab === 0 && <Stage1 responses={stage1} loading={loading && stage <= 1} />}
            {activeTab === 1 && <Stage2 reviews={stage2} loading={loading && stage <= 2} />}
            {activeTab === 2 && <Stage3 synthesis={stage3} loading={loading && stage <= 3} />}
          </div>
        </>
      ) : (
        <div className="empty-state">
          <div className="empty-icon">⚖️</div>
          <h2>LLM Council</h2>
          <p>Ask a question and watch multiple AI models deliberate, review, and synthesize an answer.</p>
        </div>
      )}

      <div className="input-bar">
        <input
          type="text"
          className="input-field"
          placeholder="Ask the council a question..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSend()}
          disabled={loading}
        />
        <button className="send-btn" onClick={handleSend} disabled={loading || !input.trim()}>
          {loading ? <span className="dot-pulse" /> : '→'}
        </button>
      </div>
    </div>
  );
}
