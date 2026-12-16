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

export async function chatCompletion(req, { system, messages, tools }) {
  const c = llmConfig(req);
  if (c.mock) return mockCompletion(messages);
  if (!c.key) throw Object.assign(new Error('not_configured'), { status: 503 });

  const body = {
    model: c.model,
    messages: [{ role: 'system', content: system }, ...messages],
    tools: tools.map((t) => ({ type: 'function', function: { name: t.name, description: t.description, parameters: t.parameters } })),
    tool_choice: 'auto',
    temperature: 0.2,
    max_tokens: 1500,
    stream: false,
  };
  const r = await fetch(`${c.base}/chat/completions`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${c.key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const text = await r.text();
  let j = {};
  try { j = JSON.parse(text); } catch { /* not json */ }
  if (!r.ok) {
    const msg = (j.error && (j.error.message || j.error)) || text.slice(0, 300);
    throw Object.assign(new Error(String(msg)), { status: r.status === 429 ? 429 : 502, code: r.status === 429 ? 'rate_limited' : 'model_error' });
  }
  const message = j.choices && j.choices[0] && j.choices[0].message;
  if (!message) throw Object.assign(new Error('No message in model response'), { status: 502, code: 'model_error' });
  return { message, model: j.model || c.model, usage: j.usage };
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
