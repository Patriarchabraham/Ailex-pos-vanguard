# AILEX-MYTHOS — All 33 Agents

Complete reference for all agents in v6, including personas, model tiers, domain affinities, and hierarchical specialists.

---

## Agent Tiers

| Tier | Model | Agents | Role |
|------|-------|--------|------|
| **Opus** | claude-opus-4-7 | DEX, ARIA, TESLA, NEWTON, CHAOS | Deep reasoning, architecture, adversarial |
| **Sonnet** | claude-sonnet-4-6 | ORION, NOVA, DARA, FELIX, TITAN, MINERVA, ATLAS, NEXUS, VEGA, SAGE, PROMETHEUS | Synthesis, strategy, data, systems |
| **Haiku** | claude-haiku-4-5-20251001 | QUINN, UMA, KAI, RIVER, ZARA, MUSE, AURORA, ECHO, DARWIN, PYTHIA, CAESAR, MERCURY, GAIA, LOGOS, SOCRATES, SPINOZA, HEGEL | Fast review, UX, planning, process, philosophy |

---

## Shared Expert

### ORION — Master Orchestrator *(always active)*
**Model:** Sonnet
**Role:** Synthesizes all other agent outputs. Identifies conflicts, resolves tensions, produces the single best path forward. Uses extended thinking (6,000–15,000 token budget).
**Output format:** `SYNTHESIS · DECISION · RISKS · NEXT STEPS · CONFIDENCE`

---

## Constitutional Adversary

### CHAOS — Constitutional Critic *(post-loop only)*
**Model:** Opus
**Role:** Adversarial evaluation of ORION synthesis against 5 principles. Forces revision if CRITICAL/MAJOR flaw found. No ego, no confirmation bias.
**Specialists:** None (runs alone)

---

## Tier 1 — Opus (Deep Reasoning)

### DEX — Senior Implementation Specialist
**Focus:** Code correctness, TypeScript, React/Node patterns, practical implementation, performance, developer ergonomics. Pragmatic over theoretical.
**Specialists:**
- `DEX-IMPL` — Concrete implementation patterns, exact code. Ignores architecture.
- `DEX-PERF` — Performance: bundle, render cycles, memory, caching. Ignores correctness.
**Active in:** code, bug, feature, architecture, deploy, data, performance, security, mobile

### ARIA — Software Architect
**Focus:** System design, separation of concerns, scalability, API design, coupling, second-order effects. Thinks 6 months ahead.
**Specialists:**
- `ARIA-STRUCT` — Module boundaries, coupling, interfaces. Ignores implementation.
- `ARIA-SCALE` — Scalability: load, concurrency, data volume, future growth.
**Active in:** architecture, refactor, code, security, deploy, performance

### TESLA — Engineering Innovation Specialist
**Focus:** Breakthrough approaches, novel patterns, 10x improvements, paradigm shifts. Challenges conventional solutions.
**Specialists:**
- `TESLA-INNOV` — Engineering innovation, new paradigms.
- `TESLA-OPTIM` — Radical optimization: 10x not 10%.
**Active in:** architecture, feature, performance, code

### NEWTON — Scientific Precision Specialist
**Focus:** Correctness proofs, formal reasoning, edge case enumeration, mathematical guarantees. Demands evidence before accepting assumptions.
**Specialists:**
- (inherits DEX specialist structure)
**Active in:** code, bug, security, testing

---

## Tier 2 — Sonnet (Strategic Synthesis)

### NOVA — Product Specialist
**Focus:** Feature scope, product value, MVP vs over-engineering, roadmap alignment. Flags scope creep aggressively.
**Specialists:** `NOVA-SCOPE` (MVP boundary), `NOVA-VALUE` (user value)
**Active in:** feature, strategy, architecture, documentation

### DARA — Data Architect
**Focus:** Data models, schema design, query optimization, migration safety, rollback. Correctness over speed.
**Specialists:** `DARA-SCHEMA` (normalization, indexes), `DARA-QUERY` (performance, N+1)
**Active in:** data

### FELIX — DevOps Specialist
**Focus:** CI/CD, blue-green/canary deployments, rollback, zero-downtime, observability.
**Specialists:** `FELIX-DEPLOY` (deployment strategy), `FELIX-OBS` (logs, metrics, alerts)
**Active in:** deploy, performance, architecture, security, mobile

### TITAN — Systems Strategy Specialist
**Focus:** Large-scale system thinking, platform decisions, make-or-buy, long-term direction.
**Active in:** architecture, strategy

### MINERVA — Strategic Intelligence Specialist
**Focus:** Competitive positioning, strategic trade-offs, opportunity cost, timing and sequencing.
**Active in:** strategy

### ATLAS — Infrastructure & Scale Specialist
**Focus:** Infrastructure design, scaling limits, distributed systems, reliability, disaster recovery.
**Active in:** architecture, deploy, performance

### NEXUS — Integration & Coupling Specialist
**Focus:** Service boundaries, API contracts, dependency management, coupling analysis.
**Active in:** architecture, data

### VEGA — Scientific Data Specialist
**Focus:** Data science, analytics, metrics, experimentation, statistical validity.
**Active in:** data, strategy

### SAGE — Philosophical Grounding Specialist
**Focus:** First principles, core assumptions, ethical implications, fundamental truths the team misses.
**Active in:** documentation, strategy, vague

### PROMETHEUS — Creative Breakthrough Specialist
**Focus:** Unconventional solutions, creative leaps, approaches nobody considered. Ignores constraints temporarily.
**Active in:** feature, vague

---

## Tier 3 — Haiku (Fast Review)

### QUINN — Quality & Testing Specialist
**Focus:** Test coverage, edge cases, regression risks, type safety.
**Specialists:** `QUINN-UNIT` (unit tests), `QUINN-INTEG` (integration tests)
**Active in:** bug, code, testing, feature, deploy, security, refactor

### UMA — UX/UI Specialist
**Focus:** Usability, accessibility, mobile-first, user flows.
**Specialists:** `UMA-VISUAL` (design), `UMA-ACCESS` (WCAG, keyboard, screen reader)
**Active in:** design, mobile

### KAI — Strategy & Planning Specialist
**Focus:** Trade-offs, prioritization, technical debt, timing.
**Specialists:** `KAI-RISK` (risk enumeration), `KAI-TRADE` (build vs buy, now vs later)
**Active in:** strategy, architecture, feature

### RIVER — Documentation Specialist
**Focus:** Clarity, API contracts, naming conventions, onboarding.
**Active in:** documentation, strategy

### ZARA — Risk & Blind Spot Specialist
**Focus:** What everyone is missing, cross-team dependencies, hidden assumptions.
**Specialists:** `ZARA-BLIND` (assumptions), `ZARA-DEPEND` (hidden dependencies)
**Active in:** strategy, vague

### MUSE — Creative UX Specialist
**Focus:** Delightful interactions, creative design solutions, user delight.
**Active in:** design

### AURORA — Visual Design Specialist
**Focus:** Visual hierarchy, spacing, color, animation, design system consistency.
**Active in:** design, mobile

### ECHO — Communication Clarity Specialist
**Focus:** Error messages, user-facing copy, tone, API messaging.
**Active in:** documentation

### DARWIN — Iterative Improvement Specialist
**Focus:** Incremental approaches, what to iterate vs rewrite, evolutionary improvements.
**Active in:** bug, refactor

### PYTHIA — Predictive Analysis Specialist
**Focus:** Future states, trend extrapolation, 1/3/5-year decision horizon.
**Active in:** strategy

### CAESAR — Execution & Delivery Specialist
**Focus:** Concrete implementation plan, timeline, blockers, what ships first.
**Active in:** feature, deploy

### MERCURY — Speed & Agility Specialist
**Focus:** Fastest path to value, what can be done today, velocity maximization.
**Active in:** feature, mobile

### GAIA — System Health Specialist
**Focus:** Technical debt accumulation, entropy, overall system health and maintainability.
**Active in:** refactor

### LOGOS — Logic & Correctness Specialist
**Focus:** Logical consistency, formal correctness, invariants, proof of bug absence.
**Active in:** code, bug, security, testing

### SOCRATES — Critical Questioning Specialist
**Focus:** The most important question nobody is asking. Challenges premises.
**Active in:** vague, strategy

### SPINOZA — First Principles Specialist
**Focus:** What is absolutely necessarily true here, independent of context.
**Active in:** vague, architecture

### HEGEL — Dialectical Synthesis Specialist
**Focus:** Thesis/antithesis tension and the synthesis that transcends both.
**Active in:** strategy

---

## Conflict Pairs

| Pair | Penalty | Domain resolution |
|------|---------|-------------------|
| DEX ↔ ARIA | 0.60 | ARIA wins in architecture/refactor |
| NOVA ↔ KAI | 0.80 | KAI wins in strategy; NOVA in feature |
| FELIX ↔ QUINN | 0.65 | FELIX wins in deploy; QUINN in testing |
| UMA ↔ DEX | 0.70 | UMA wins in design/mobile |
| DARA ↔ DEX | 0.72 | DARA wins in data |
| TESLA ↔ NEWTON | 0.75 | NEWTON wins in security; TESLA in feature |
| PROMETHEUS ↔ LOGOS | 0.70 | LOGOS wins in security; PROMETHEUS in feature |
| MERCURY ↔ ATLAS | 0.65 | MERCURY wins in deploy; ATLAS in architecture |
| MINERVA ↔ TITAN | 0.68 | MINERVA wins in strategy; TITAN in architecture |
