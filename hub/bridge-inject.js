/**
 * AILEX Bridge — Browser-side script
 *
 * Paste this in the chatgpt.com Console (F12).
 * It connects to the AILEX Hub via WebSocket and relays
 * ChatGPT API calls from the browser's origin (bypasses Cloudflare).
 *
 * How it works:
 * 1. Connects to ws://localhost:__PORT__/ws
 * 2. Hub sends commands (image generation, chat)
 * 3. This script calls fetch() to chatgpt.com/backend-api/* from chatgpt.com origin
 * 4. Results are sent back to Hub via WebSocket
 */

(function() {
  'use strict';

  if (window.__ailexBridge) {
    console.log('[bridge] Already running. Reconnecting...');
    window.__ailexBridge.ws.close();
  }

  const WS_URL = 'ws://localhost:__PORT__/ws';
  const API_BASE = 'https://chatgpt.com/backend-api';
  let ws;
  let reconnectTimer;

  function connect() {
    console.log('[bridge] Connecting to', WS_URL);
    ws = new WebSocket(WS_URL);

    ws.onopen = () => {
      console.log('[bridge] Connected to AILEX Hub');
      ws.send(JSON.stringify({ type: 'ready', ua: navigator.userAgent }));
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
    };

    ws.onmessage = async (event) => {
      let cmd;
      try { cmd = JSON.parse(event.data); } catch { return; }

      console.log('[bridge] Command:', cmd.type, cmd.requestId);

      try {
        if (cmd.type === 'image') {
          await handleImage(cmd);
        } else if (cmd.type === 'chat') {
          await handleChat(cmd);
        }
      } catch (err) {
        send({ type: 'error', requestId: cmd.requestId, error: err.message });
      }
    };

    ws.onclose = () => {
      console.log('[bridge] Disconnected. Reconnecting in 3s...');
      reconnectTimer = setTimeout(connect, 3000);
    };

    ws.onerror = (e) => {
      console.error('[bridge] WebSocket error');
    };

    window.__ailexBridge = { ws };
  }

  function send(data) {
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(data));
    }
  }

  // ── Get access token ────────────────────────────────
  async function getAccessToken() {
    // Try to get from ChatGPT's internal state
    if (window.__NEXT_DATA__?.props?.pageProps?.accessToken) {
      return window.__NEXT_DATA__.props.pageProps.accessToken;
    }

    // Try the session endpoint
    try {
      const r = await fetch(`${API_BASE}/api/auth/session`, { credentials: 'include' });
      const d = await r.json();
      if (d.accessToken) return d.accessToken;
    } catch {}

    // Try to find in page scripts or meta
    const scripts = document.querySelectorAll('script');
    for (const s of scripts) {
      const text = s.textContent || '';
      const m = text.match(/"accessToken":"([^"]+)"/);
      if (m) return m[1];
    }

    throw new Error('Could not get access token. Make sure you are logged into ChatGPT.');
  }

  // ── Image generation ────────────────────────────────
  async function handleImage(cmd) {
    const token = await getAccessToken();

    // Start a conversation with the image prompt
    const msgId = crypto.randomUUID();
    const convId = crypto.randomUUID();

    const body = {
      action: 'next',
      messages: [{
        id: msgId,
        author: { role: 'user' },
        content: { content_type: 'text', parts: [cmd.prompt] },
      }],
      model: 'auto',
      timezone_offset_min: 0,
      suggestions_mode: 'auto',
      history_and_training_disabled: false,
      conversation_mode: { kind: 'primary_assistant' },
      force_paragen: false,
      force_paragen_model_slug: '',
      force_nulligen: false,
      force_rate_limit: false,
      reset_rate_limits: false,
      websocket_request_id: crypto.randomUUID(),
      system_hints: [],
      supported_encodings: ['v1'],
      conversation_origin: null,
    };

    const resp = await fetch(`${API_BASE}/conversation`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
      },
      credentials: 'include',
      body: JSON.stringify(body),
    });

    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(`ChatGPT API error ${resp.status}: ${text.substring(0, 200)}`);
    }

    // Parse SSE stream
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let images = [];
    let conversationId = null;

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const jsonStr = line.slice(6).trim();
        if (jsonStr === '[DONE]') continue;

        try {
          const data = JSON.parse(jsonStr);
          const msg = data?.message;
          if (!msg) continue;
          if (data.conversation_id) conversationId = data.conversation_id;

          const content = msg.content;
          if (!content) continue;

          // Image assets in multimodal response
          if (content.content_type === 'multimodal_text') {
            for (const part of content.parts || []) {
              if (part?.content_type === 'image_asset' && part?.asset_pointer) {
                // Convert asset pointer to download URL
                const pointer = part.asset_pointer;
                const fileId = pointer.replace('file-service://file/', '');
                const imgUrl = `${API_BASE}/files/${fileId}/download`;
                images.push(imgUrl);
              }
            }
          }

          // Also check for image URLs in metadata
          if (msg.metadata?.attachments) {
            for (const att of msg.metadata.attachments) {
              if (att?.url) images.push(att.url);
            }
          }
        } catch {}
      }
    }

    // If we got image URLs, download them as base64
    const imageResults = [];
    for (const url of images) {
      try {
        const imgResp = await fetch(url, {
          headers: { 'Authorization': `Bearer ${token}` },
          credentials: 'include',
        });
        if (imgResp.ok) {
          const blob = await imgResp.blob();
          const b64 = await blobToBase64(blob);
          imageResults.push({ url, b64, mime: blob.type });
        }
      } catch (e) {
        console.error('[bridge] Failed to download image:', e);
        imageResults.push({ url });
      }
    }

    send({
      type: 'response',
      requestId: cmd.requestId,
      images: imageResults,
      imageUrl: imageResults[0]?.url || '',
      conversationId,
    });
  }

  // ── Chat completion ─────────────────────────────────
  async function handleChat(cmd) {
    const token = await getAccessToken();
    const msgId = crypto.randomUUID();

    // Convert OpenAI messages format to ChatGPT format
    const lastMsg = cmd.messages[cmd.messages.length - 1];

    const body = {
      action: 'next',
      messages: [{
        id: msgId,
        author: { role: 'user' },
        content: { content_type: 'text', parts: [lastMsg.content] },
      }],
      model: cmd.model || 'auto',
      timezone_offset_min: 0,
      suggestions_mode: 'auto',
      history_and_training_disabled: false,
      conversation_mode: { kind: 'primary_assistant' },
      force_paragen: false,
      force_paragen_model_slug: '',
      force_nulligen: false,
      force_rate_limit: false,
      reset_rate_limits: false,
      websocket_request_id: crypto.randomUUID(),
      system_hints: [],
      supported_encodings: ['v1'],
      conversation_origin: null,
    };

    const resp = await fetch(`${API_BASE}/conversation`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
      },
      credentials: 'include',
      body: JSON.stringify(body),
    });

    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(`ChatGPT API error ${resp.status}: ${text.substring(0, 200)}`);
    }

    // Parse SSE — accumulate text
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let text = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const jsonStr = line.slice(6).trim();
        if (jsonStr === '[DONE]') continue;

        try {
          const data = JSON.parse(jsonStr);
          const msg = data?.message;
          if (!msg) continue;

          const content = msg.content;
          if (!content) continue;

          // Text parts
          if (content.content_type === 'text' && content.parts) {
            text = content.parts.join('\n');
          }
        } catch {}
      }
    }

    send({
      type: 'response',
      requestId: cmd.requestId,
      content: text,
      model: cmd.model,
    });
  }

  // ── Helpers ─────────────────────────────────────────

  function blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onloadend = () => {
        const b64 = reader.result.split(',')[1];
        resolve(b64);
      };
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }

  // ── Start ───────────────────────────────────────────
  connect();
  console.log('[bridge] AILEX Bridge injected. Waiting for commands from Hub.');
})();
