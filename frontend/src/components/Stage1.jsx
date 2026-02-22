import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import './Stage1.css';

const MODEL_COLORS = ['#e94560', '#6c63ff', '#00d2d3', '#ff9f43', '#54a0ff', '#5f27cd', '#01a3a4', '#f368e0'];

export default function Stage1({ responses, loading }) {
  const [collapsed, setCollapsed] = useState({});

  if (!responses.length && !loading) {
    return <div className="stage-placeholder">Waiting for Stage 1 to begin...</div>;
  }

  return (
    <div className="stage1 fade-in">
      <div className="stage-header">
        <h3>🧠 Independent Opinions</h3>
        <span className="stage-desc">Each model answers independently, without seeing other responses</span>
      </div>
      <div className="stage1-grid">
        {responses.map((r, i) => (
          <div key={r.model} className="s1-card fade-in" style={{ '--model-color': MODEL_COLORS[i % MODEL_COLORS.length] }}>
            <div className="s1-card-header" onClick={() => setCollapsed(c => ({ ...c, [r.model]: !c[r.model] }))}>
              <span className="model-dot" />
              <span className="model-name">{r.model}</span>
              <span className="collapse-icon">{collapsed[r.model] ? '▸' : '▾'}</span>
            </div>
            {!collapsed[r.model] && (
              <div className="s1-card-body markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{r.content || r.response || ''}</ReactMarkdown>
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="s1-card s1-loading">
            <div className="spinner" />
            <span>Models are thinking...</span>
          </div>
        )}
      </div>
    </div>
  );
}
