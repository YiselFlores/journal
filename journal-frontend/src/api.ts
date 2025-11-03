// Force direct calls to the backend (env can override)
const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000';

export type GenerateRequest = {
  mood: string; context?: string; vibe?: string; temperature?: number;
};

function readable(res: Response) {
  return res.text().then(t => { try { return JSON.parse(t) } catch { return t } });
}

export async function generateEntry(payload: GenerateRequest) {
  const url = `${API_BASE}/generate?t=${Date.now()}`;
  console.log('[api] url =', url);
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
    body: JSON.stringify(payload),
    cache: 'no-store'
  });
  console.log('[api] X-Model-Used:', res.headers.get('x-model-used'));
  if (!res.ok) {
    const body = await readable(res);
    throw new Error(`HTTP ${res.status}: ${JSON.stringify(body)}`);
  }
  return res.json();
}

export async function health() {
  const res = await fetch(`${API_BASE}/health`, { cache: 'no-store', headers: { 'Cache-Control': 'no-store' } });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
