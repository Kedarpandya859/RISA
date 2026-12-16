// Storage for the team's edits (tasks, deal stage changes, campaign settings, log...).
// Uses a Supabase table through its REST API. With DB_MEMORY=1 (local dev) it keeps
// everything in memory instead.

export const COLS = ['tasks', 'opp_events', 'new_opps', 'qual_events', 'campaign_edits', 'payments', 'settings', 'bet_edits', 'log'];
const TABLE = 'risa_gc_docs';
const ID_RE = /^[A-Za-z0-9_.:-]{1,80}$/;
const MAX_DOC_BYTES = 20000;
const MAX_ROWS = 5000;

const mem = new Map(); // key "col/id" -> {col,id,doc,updated_at}

function cfg() {
  const url = (process.env.SUPABASE_URL || '').replace(/\/$/, '');
  const key = process.env.SUPABASE_KEY || process.env.SUPABASE_ANON_KEY || process.env.SUPABASE_PUBLISHABLE_KEY || '';
  return { url, key, memory: process.env.DB_MEMORY === '1' };
}

export function dbConfigured() {
  const c = cfg();
  return c.memory || Boolean(c.url && c.key);
}

function headers(key, extra = {}) {
  const h = { apikey: key, 'Content-Type': 'application/json', ...extra };
  if (key.startsWith('eyJ')) h.Authorization = `Bearer ${key}`; // legacy JWT anon key
  return h;
}

async function rest(path, init) {
  const { url, key } = cfg();
  const r = await fetch(`${url}/rest/v1/${path}`, { ...init, headers: headers(key, init.headers) });
  if (!r.ok) {
    const t = await r.text().catch(() => '');
    const e = new Error(`supabase ${r.status}: ${t.slice(0, 200)}`);
    e.status = 502;
    throw e;
  }
  return r;
}

export function validate(col, id, doc) {
  if (!COLS.includes(col)) throw Object.assign(new Error('bad_collection'), { status: 400 });
  if (!ID_RE.test(String(id || ''))) throw Object.assign(new Error('bad_id'), { status: 400 });
  if (doc !== undefined) {
    if (!doc || typeof doc !== 'object' || Array.isArray(doc)) throw Object.assign(new Error('bad_doc'), { status: 400 });
    if (JSON.stringify(doc).length > MAX_DOC_BYTES) throw Object.assign(new Error('doc_too_large'), { status: 413 });
  }
}

export async function listDocs() {
  const c = cfg();
  if (c.memory) return [...mem.values()];
  const r = await rest(`${TABLE}?select=col,id,doc,updated_at&order=updated_at.asc&limit=${MAX_ROWS}`, { method: 'GET' });
  return r.json();
}

export async function putDoc(col, id, doc) {
  validate(col, id, doc);
  const row = { col, id, doc, updated_at: new Date().toISOString() };
  const c = cfg();
  if (c.memory) { mem.set(`${col}/${id}`, row); return; }
  await rest(`${TABLE}?on_conflict=col,id`, {
    method: 'POST',
    headers: { Prefer: 'resolution=merge-duplicates,return=minimal' },
    body: JSON.stringify([row]),
  });
}

export async function deleteDoc(col, id) {
  validate(col, id);
  const c = cfg();
  if (c.memory) { mem.delete(`${col}/${id}`); return; }
  await rest(`${TABLE}?col=eq.${encodeURIComponent(col)}&id=eq.${encodeURIComponent(id)}`, { method: 'DELETE', headers: { Prefer: 'return=minimal' } });
}

export async function resetAll() {
  const c = cfg();
  if (c.memory) { mem.clear(); return; }
  await rest(`${TABLE}?col=in.(${COLS.join(',')})`, { method: 'DELETE', headers: { Prefer: 'return=minimal' } });
}
