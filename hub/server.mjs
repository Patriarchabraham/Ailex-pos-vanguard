#!/usr/bin/env node
/**
 * AILEX Hub — Cloudflare Bypass Proxy
 *
 * Architecture: CLI → HTTP API → WebSocket → Browser (chatgpt.com)
 *
 * Endpoints:
 *   GET  /health          — health check
 *   GET  /status          — bridge connection status
 *   GET  /bridge-script   — returns the browser inject script
 *   POST /v1/images/generations  — OpenAI-compatible image generation
 *   POST /v1/chat/completions    — OpenAI-compatible chat
 *   WS   /ws              — WebSocket (bridge connects here)
 */

import { createServer } from 'http';
import { createHash, randomUUID } from 'crypto';
import { readFileSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const PORT = parseInt(process.env.HUB_PORT || '4290', 10);
const TIMEOUT_MS = parseInt(process.env.HUB_TIMEOUT || '180000', 10);

// ── State ────────────────────────────────────────────────
let bridge = null;
const pending = new Map();

// ── Load bridge inject script ────────────────────────────
let bridgeScript = '';
try {
  bridgeScript = readFileSync(join(__dirname, 'bridge-inject.js'), 'utf8');
} catch {
  bridgeScript = '// bridge-inject.js not found';
}

// ── Minimal WebSocket ────────────────────────────────────

function wsAcceptKey(key) {
  return createHash('sha1')
    .update(key + '258EAFA5-E914-47DA-95CA-5AB5AAB1B66E')
    .digest('base64');
}

function sendFrame(socket, opcode, payload) {
  const buf = Buffer.isBuffer(payload) ? payload : Buffer.from(payload, 'utf8');
  const len = buf.length;
  const parts = [];

  parts.push(0x80 | opcode); // FIN=1

  if (len < 126) {
    parts.push(len);
  } else if (len < 65536) {
    parts.push(126, (len >> 8) & 0xFF, len & 0xFF);
  } else {
    parts.push(127);
    for (let i = 7; i >= 0; i--) parts.push((len >> (i * 8)) & 0xFF);
  }

  socket.write(Buffer.concat([Buffer.from(parts), buf]));
}

function decodeFrames(buf) {
  const frames = [];
  let off = 0;

  while (off < buf.length) {
    if (off + 2 > buf.length) break;
    const b1 = buf[off], b2 = buf[off + 1];
    const fin = (b1 >> 7) & 1;
    const opcode = b1 & 0x0F;
    const masked = (b2 >> 7) & 1;
    let plen = b2 & 0x7F;
    let hlen = 2;

    if (plen === 126) { plen = buf.readUInt16BE(off + 2); hlen = 4; }
    else if (plen === 127) { plen = Number(buf.readBigUInt64BE(off + 2)); hlen = 10; }

    const mask = masked ? buf.slice(off + hlen, off + hlen + 4) : null;
    hlen += masked ? 4 : 0;
    if (off + hlen + plen > buf.length) break;

    let payload = buf.slice(off + hlen, off + hlen + plen);
    if (mask) { for (let i = 0; i < payload.length; i++) payload[i] ^= mask[i % 4]; }

    frames.push({ fin, opcode, payload });
    off += hlen + plen;
  }
  return frames;
}

function createWS(socket) {
  const cbs = { msg: [], close: [] };
  let frag = Buffer.alloc(0);

  socket.on('data', (chunk) => {
    for (const f of decodeFrames(chunk)) {
      if (f.opcode === 0x1) {
        if (f.fin) { cbs.msg.forEach(fn => fn(f.payload.toString('utf8'))); }
        else { frag = Buffer.concat([frag, f.payload]); }
      } else if (f.opcode === 0x0) {
        frag = Buffer.concat([frag, f.payload]);
        if (f.fin) { cbs.msg.forEach(fn => fn(frag.toString('utf8'))); frag = Buffer.alloc(0); }
      } else if (f.opcode === 0x8) {
        cbs.close.forEach(fn => fn()); socket.end();
      } else if (f.opcode === 0x9) {
        sendFrame(socket, 0xA, f.payload);
      }
    }
  });

  socket.on('error', () => cbs.close.forEach(fn => fn()));

  return {
    send: (data) => sendFrame(socket, 0x1, data),
    onMsg: (fn) => cbs.msg.push(fn),
    onClose: (fn) => cbs.close.push(fn),
  };
}

// ── HTTP Server ──────────────────────────────────────────

const server = createServer((req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
  if (req.method === 'OPTIONS') { res.writeHead(204); res.end(); return; }

  const url = new URL(req.url, `http://localhost:${PORT}`);
  const p = url.pathname;

  if (p === '/health') return ok(res, { status: 'ok', bridge: !!bridge, pending: pending.size });
  if (p === '/status') return ok(res, { bridge: bridge ? 'connected' : 'disconnected', pending: pending.size });

  if (p === '/bridge-script') {
    res.writeHead(200, { 'Content-Type': 'text/javascript; charset=utf-8' });
    return res.end(bridgeScript.replace(/__PORT__/g, String(PORT)));
  }

  if (p === '/' || p === '/inject') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    return res.end(injectPage());
  }

  if (p === '/v1/images/generations' && req.method === 'POST') return handleImage(req, res);
  if (p === '/v1/chat/completions' && req.method === 'POST') return handleChat(req, res);

  ok(res, 404, { error: 'Not found' });
});

// ── WebSocket upgrade ────────────────────────────────────

server.on('upgrade', (req, socket, head) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  if (url.pathname !== '/ws') { socket.destroy(); return; }

  const key = req.headers['sec-websocket-key'];
  if (!key) { socket.destroy(); return; }

  socket.write(
    'HTTP/1.1 101 Switching Protocols\r\n' +
    'Upgrade: websocket\r\nConnection: Upgrade\r\n' +
    `Sec-WebSocket-Accept: ${wsAcceptKey(key)}\r\n\r\n`
  );

  if (bridge) {
    console.log('[hub] Replacing existing bridge connection');
    bridge.send(JSON.stringify({ type: 'replaced' }));
  }

  bridge = createWS(socket);

  bridge.onMsg((raw) => {
    try {
      const msg = JSON.parse(raw);
      if (msg.requestId && pending.has(msg.requestId)) {
        const entry = pending.get(msg.requestId);
        clearTimeout(entry.timer);
        pending.delete(msg.requestId);
        if (msg.type === 'error') entry.reject(new Error(msg.error || 'Bridge error'));
        else entry.resolve(msg);
      } else if (msg.type === 'ready') {
        console.log(`[hub] Bridge ready — ${msg.ua || 'unknown'}`);
      }
    } catch (e) {
      console.error('[hub] Parse error:', e.message);
    }
  });

  bridge.onClose(() => {
    console.log('[hub] Bridge disconnected');
    bridge = null;
    for (const [id, e] of pending) { clearTimeout(e.timer); e.reject(new Error('Bridge disconnected')); }
    pending.clear();
  });

  console.log('[hub] Bridge connected');
});

// ── Handlers ─────────────────────────────────────────────

async function handleImage(req, res) {
  const parsed = await parseBody(req);
  if (!parsed?.prompt) return ok(res, 400, { error: 'Missing "prompt"' });

  console.log(`[hub] Image: "${parsed.prompt.substring(0, 80)}..."`);
  if (!bridge) return ok(res, 503, { error: 'Bridge not connected. Open chatgpt.com and inject the bridge script.' });

  const requestId = randomUUID();
  try {
    const result = await bridgeRequest(requestId, {
      type: 'image', requestId,
      prompt: parsed.prompt,
      size: parsed.size || '1024x1024',
      n: parsed.n || 1,
    });

    const images = (result.images || []).map(img => ({
      url: typeof img === 'string' ? img : img.url,
      revised_prompt: parsed.prompt,
    }));

    ok(res, {
      created: Math.floor(Date.now() / 1000),
      data: images.length > 0 ? images : [{ url: result.imageUrl || '', revised_prompt: parsed.prompt }],
    });
  } catch (err) {
    ok(res, 500, { error: err.message });
  }
}

async function handleChat(req, res) {
  const parsed = await parseBody(req);
  if (!parsed?.messages?.length) return ok(res, 400, { error: 'Missing "messages"' });
  if (!bridge) return ok(res, 503, { error: 'Bridge not connected' });

  const requestId = randomUUID();
  try {
    const result = await bridgeRequest(requestId, {
      type: 'chat', requestId,
      messages: parsed.messages,
      model: parsed.model || 'auto',
    });

    ok(res, {
      id: requestId, object: 'chat.completion',
      created: Math.floor(Date.now() / 1000),
      model: result.model || 'gpt-4',
      choices: [{
        index: 0,
        message: { role: 'assistant', content: result.content || result.text || '' },
        finish_reason: 'stop',
      }],
      usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 },
    });
  } catch (err) {
    ok(res, 500, { error: err.message });
  }
}

function bridgeRequest(requestId, payload) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => { pending.delete(requestId); reject(new Error('Timeout')); }, TIMEOUT_MS);
    pending.set(requestId, { resolve, reject, timer });
    bridge.send(JSON.stringify(payload));
  });
}

// ── Helpers ──────────────────────────────────────────────

function parseBody(req) {
  return new Promise((resolve) => {
    let body = '';
    req.on('data', c => body += c);
    req.on('end', () => { try { resolve(JSON.parse(body)); } catch { resolve(null); } });
  });
}

function ok(res, statusOrData, maybeData) {
  const status = typeof statusOrData === 'number' ? statusOrData : 200;
  const data = typeof statusOrData === 'number' ? maybeData : statusOrData;
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(data));
}

function injectPage() {
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><title>AILEX Hub</title>
<style>
body{background:#010610;color:#F0E6D3;font-family:monospace;padding:2rem;max-width:800px;margin:0 auto}
h1{color:#C9A84C}h2{color:#E8D48B}
pre{background:#0a1428;border:1px solid rgba(201,168,76,0.2);padding:1rem;overflow-x:auto;border-radius:4px;font-size:0.8rem;white-space:pre-wrap;word-break:break-all}
.step{margin:1.5rem 0;padding:1rem;border-left:2px solid #C9A84C}
button{background:#C9A84C;color:#010610;border:none;padding:0.5rem 1rem;cursor:pointer;border-radius:2px;font-weight:bold;margin-top:0.5rem}
a{color:#E8D48B}
#status{font-weight:bold}
</style></head><body>
<h1>AILEX Hub</h1>
<p>Bridge: <span id="status">...</span></p>
<hr>
<h2>Instruções</h2>
<div class="step">
<h3>1. Abra chatgpt.com no navegador e faça login</h3>
</div>
<div class="step">
<h3>2. Abra o Console (F12) e cole:</h3>
<pre id="code">carregando...</pre>
<button onclick="copy()">Copiar</button>
</div>
<div class="step">
<h3>3. Gere imagens:</h3>
<pre>node ~/.ailex-hub/cli.mjs image "um leão dourado" --out lion.png</pre>
</div>
<script>
fetch('http://localhost:${PORT}/status').then(r=>r.json()).then(d=>{
  document.getElementById('status').textContent=d.bridge==='connected'?'✅ Conectada':'❌ Desconectada';
}).catch(()=>document.getElementById('status').textContent='❌ Hub offline');
fetch('http://localhost:${PORT}/bridge-script').then(r=>r.text()).then(t=>{
  document.getElementById('code').textContent=t;
}).catch(()=>{});
function copy(){navigator.clipboard.writeText(document.getElementById('code').textContent).then(()=>alert('Copiado!'));}
</script></body></html>`;
}

// ── Start ────────────────────────────────────────────────
server.listen(PORT, '127.0.0.1', () => {
  console.log(`\n[hub] ═══ AILEX Hub ═══`);
  console.log(`[hub] HTTP:    http://localhost:${PORT}`);
  console.log(`[hub] WS:      ws://localhost:${PORT}/ws`);
  console.log(`[hub] Images:  POST http://localhost:${PORT}/v1/images/generations`);
  console.log(`[hub] Chat:    POST http://localhost:${PORT}/v1/chat/completions`);
  console.log(`[hub] Inject:  http://localhost:${PORT}/inject`);
  console.log(`[hub] Await bridge...\n`);
});
