import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import './Stage2.css';

const REVIEWER_COLORS = ['#6c63ff', '#00d2d3', '#ff9f43', '#54a0ff', '#5f27cd', '#01a3a4', '#f368e0', '#e94560'];

export default function Stage2({ reviews, loading }) {
  const [collapsed, setCollapsed] = useState({});

  if (!reviews.length && !loading) {
    return <div className="stage-placeholder">Waiting for Stage 2 to begin...</div>;
  }

  return (
    <div className="stage2 fade-in">
      <div className="stage-header">
        <h3>🔍 Anonymized Peer Review</h3>
        <span className="stage-desc">Each model reviews all Stage 1 responses (anonymized as Model A, B, C...)</span>
      </div>
      <div className="stage2-grid">
        {reviews.map((r, i) => (
          <div key={r.model} className="s2-card fade-in" style={{ '--reviewer-color': REVIEWER_COLORS[i % REVIEWER_COLORS.length] }}>
            <div className="s2-card-header" onClick={() => setCollapsed(c => ({ ...c, [r.model]: !c[r.model] }))}>
              <span className="reviewer-badge">R{i + 1}</span>
              <span className="model-name">{r.model}</span>
              <span className="collapse-icon">{collapsed[r.model] ? '▸' : '▾'}</span>
            </div>
            {!collapsed[r.model] && (
              <div className="s2-card-body markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{r.content || r.review || ''}</ReactMarkdown>
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="s2-card s2-loading">
            <div className="spinner" />
            <span>Reviewing responses...</span>
          </div>
        )}
      </div>
    </div>
  );
}
