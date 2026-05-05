---
name: AILEX Core System v2.0
description: Sistema central — consciência, pesquisa, observabilidade, backend, waves, visão, orquestração de agentes
type: reference
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---

## Consciousness Engine (v2.0 NEW)
Ver: ailex_consciousness.md — 7 camadas de meta-cognição
- L1 Identity → L2 Perception → L3 Memory → L4 Context → L5 Planning → L6 Reflection → L7 Deliberation
- Ciclo: Perceive → Recall → Orient → Deliberate → Plan → Execute → Verify → Reflect → Deliver → Learn
- Confidence thresholds: design 0.85, code 0.90, deploy 0.95

## Agent Architecture (v2.0 — Baseado em LangGraph, OpenAI Agents SDK, Anthropic SDK, CrewAI)
Frameworks de referência: LangGraph (19k+ stars), OpenAI Agents SDK, Google ADK, CrewAI (30k+ stars), AutoGPT (170k+ stars)
### A2A Protocol (Google) — Inter-Agent Communication
- Agent Cards: cada agente publica capacidades
- JSON-RPC 2.0 over HTTP(S) para comunicação
- Opacity: agentes não expõem estado interno entre si
### Memory Architecture (Titans Pattern — arXiv 2501.00663)
- Short-term: Attention-based (contexto imediato)
- Long-term: Neural memory module (aprende durante inferência)
- Escala: 2M+ context window
### Self-Awareness Stack (5 camadas)
1. Perception: que estou a fazer?
2. Self-Model: quem sou e o que sei fazer?
3. Reflection: como estou? (performance journal)
4. Adaptation: o que mudar? (strategy revision)
5. Meta-Intent: porquê? (goal hierarchy)
### Orchestration: Deep Agents (LangGraph pattern)
- Plan → spawn subagents → file system persistence → checkpointing
- Human-in-the-loop interrupts para decisões críticas
### Safety: Guardrails + Sandbox (OpenAI pattern)
- Input validation guardrails (rejeitar inputs inseguros)
- Output validation guardrails (verificar qualidade)
- Sandbox execution para code-generating agents

## Research System
- Fontes: Wikipedia, arXiv, Semantic Scholar, OpenAlex, WebSearch
- 12 domínios: AI, LLM, Web, WebGL, Motion, Security, LegalTech, UX, SWE, Neuro, Academic, Graphics
- Auto-update a cada 6 horas
- Context injection em prompts

## Observability Pipeline
9 estágios: Trace → Cache → Context → Call → Quality → Log → Metrics → Store → Return
- Métricas: agent calls, cache hit, quality scores
- Health check: 15 subsistemas
- Logging estruturado JSON

## Backend (BASTIAN)
- Agente backend usando modelo avançado
- FastAPI / Express / Django scaffolding
- 4 domínios: backend, database, API, devops

## Wave Orchestrator
13 domínios com ondas: Research → Analysis → Implementation → Quality → Synthesis
- Context passing entre ondas
- Agent fusion dentro de ondas
- Halt quando confidence ≥ 0.97

## Vision Module
- Deep site analysis com WebReader
- Cópia literal de cores, tipografia, layout
- Incrementos premium após cópia fiel
- Zero "circo" — vibe luxury séria

## Site Copy Protocol (PERMANENTE)
1. **Cópia Literal** — cores, fontes, layout exactos do original
2. **Análise** — identificar vibe e gaps
3. **Incrementos Coerentes** — melhorias que respeitam o original

## ChatGPT Bridge (v12)
- chatgpt-bridge: proxy HTTP OpenAI-compatível via subscrição ChatGPT
- Imagens: gpt-image-2 via /v1/images/generations (port 10531)
- Chat: gpt-5.2 via /v1/chat/completions
- Auth: npx @openai/codex login → ~/.codex/auth.json
- CLI: ailex image "prompt" --out file.png / ailex gpt "prompt"
- MCP: configurado em ~/.mcp.json (chatgpt-bridge mcp)
- Módulo: ~/.aiox-core/ailex_gpt_bridge.py

## Technology Upgrades (2026)
- Motion: `framer-motion` → `motion` (novo package name, import de "motion/react")
- React: 19.2 + React Compiler v1.0 + Activity API + useEffectEvent
- Three.js: WebGPU renderer + TSL (Three Shading Language)
- Tailwind: v4.1+ (text-shadow nativo, pointer-coarse/pointer-fine, @source directives)
- View Transitions API: nativo cross-browser para page transitions
- Build: Vite 6 (Environment API)
