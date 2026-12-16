// One chat-completions call to an OpenAI-compatible endpoint. Provider order:
//   LLM_API_KEY (+ LLM_BASE_URL)  any OpenAI-compatible API
//   GEMINI_API_KEY                Google AI Studio key (free tier, no card)
//   AI_GATEWAY_API_KEY / OIDC     Vercel AI Gateway (default on Vercel)

export function llmConfig(req) {
  let model = process.env.AI_MODEL || 'google/gemini-2.5-flash';
  // 1) Any OpenAI-compatible API you point at explicitly
  if (process.env.LLM_API_KEY) {
    const base = (process.env.LLM_BASE_URL || 'https://api.openai.com/v1').replace(/\/$/, '');
    return { base, key: process.env.LLM_API_KEY, model, provider: 'custom', mock: process.env.MOCK_LLM === '1' };
  }
  // 2) A free Google AI Studio key: Gemini's OpenAI-compatible endpoint
  if (process.env.GEMINI_API_KEY) {
    return { base: 'https://generativelanguage.googleapis.com/v1beta/openai', key: process.env.GEMINI_API_KEY, model: model.replace(/^google\//, ''), provider: 'Google Gemini API', mock: process.env.MOCK_LLM === '1' };
  }
  // 3) Vercel AI Gateway: API key, or the deployment's OIDC token
  const oidc = req && req.headers ? req.headers['x-vercel-oidc-token'] : undefined;
  const key = process.env.AI_GATEWAY_API_KEY || oidc || process.env.VERCEL_OIDC_TOKEN || '';
  return { base: 'https://ai-gateway.vercel.sh/v1', key, model, provider: 'Vercel AI Gateway', mock: process.env.MOCK_LLM === '1' };
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RETRYABLE = new Set([429, 500, 502, 503, 504]);

function fallbacks(c) {
  const env = (process.env.AI_FALLBACK_MODELS || '').split(',').map((x) => x.trim()).filter(Boolean);
  if (env.length) return env;
  if (c.provider === 'Google Gemini API') return ['gemini-3.5-flash', 'gemini-3.1-flash-lite'];
  if (c.provider === 'Vercel AI Gateway') return ['google/gemini-2.5-flash-lite'];
  return [];
}

// One upstream call, cut off after `ms` so a slow model can't use up the whole function time.
async function callModel(c, model, payload, ms) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), ms);
  let r, text;
  try {
    r = await fetch(`${c.base}/chat/completions`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${c.key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...payload, model }),
      signal: ctl.signal,
    });
    text = await r.text();
  } catch (e) {
    const timedOut = e && e.name === 'AbortError';
    return { ok: false, status: timedOut ? 504 : 502, j: { error: { message: timedOut ? `model ${model} took longer than ${Math.round(ms / 1000)}s` : String(e && e.message || e) } }, text: '' };
  } finally { clearTimeout(timer); }
  let j = {};
  try { j = JSON.parse(text); } catch { /* not json */ }
  if (Array.isArray(j)) j = j[0] || {};
  return { ok: r.ok, status: r.status, j, text };
}

export async function chatCompletion(req, { system, messages, tools }) {
  const c = llmConfig(req);
  if (c.mock) return mockCompletion(messages);
  if (!c.key) throw Object.assign(new Error('not_configured'), { status: 503 });

  const payload = {
    messages: [{ role: 'system', content: system }, ...messages],
    tools: tools.map((t) => ({ type: 'function', function: { name: t.name, description: t.description, parameters: t.parameters } })),
    tool_choice: 'auto',
    temperature: 0.2,
    max_tokens: 2000,
    stream: false,
  };
  // Gemini 3.x thinks by default; low effort keeps a tool round to a few seconds.
  const effort = process.env.AI_REASONING_EFFORT || (c.provider === 'Google Gemini API' ? 'low' : '');
  if (effort && effort !== 'off') payload.reasoning_effort = effort;
  const started = Date.now();
  const BUDGET = Number(process.env.AI_TIME_BUDGET_MS) || 100000; // function limit is 120s (vercel.json)
  // Try the main model (with short backoff), then fallbacks when the provider is busy.
  const plan = [c.model, c.model, ...fallbacks(c).filter((m) => m !== c.model)];
  let last = null;
  for (let i = 0; i < plan.length; i++) {
    if (i > 0) await sleep(i === 1 ? 1200 : 400);
    const left = BUDGET - (Date.now() - started);
    if (left < 8000) break;
    // A stalled call rarely recovers: cap it at 25s, and after a timeout skip straight to the next different model.
    if (i > 0 && last && last.status === 504 && plan[i] === plan[i - 1]) continue;
    let out = await callModel(c, plan[i], payload, Math.min(Number(process.env.AI_CALL_TIMEOUT_MS) || 25000, left));
    // Some OpenAI-compatible endpoints reject reasoning_effort; retry the same model without it.
    if (!out.ok && out.status === 400 && payload.reasoning_effort && /reasoning/i.test(out.text)) { delete payload.reasoning_effort; out = await callModel(c, plan[i], payload, Math.min(45000, BUDGET - (Date.now() - started))); }
    if (out.ok) {
      const message = out.j.choices && out.j.choices[0] && out.j.choices[0].message;
      if (!message) throw Object.assign(new Error('No message in model response'), { status: 502, code: 'model_error' });
      return { message, model: out.j.model || plan[i], usage: out.j.usage };
    }
    last = out;
    if (!RETRYABLE.has(out.status)) break;
  }
  if (!last) throw Object.assign(new Error('The model did not answer in time'), { status: 504, code: 'upstream_timeout' });
  const err = last.j.error || {};
  const msg = err.message || (typeof err === 'string' ? err : '') || last.text.slice(0, 300);
  if (last.status === 504) throw Object.assign(new Error(String(msg)), { status: 504, code: 'upstream_timeout' });
  const busy = RETRYABLE.has(last.status);
  throw Object.assign(new Error(String(msg)), { status: busy ? 503 : 502, code: busy ? 'model_busy' : 'model_error' });
}

// Scripted model for local testing (MOCK_LLM=1): calls two tools, then answers from their results.
function mockCompletion(messages) {
  const last = messages[messages.length - 1] || {};
  const tools = messages.filter((m) => m.role === 'tool');
  if (last.role === 'user') {
    return { model: 'mock', message: { role: 'assistant', content: null, tool_calls: [
      { id: 'call_1', type: 'function', function: { name: 'query_records', arguments: JSON.stringify({ table: 'opportunities', filters: [{ field: 'stale', op: '=', value: 'true' }], group_by: 'owner' }) } },
    ] } };
  }
  if (tools.length === 1) {
    return { model: 'mock', message: { role: 'assistant', content: null, tool_calls: [
      { id: 'call_2', type: 'function', function: { name: 'propose_task', arguments: JSON.stringify({ title: 'Follow up on stale deals', owner: 'Riya Kapoor', due: '2025-04-22', priority: 'high', reason: 'Mock test of the task draft flow' }) } },
    ] } };
  }
  let groups = [];
  try { groups = JSON.parse(tools[0].content).groups || []; } catch { /* ignore */ }
  return { model: 'mock', message: { role: 'assistant', content: `Mock answer. Stale deals by owner: ${groups.map((g) => `${g.owner} ${g.rows}`).join(', ')}. I drafted a follow-up task for you to confirm.` } };
}
