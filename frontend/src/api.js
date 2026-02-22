export async function startCouncil(question, models) {
  const res = await fetch('/api/council', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, models }),
  });
  if (!res.ok) throw new Error(`Failed to start council: ${res.status}`);
  return res.json();
}

export function streamCouncil(id, onEvent) {
  const es = new EventSource(`/api/council/${id}/stream`);
  es.onmessage = (e) => {
    try {
      const data = JSON.parse(e.data);
      onEvent(data);
    } catch {}
  };
  es.onerror = () => {
    es.close();
  };
  return es;
}

export async function getConversations() {
  const res = await fetch('/api/conversations');
  if (!res.ok) throw new Error(`Failed: ${res.status}`);
  return res.json();
}

export async function getConversation(id) {
  const res = await fetch(`/api/conversations/${id}`);
  if (!res.ok) throw new Error(`Failed: ${res.status}`);
  return res.json();
}

export async function deleteConversation(id) {
  const res = await fetch(`/api/conversations/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`Failed: ${res.status}`);
  return res.json();
}

export async function getModels() {
  const res = await fetch('/api/models');
  if (!res.ok) throw new Error(`Failed: ${res.status}`);
  return res.json();
}
