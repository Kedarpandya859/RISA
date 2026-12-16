// GET  /api/state            -> { docs: [{col, id, doc, updated_at}] }
// POST /api/state {op:'put', col, id, doc} | {op:'del', col, id} | {op:'reset'}
import { dbConfigured, listDocs, putDoc, deleteDoc, resetAll } from './_lib/db.js';

export const config = { maxDuration: 15 };

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (!dbConfigured()) return res.status(503).json({ error: 'db_not_configured' });
  try {
    if (req.method === 'GET') {
      const docs = await listDocs();
      return res.status(200).json({ docs });
    }
    if (req.method === 'POST') {
      const b = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
      if (b.op === 'put') await putDoc(b.col, b.id, b.doc);
      else if (b.op === 'del') await deleteDoc(b.col, b.id);
      else if (b.op === 'reset') await resetAll();
      else return res.status(400).json({ error: 'bad_op' });
      return res.status(200).json({ ok: true });
    }
    res.setHeader('Allow', 'GET, POST');
    return res.status(405).json({ error: 'method_not_allowed' });
  } catch (e) {
    console.error('state error', e.message);
    return res.status(e.status || 500).json({ error: e.status && e.status < 500 ? e.message : 'db_error' });
  }
}
