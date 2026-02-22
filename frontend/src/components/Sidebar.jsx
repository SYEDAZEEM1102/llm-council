import './Sidebar.css';

export default function Sidebar({ conversations, activeId, onSelect, onDelete, onNew }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h1 className="sidebar-title">⚖️ LLM Council</h1>
        <button className="new-btn" onClick={onNew}>+ New Council</button>
      </div>
      <div className="sidebar-list">
        {conversations.map(c => (
          <div
            key={c.id}
            className={`sidebar-item ${c.id === activeId ? 'active' : ''}`}
            onClick={() => onSelect(c.id)}
          >
            <span className="sidebar-item-text">
              {(c.question || c.title || 'Untitled').slice(0, 60)}
            </span>
            <button
              className="delete-btn"
              onClick={(e) => { e.stopPropagation(); onDelete(c.id); }}
              title="Delete"
            >×</button>
          </div>
        ))}
        {conversations.length === 0 && (
          <div className="sidebar-empty">No conversations yet</div>
        )}
      </div>
    </aside>
  );
}
