"""
AILEX Web — app.py
Minimal FastAPI web interface for AILEX Pilot.
No npm/build step required. Single HTML file served from Python.
"""
from __future__ import annotations

import os, sys, json, time
from typing import Optional

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import HTMLResponse, JSONResponse
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel
    FASTAPI_OK = True
except ImportError:
    FASTAPI_OK = False
    print("Install: pip install fastapi uvicorn")

if FASTAPI_OK:
    app = FastAPI(title="AILEX Pilot", version="1.0.0")
    app.add_middleware(CORSMiddleware, allow_origins=["*"],
                       allow_methods=["*"], allow_headers=["*"])

    _pilot = None
    def get_pilot():
        global _pilot
        if _pilot is None:
            from ailex_pilot.pipeline import PilotPipeline
            _pilot = PilotPipeline(
                project_dir=os.getenv("AILEX_PROJECT_DIR", "."),
                session_budget=float(os.getenv("AILEX_SESSION_BUDGET", "10")),
            )
        return _pilot

    class AskRequest(BaseModel):
        request:  str
        domain:   Optional[str] = None
        session:  Optional[str] = None
        run_code: bool = False
        fmt:      str = "concise"

    @app.get("/", response_class=HTMLResponse)
    async def index():
        return HTMLResponse(UI_HTML)

    @app.post("/api/ask")
    async def ask(body: AskRequest):
        pilot = get_pilot()
        try:
            result = pilot.process(
                body.request, domain=body.domain,
                run_code=body.run_code, include_context=True, fmt=body.fmt,
            )
            return JSONResponse(result)
        except Exception as e:
            raise HTTPException(500, str(e))

    @app.get("/api/sessions")
    async def sessions():
        pilot = get_pilot()
        return JSONResponse({"sessions": pilot.memory.list_sessions(20)})

    @app.get("/api/cost")
    async def cost():
        pilot = get_pilot()
        return JSONResponse({"report": pilot.cost_report()})

    @app.get("/api/context")
    async def context():
        pilot = get_pilot()
        return JSONResponse({"summary": pilot.project_summary()})

    @app.get("/api/status")
    async def status():
        pilot = get_pilot()
        return JSONResponse({
            "version":  "AILEX Pilot v3",
            "real_api": pilot.real_api,
            "session":  pilot.session.id,
            "project":  pilot.project_dir,
        })

UI_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AILEX Pilot</title>
<style>
:root{--bg:#0a0a14;--surface:#13131f;--border:#1e1e30;--gold:#d4af37;
  --blue:#0066ff;--cyan:#00d4ff;--text:#e2e8f0;--muted:#8a8aa0;
  --red:#e94560;--green:#02e49b;}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:'Inter',system-ui,sans-serif;
  height:100vh;display:flex;flex-direction:column}
header{background:var(--surface);border-bottom:1px solid var(--gold);
  padding:12px 24px;display:flex;align-items:center;gap:16px;flex-shrink:0}
header h1{font-size:1.1rem;font-weight:700;
  background:linear-gradient(135deg,#fff,var(--gold));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent}
.status-dot{width:8px;height:8px;border-radius:50%;background:var(--muted)}
.status-dot.live{background:var(--green);box-shadow:0 0 8px var(--green)}
.badge{font-size:11px;padding:2px 8px;border-radius:99px;
  border:1px solid var(--border);color:var(--muted)}
.main{display:flex;flex:1;overflow:hidden}
.sidebar{width:260px;background:var(--surface);border-right:1px solid var(--border);
  display:flex;flex-direction:column;flex-shrink:0}
.sidebar-section{padding:16px;border-bottom:1px solid var(--border)}
.sidebar-section h3{font-size:11px;text-transform:uppercase;letter-spacing:.1em;
  color:var(--muted);margin-bottom:12px}
.stat-row{display:flex;justify-content:space-between;
  font-size:12px;margin-bottom:6px}
.stat-val{color:var(--gold);font-weight:600}
.sessions-list{flex:1;overflow-y:auto;padding:8px}
.session-item{padding:8px 12px;border-radius:8px;cursor:pointer;
  font-size:12px;color:var(--muted);transition:.15s}
.session-item:hover{background:var(--border);color:var(--text)}
.chat{flex:1;display:flex;flex-direction:column;overflow:hidden}
.messages{flex:1;overflow-y:auto;padding:24px;display:flex;flex-direction:column;gap:16px}
.msg{max-width:800px;width:100%}
.msg.user{align-self:flex-end}
.msg.assistant{align-self:flex-start}
.msg-bubble{padding:12px 16px;border-radius:12px;font-size:14px;line-height:1.6;
  white-space:pre-wrap;word-break:break-word}
.msg.user .msg-bubble{background:var(--blue);color:#fff;border-radius:12px 12px 2px 12px}
.msg.assistant .msg-bubble{background:var(--surface);border:1px solid var(--border);
  border-radius:12px 12px 12px 2px}
.msg-meta{font-size:11px;color:var(--muted);margin-top:4px;padding:0 4px}
.input-area{padding:16px 24px;background:var(--surface);
  border-top:1px solid var(--border);flex-shrink:0}
.input-row{display:flex;gap:8px;align-items:flex-end}
textarea{flex:1;background:var(--bg);border:1px solid var(--border);border-radius:10px;
  padding:10px 14px;color:var(--text);font-family:inherit;font-size:14px;
  resize:none;min-height:44px;max-height:140px;outline:none;transition:.15s}
textarea:focus{border-color:var(--blue)}
button.send{width:44px;height:44px;background:var(--blue);border:none;
  border-radius:10px;cursor:pointer;display:flex;align-items:center;
  justify-content:center;transition:.15s;flex-shrink:0}
button.send:hover{background:#0052cc;transform:scale(1.05)}
button.send svg{width:20px;height:20px;fill:white}
button.send:disabled{background:var(--border);cursor:not-allowed;transform:none}
.toolbar{display:flex;gap:8px;margin-bottom:8px;flex-wrap:wrap}
.tool-btn{padding:4px 10px;border:1px solid var(--border);border-radius:6px;
  background:transparent;color:var(--muted);font-size:12px;cursor:pointer;transition:.15s}
.tool-btn:hover{border-color:var(--gold);color:var(--gold)}
.domain-select{background:var(--bg);border:1px solid var(--border);
  border-radius:6px;padding:4px 8px;color:var(--text);font-size:12px;cursor:pointer}
.thinking{display:flex;gap:4px;align-items:center;color:var(--muted);font-size:13px;padding:8px}
.dot{width:6px;height:6px;border-radius:50%;background:var(--blue);
  animation:bounce .6s infinite alternate}
.dot:nth-child(2){animation-delay:.2s}.dot:nth-child(3){animation-delay:.4s}
@keyframes bounce{to{transform:translateY(-6px);opacity:.3}}
.empty-state{flex:1;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:16px;color:var(--muted)}
.empty-state h2{font-size:1.4rem;color:var(--text)}
.suggestions{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:8px}
.sugg{padding:8px 16px;border:1px solid var(--border);border-radius:8px;
  cursor:pointer;font-size:13px;transition:.15s}
.sugg:hover{border-color:var(--cyan);color:var(--cyan)}
</style>
</head>
<body>
<header>
  <div class="status-dot" id="statusDot"></div>
  <h1>⚡ AILEX Pilot</h1>
  <span class="badge" id="modeBadge">loading…</span>
  <span class="badge" id="sessionBadge"></span>
  <span style="margin-left:auto;font-size:12px;color:var(--muted)" id="costBadge"></span>
</header>
<div class="main">
  <div class="sidebar">
    <div class="sidebar-section">
      <h3>Project</h3>
      <div class="stat-row"><span>Status</span><span class="stat-val" id="apiStatus">—</span></div>
      <div class="stat-row"><span>Session</span><span class="stat-val" id="sessionId">—</span></div>
      <div class="stat-row"><span>Cost</span><span class="stat-val" id="costDisplay">$0.00</span></div>
    </div>
    <div class="sidebar-section">
      <h3>Recent Sessions</h3>
    </div>
    <div class="sessions-list" id="sessionsList"></div>
  </div>
  <div class="chat">
    <div class="messages" id="messages">
      <div class="empty-state" id="emptyState">
        <h2>AILEX Pilot</h2>
        <p>33 agents · 8 neural layers · CHAOS critic</p>
        <div class="suggestions">
          <div class="sugg" onclick="fillInput('fix the broken login')">fix the broken login</div>
          <div class="sugg" onclick="fillInput('add rate limiting to the API')">add rate limiting</div>
          <div class="sugg" onclick="fillInput('redesign auth for HIPAA compliance')">HIPAA redesign</div>
          <div class="sugg" onclick="fillInput('what is the project structure?')">project structure</div>
        </div>
      </div>
    </div>
    <div class="input-area">
      <div class="toolbar">
        <select class="domain-select" id="domainSelect">
          <option value="">auto-detect</option>
          <option value="bug">bug</option>
          <option value="feature">feature</option>
          <option value="architecture">architecture</option>
          <option value="deploy">deploy</option>
          <option value="security">security</option>
          <option value="code">code</option>
        </select>
        <button class="tool-btn" onclick="loadContext()">📁 context</button>
        <button class="tool-btn" onclick="loadCost()">💰 cost</button>
        <button class="tool-btn" onclick="loadSessions()">🕐 sessions</button>
      </div>
      <div class="input-row">
        <textarea id="input" placeholder="Ask AILEX anything…" rows="1"
          onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();send()}"
          oninput="this.style.height='auto';this.style.height=this.scrollHeight+'px'"></textarea>
        <button class="send" id="sendBtn" onclick="send()">
          <svg viewBox="0 0 24 24"><path d="M2 21l21-9L2 3v7l15 2-15 2z"/></svg>
        </button>
      </div>
    </div>
  </div>
</div>
<script>
const BASE = '';
let totalCost = 0;

async function init() {
  try {
    const s = await fetch(BASE+'/api/status').then(r=>r.json());
    document.getElementById('statusDot').className = 'status-dot live';
    document.getElementById('modeBadge').textContent = s.real_api ? 'REAL API' : 'DEMO';
    document.getElementById('sessionBadge').textContent = 'session: '+s.session;
    document.getElementById('apiStatus').textContent = s.real_api ? 'Live' : 'Demo';
    document.getElementById('sessionId').textContent = s.session;
  } catch(e) { document.getElementById('modeBadge').textContent = 'offline'; }
  loadSessions();
}

async function send() {
  const input = document.getElementById('input');
  const text  = input.value.trim();
  if (!text) return;
  const domain = document.getElementById('domainSelect').value;

  document.getElementById('emptyState')?.remove();
  addMessage('user', text);
  input.value = ''; input.style.height = 'auto';
  document.getElementById('sendBtn').disabled = true;

  const thinking = addThinking();
  try {
    const res = await fetch(BASE+'/api/ask', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({request: text, domain: domain||null, fmt:'full'})
    }).then(r=>r.json());

    thinking.remove();
    const report = res.report || res.error || 'No response';
    const meta   = res.domain
      ? `${res.domain} · T=${res.loops_run} · conf=${(res.confidence*100).toFixed(0)}% · $${res.cost_usd?.toFixed(4)||'0'}`
      : '';
    addMessage('assistant', report, meta);
    if (res.cost_usd) {
      totalCost += res.cost_usd;
      document.getElementById('costDisplay').textContent = '$'+totalCost.toFixed(4);
      document.getElementById('costBadge').textContent = '$'+totalCost.toFixed(4);
    }
  } catch(e) {
    thinking.remove();
    addMessage('assistant', 'Error: '+e.message);
  }
  document.getElementById('sendBtn').disabled = false;
}

function addMessage(role, content, meta='') {
  const msgs = document.getElementById('messages');
  const div  = document.createElement('div');
  div.className = 'msg '+role;
  div.innerHTML = `<div class="msg-bubble">${escHtml(content)}</div>`
    + (meta ? `<div class="msg-meta">${meta}</div>` : '');
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
  return div;
}

function addThinking() {
  const msgs = document.getElementById('messages');
  const div  = document.createElement('div');
  div.className = 'msg assistant thinking';
  div.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div><span style="margin-left:6px">AILEX thinking…</span>';
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
  return div;
}

async function loadContext() {
  const res = await fetch(BASE+'/api/context').then(r=>r.json());
  addMessage('assistant', res.summary, 'project context');
}
async function loadCost() {
  const res = await fetch(BASE+'/api/cost').then(r=>r.json());
  addMessage('assistant', res.report, 'cost report');
}
async function loadSessions() {
  const res  = await fetch(BASE+'/api/sessions').then(r=>r.json());
  const list = document.getElementById('sessionsList');
  list.innerHTML = '';
  (res.sessions||[]).slice(0,15).forEach(s => {
    const d = document.createElement('div');
    d.className = 'session-item';
    const date = new Date(s.updated_at*1000).toLocaleDateString();
    d.textContent = `${s.name} · ${date}`;
    list.appendChild(d);
  });
}
function fillInput(t) {
  document.getElementById('input').value=t;
  document.getElementById('input').focus();
  document.getElementById('emptyState')?.remove();
}
function escHtml(t) {
  return t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
init();
</script>
</body></html>"""


def run(host: str = "0.0.0.0", port: int = 8080, reload: bool = False) -> None:
    if not FASTAPI_OK:
        print("Install fastapi and uvicorn: pip install fastapi uvicorn")
        return
    try:
        import uvicorn
        print(f"AILEX Web UI → http://localhost:{port}")
        uvicorn.run("ailex_web.app:app", host=host, port=port, reload=reload)
    except ImportError:
        print("Install uvicorn: pip install uvicorn")


if __name__ == "__main__":
    run()
