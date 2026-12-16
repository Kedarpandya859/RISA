// GET  /api/chat -> { configured, model }
// POST /api/chat { system, messages, tools } -> { message }   (one model round)
// The browser runs the tool loop: when the model asks for a tool, the page runs it on
// its own data engine and sends the result back in the next round. The API key never
// leaves the server.
import { chatCompletion, llmConfig } from './_lib/llm.js';

export const config = { maxDuration: 120 };

const MAX_CHARS = 400000;
const MAX_MESSAGES = 60;
const WINDOW_MS = 10 * 60 * 1000;
const MAX_CALLS = 80; // model rounds per IP per 10 minutes (per server instance)
const hits = new Map();

function limited(ip) {
  const now = Date.now();
  const arr = (hits.get(ip) || []).filter((t) => now - t < WINDOW_MS);
  arr.push(now);
  hits.set(ip, arr);
  return arr.length > MAX_CALLS;
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method === 'GET') {
    const c = llmConfig(req);
    return res.status(200).json({ configured: Boolean(c.key) || c.mock, model: c.mock ? 'mock' : c.model, provider: c.mock ? 'mock' : c.provider });
  }
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'GET, POST');
    return res.status(405).json({ error: 'method_not_allowed' });
  }
  const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'local';
  if (limited(ip)) return res.status(429).json({ error: 'rate_limited' });

  let b = req.body || {};
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch { b = {}; } }
  const { system, messages, tools } = b;
  if (typeof system !== 'string' || !Array.isArray(messages) || !Array.isArray(tools)) return res.status(400).json({ error: 'bad_request' });
  if (messages.length > MAX_MESSAGES || JSON.stringify(b).length > MAX_CHARS) return res.status(413).json({ error: 'too_large' });
  const okRoles = new Set(['user', 'assistant', 'tool']);
  if (!messages.every((m) => m && okRoles.has(m.role))) return res.status(400).json({ error: 'bad_messages' });
  if (tools.length > 12 || !tools.every((t) => t && typeof t.name === 'string' && t.parameters)) return res.status(400).json({ error: 'bad_tools' });

  try {
    const out = await chatCompletion(req, { system, messages, tools });
    return res.status(200).json(out);
  } catch (e) {
    console.error('chat error', e.message);
    return res.status(e.status || 500).json({ error: e.code || e.message || 'server_error', message: String(e.message || '').slice(0, 300) });
  }
}
