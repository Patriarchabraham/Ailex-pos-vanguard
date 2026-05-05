# Arquitectura Técnica — AILEX-MYTHOS

## Visão geral

AILEX-MYTHOS combina três conceitos de ML/AI numa pipeline coerente:

1. **ACT (Adaptive Computation Time)** — Graves 2016: o sistema decide quando parar de raciocinar
2. **MoE (Mixture of Experts)** — routing dinâmico de agentes por domínio com beam diversity
3. **Constitutional AI** — validação adversarial da síntese final (CHAOS critic)

---

## Pipeline completa

```
Request (texto livre, qualquer idioma)
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  PRELUDE — Detecção de intenção (L1-L4)             │
│                                                     │
│  L1: TF-IDF scoring sobre 15 domínios (PT/EN/IT)   │
│  L2: Sinais implícitos (padrões regex multilíngues) │
│  L3: Spec completion (action + target + context)    │
│  L4: Shannon entropy → score de ambiguidade         │
│                                                     │
│  Output: domain, secondary_domains, ambiguity,      │
│          action, lang, implicit_signals             │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼  (ambiguity ≥ 0.95 + domain=vague → early exit)
┌─────────────────────────────────────────────────────┐
│  RECURRENT CORE — ACT loops                         │
│                                                     │
│  Para cada loop T (1 → max_T):                      │
│                                                     │
│  1. Beam routing (exploration/refinement/precision) │
│     → selecciona N agentes do domain affinity map   │
│                                                     │
│  2. Hierarchical teams (v6):                        │
│     para cada agente:                               │
│       [specialist_1 ║ specialist_2] → asyncio       │
│       lead sintetiza (extended thinking)            │
│     todos os teams em asyncio.gather                │
│                                                     │
│  3. ORION synthesis (extended thinking):            │
│     recebe todos os team outputs                    │
│     resolve conflitos com domain-aware bias         │
│     produz síntese + CONFIDENCE score               │
│                                                     │
│  4. ACT halt decision:                              │
│     p_halt = sigmoid(T, midpoint[domain], steepness)│
│     + quality_bonus + knowledge_bonus               │
│     confidence += remainder × p_halt               │
│     remainder *= (1 - p_halt)                      │
│     se confidence ≥ 0.992 → HALT                   │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│  CONSTITUTIONAL CRITIC — CHAOS (v6)                 │
│                                                     │
│  Avalia síntese ORION contra 5 princípios           │
│  com extended thinking (8k tokens)                  │
│                                                     │
│  CRITICAL/MAJOR → trigger ORION revision            │
│  CRITICAL → cap confidence a 0.85                   │
│  revision → boost confidence +0.02                  │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│  CODA — Síntese final (L5-L8)                       │
│                                                     │
│  - Status: validated / partial / low_confidence     │
│  - Digital Twin risks                               │
│  - Validation passes por domínio                    │
│  - WER estimate: f(confidence, avg_quality)         │
└─────────────────────────────────────────────────────┘
```

---

## ACT — Adaptive Computation Time

Baseado em Graves 2016 com extensões:

```
Para cada loop T:
  p_halt = sigmoid(T, mid[domain], steep[domain])
           + avg_quality × 0.12
           + avg_knowledge_conf × 0.08

  quality_boost = (loop_conf - 0.5) × 0.08
  eff_halt = clamp(p_halt + quality_boost, 0, 0.95)

  confidence += remainder × eff_halt
  remainder  *= (1 - eff_halt)

  HALT se confidence ≥ 0.992 AND T ≥ min_loops
```

A função sigmoid por domínio significa que `bug` (midpoint=2.0) para muito mais cedo que `architecture` (midpoint=7.0) — o sistema não desperdiça loops em problemas simples.

---

## Routing de Agentes — Beam Diversity

```
progress = T / max_T

if progress < 0.33:
    beam = "exploration"  → agentes primários do domínio
elif progress < 0.67:
    beam = "refinement"   → primários + domínios secundários
else:
    beam = "precision"    → inclui agentes em conflito intencional
                            (força tensão criativa no último terço)
```

**Circuit breaker:** agentes com 3+ falhas no mesmo request são excluídos dos loops seguintes.

---

## Hierarquia de Agentes (v6)

```
Request
  │
  ├── Team DEX
  │     ├── DEX-IMPL (parallel)  ──┐
  │     └── DEX-API  (parallel)  ──┤→ DEX lead synthesis
  │                                │   (extended thinking)
  ├── Team QUINN                   │
  │     ├── QUINN-UNIT (parallel) ─┤
  │     └── QUINN-INTEG (parallel)─┤→ QUINN synthesis
  │                                │
  └── Team ARIA                    │
        ├── ARIA-STRUCT (parallel)─┤
        └── ARIA-SCALE  (parallel)─┘→ ARIA synthesis
                                         │
                                         ▼ (asyncio.gather)
                                    ORION synthesis
                                    (extended thinking)
```

**Total de chamadas API por loop:**
- 3 agents × 2 specialists = 6 specialist calls (paralelas)
- 3 lead syntheses (paralelas com specialists)
- 1 ORION synthesis
= **10 chamadas paralelas** por loop vs 4 sequenciais no v5

---

## Prompt Caching

Todos os system prompts são enviados com `cache_control: {"type": "ephemeral"}`.

O cache da Anthropic tem TTL de 5 minutos. Para pedidos dentro da mesma sessão (loops consecutivos), os tokens de sistema são servidos do cache — reduz latência em ~60% e custo em ~90% nos tokens de input cached.

```python
system = [{
    "type": "text",
    "text": AGENT_PERSONA,
    "cache_control": {"type": "ephemeral"},  # cache este bloco
}]
```

---

## Extended Thinking

Domínios de alta complexidade usam extended thinking da Anthropic:

```python
kwargs["thinking"]    = {"type": "enabled", "budget_tokens": budget}
kwargs["temperature"] = 1  # obrigatório com thinking activado
```

O modelo "pensa" internamente antes de responder — os thinking blocks não aparecem no output final mas contribuem para a qualidade da resposta.

**Budget por domínio:**

```python
{
    "architecture": 16_000,
    "security":     14_000,
    "strategy":     12_000,
    "vague":        10_000,
    "data":         10_000,
    "feature":       8_000,
    "performance":   7_000,
    "refactor":      6_000,
    "code":          5_000,
    "bug":           4_000,
}
```

---

## Detecção de Domínio (Prelude)

### TF-IDF Scoring

```
para cada domínio D com keywords K:
  idf_proxy = 1 / log(len(K))
  para cada keyword k em K:
    if k in request:
      tf = len(k.split()) / len(request.split())
      scores[D] += tf × idf_proxy
```

### Ambiguidade (Shannon Entropy)

```
norm = {d: score/total for d, score in scores}
entropy = -sum(p × log(p) for p in norm.values() if p > 0)
ambiguity = entropy / log(len(norm))
```

Ambiguidade alta (>0.5) activa sinais implícitos e routing multi-domínio.

### Routing Multi-domínio

Domínios secundários = domínios com score ≥ 25% do domínio principal.

```python
secondary = [d for d, s in ranked[1:] if s >= top_s * 0.25][:2]
```

Agents dos domínios secundários são injectados na pool de routing.

---

## Detecção de Conflitos

5 pares de conflito conhecidos com penalidades e preferências por domínio:

```python
CONFLICTS = [
    ("DEX",  "ARIA",  0.60),  # implementação vs arquitectura
    ("NOVA", "KAI",   0.80),  # produto vs estratégia
    ("FELIX","QUINN", 0.65),  # deploy speed vs test coverage
    ("UMA",  "DEX",   0.70),  # UX ideal vs custo implementação
    ("DARA", "DEX",   0.72),  # pureza de dados vs conveniência
]
```

Quando dois agentes em conflito estão activos no mesmo loop, o ConflictDetector aplica uma penalidade de peso ao agente menos preferido para o domínio actual.

---

## Qualidade de Loop

```
quality = weighted_avg_confidence - conflict_penalty + flag_bonus

onde:
  weighted_avg_confidence = sum(conf × weight) / sum(weight)
  conflict_penalty = len(conflicts) × 0.06
  flag_bonus = +0.05 por "high_impact", -0.04 por "needs_clarification"
```

A qualidade EMA (Exponential Moving Average, α=0.4) é usada no halt decision:
```
ema_quality = α × quality_loop + (1-α) × ema_quality_anterior
```

---

## Constitutional Critic — CHAOS

CHAOS usa extended thinking (8k tokens) para avaliar 5 princípios:

```
1. Root cause: a síntese aborda a causa raiz ou só os sintomas?
2. Hidden assumptions: existem pressupostos que invalidam em produção?
3. Failure mode: qual o modo de falha mais provável não mencionado?
4. Scope: é over-engineered para o problema real?
5. Senior engineer test: amaldiçoariam quem seguiu este conselho em 6 meses?
```

**Fluxo de revisão:**
```
CHAOS analisa síntese ORION
  │
  ├── severity = NONE/MINOR → aceita síntese, sem revisão
  │
  └── severity = MAJOR/CRITICAL
        │
        ▼
      ORION recebe: síntese original + flaw específico + princípio violado
      ORION revisa com extended thinking
        │
        ▼
      revised_synthesis → output final
      confidence +=  +0.02 (revisão bem-sucedida)
      confidence cap 0.85  (se CRITICAL)
```
