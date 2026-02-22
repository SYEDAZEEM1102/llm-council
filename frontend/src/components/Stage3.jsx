import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import './Stage3.css';

export default function Stage3({ synthesis, loading }) {
  if (!synthesis && !loading) {
    return <div className="stage-placeholder">Waiting for Stage 3 to begin...</div>;
  }

  return (
    <div className="stage3 fade-in">
      <div className="stage-header">
        <h3>👑 Chairman's Synthesis</h3>
        <span className="stage-desc">Final synthesized answer incorporating all opinions and reviews</span>
      </div>
      {loading && !synthesis && (
        <div className="s3-loading">
          <div className="spinner" />
          <span>Chairman is synthesizing...</span>
        </div>
      )}
      {synthesis && (
        <div className="s3-card fade-in">
          <div className="s3-card-header">
            <span className="chairman-badge">👑 Chairman</span>
            <span className="chairman-model">{synthesis.model || 'Synthesizer'}</span>
          </div>
          <div className="s3-card-body markdown-body">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{synthesis.content || synthesis.synthesis || ''}</ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  );
}
