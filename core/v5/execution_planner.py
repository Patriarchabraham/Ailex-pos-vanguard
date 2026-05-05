"""v5 — Execution Planner: generates concrete steps from reasoning (FIX-5)"""
from __future__ import annotations
import asyncio
import os
import re
from typing import Optional

from .types  import ExecutionPlan, ExecutionStep, HiddenState, StructuredOutput
from .config import MythosCognitiveConfig

try:
    import anthropic
    _CLIENT  = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY",""))
    _HAS_API = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _CLIENT = None; _HAS_API = False


_DOMAIN_STEP_TEMPLATES: dict[str, list[dict]] = {
    "bug": [
        {"action":"research",    "target":"codebase",    "desc":"Identify failing component via logs + DevTools"},
        {"action":"edit_file",   "target":"src/???",     "desc":"Apply minimal fix, preserve existing behaviour"},
        {"action":"run_command", "target":"npm run test","desc":"Run test suite to catch regressions"},
        {"action":"verify",      "target":"browser",     "desc":"Manual smoke test of fixed flow"},
    ],
    "feature": [
        {"action":"research",    "target":"requirements","desc":"Confirm acceptance criteria with stakeholder"},
        {"action":"create_file", "target":"src/???",     "desc":"Create new component/hook with TypeScript types"},
        {"action":"edit_file",   "target":"src/App.tsx", "desc":"Wire new feature into application"},
        {"action":"run_command", "target":"npm run test","desc":"Add and run unit tests"},
        {"action":"verify",      "target":"browser",     "desc":"Test on mobile + desktop viewports"},
    ],
    "architecture": [
        {"action":"research",    "target":"codebase",    "desc":"Audit current architecture and identify seams"},
        {"action":"create_file", "target":"docs/adr.md", "desc":"Write Architecture Decision Record"},
        {"action":"edit_file",   "target":"src/???",     "desc":"Implement architectural change incrementally"},
        {"action":"run_command", "target":"tsc --noEmit","desc":"Verify TypeScript compiles with no errors"},
        {"action":"run_command", "target":"npm run test","desc":"Run full regression suite"},
        {"action":"verify",      "target":"integration", "desc":"Validate end-to-end flows still work"},
    ],
    "deploy": [
        {"action":"run_command", "target":"npm run build","desc":"Build and verify artifact"},
        {"action":"verify",      "target":"staging",      "desc":"Deploy to staging, run smoke tests"},
        {"action":"verify",      "target":"canary 5%",    "desc":"Canary release to 5% of traffic"},
        {"action":"run_command", "target":"vercel --prod","desc":"Full production deploy"},
        {"action":"verify",      "target":"production",   "desc":"Monitor error rates for 15 min"},
    ],
    "performance": [
        {"action":"research",    "target":"profiler",    "desc":"Profile with React Profiler + Lighthouse"},
        {"action":"edit_file",   "target":"src/???",     "desc":"Apply targeted optimization (memo/lazy/split)"},
        {"action":"run_command", "target":"npm run build","desc":"Check bundle size delta"},
        {"action":"verify",      "target":"lighthouse",  "desc":"Verify Core Web Vitals improvement"},
    ],
}


def _effort(action: str, domain: str) -> str:
    if action == "research":  return "small"
    if action == "verify":    return "trivial"
    if domain in ("architecture","refactor"): return "large"
    if domain in ("deploy","testing"):        return "medium"
    return "small"


async def build_execution_plan(
    h:       HiddenState,
    request: str,
    domain:  str,
    cfg:     MythosCognitiveConfig,
    relevant_files: list[tuple[str,str]] = None,
) -> ExecutionPlan:
    """FIX-5: build a concrete execution plan from reasoning outcomes."""

    insights = h.recent_insights
    top_risk = ""
    for loop in h.loop_history:
        for c in loop.contributions:
            if c.risks:
                top_risk = c.risks[0]
                break

    if _HAS_API and _CLIENT and h.loop_depth > 0:
        file_ctx = ""
        if relevant_files:
            file_ctx = "\n".join(f"FILE {p}:\n{content[:200]}" for p,content in relevant_files[:2])

        prompt = (
            f"TASK: {request} | Domain: {domain}\n"
            f"Key insights from {h.loop_depth} reasoning loops:\n"
            + "\n".join(f"- {i}" for i in insights[:6])
            + f"\n\nTop risk: {top_risk}\n"
            + (f"\nProject files:\n{file_ctx}" if file_ctx else "")
            + "\n\nGenerate a concrete execution plan as numbered steps.\n"
            "Each step: STEP N: [ACTION] TARGET — description | RISK: risk | EFFORT: trivial/small/medium/large\n"
            "ACTION must be one of: edit_file, create_file, run_command, verify, research\n"
            "Also provide: ROLLBACK: rollback strategy | SUCCESS: success criteria (comma-separated)"
        )
        try:
            response = await asyncio.to_thread(
                _CLIENT.messages.create,
                model=cfg.meta_model,
                max_tokens=600,
                system="You are AILEX-MYTHOS execution planner. Generate precise, actionable steps.",
                messages=[{"role":"user","content":prompt}],
            )
            text = response.content[0].text
            steps:    list[ExecutionStep] = []
            rollback  = "Revert changes via git reset"
            success   = ["Tests pass","No regression","Deployed successfully"]

            for line in text.split("\n"):
                m = re.match(r"STEP\s+(\d+):\s*\[(\w+)\]\s+([^—–-]+)[—–-]\s*(.+?)(?:\|.*)?$",
                             line.strip(), re.IGNORECASE)
                if m:
                    step_n, action, target, desc = int(m.group(1)), m.group(2).lower(), m.group(3).strip(), m.group(4).strip()
                    risk_m   = re.search(r"RISK:\s*(.+?)(?:\|.*)?$",   line, re.IGNORECASE)
                    effort_m = re.search(r"EFFORT:\s*(\w+)",            line, re.IGNORECASE)
                    actions  = {"edit_file","create_file","delete_file","run_command","verify","research"}
                    if action not in actions: action = "edit_file"
                    steps.append(ExecutionStep(
                        step=step_n, action=action, target=target, description=desc,
                        rationale=insights[0] if insights else "",
                        agent=_pick_agent(action, domain),
                        risk=risk_m.group(1).strip() if risk_m else top_risk,
                        effort=effort_m.group(1).lower() if effort_m else _effort(action, domain),
                    ))
                elif line.upper().startswith("ROLLBACK:"):
                    rollback = line[9:].strip()
                elif line.upper().startswith("SUCCESS:"):
                    success  = [s.strip() for s in line[8:].split(",")][:4]

            if steps:
                crit = [s.step for s in steps if s.effort in ("large","medium")]
                return ExecutionPlan(
                    steps=steps, critical_path=crit or [1],
                    rollback_plan=rollback, success_criteria=success,
                    tests_required=[s.target for s in steps if s.action == "run_command"],
                    estimated_total=_estimate_total(steps),
                    confidence=h.confidence,
                )
        except Exception:
            pass

    # Fallback: template-based plan
    tmpl = _DOMAIN_STEP_TEMPLATES.get(domain, _DOMAIN_STEP_TEMPLATES.get("bug",[]))
    steps = []
    for i, t in enumerate(tmpl, 1):
        # Substitute file placeholders with actual project knowledge
        target = t["target"]
        if target == "src/???" and relevant_files:
            target = relevant_files[0][0]
        steps.append(ExecutionStep(
            step=i, action=t["action"], target=target,
            description=t["desc"],
            rationale=insights[0] if insights else "",
            agent=_pick_agent(t["action"], domain),
            risk=top_risk if i == 2 else "",
            effort=_effort(t["action"], domain),
        ))

    rollback_map = {
        "bug":         "Revert fix via git revert; redeploy previous version",
        "deploy":      "vercel rollback; previous build available within 60s",
        "architecture":"Feature flag off; incremental rollback via git revert",
        "default":     "git revert HEAD; restore last known good state",
    }
    success_map = {
        "bug":         ["Error no longer reproducible","All tests pass","No new errors in logs"],
        "feature":     ["Feature works on mobile+desktop","Acceptance criteria met","CI green"],
        "deploy":      ["Error rate unchanged","Response time unchanged","Health checks pass"],
        "default":     ["Tests pass","No regression","Code review approved"],
    }

    return ExecutionPlan(
        steps=steps,
        critical_path=[s.step for s in steps if s.effort in ("large","medium")] or [1],
        rollback_plan=rollback_map.get(domain, rollback_map["default"]),
        success_criteria=success_map.get(domain, success_map["default"]),
        tests_required=[s.target for s in steps if s.action=="run_command"],
        estimated_total=_estimate_total(steps),
        confidence=h.confidence,
    )


def _pick_agent(action: str, domain: str) -> str:
    if action == "run_command": return "FELIX"
    if action == "verify":      return "QUINN"
    if action == "research":    return "ZARA"
    if domain in ("architecture","refactor"): return "ARIA"
    return "DEX"


def _estimate_total(steps: list[ExecutionStep]) -> str:
    effort_map = {"trivial":15,"small":60,"medium":180,"large":480}
    total = sum(effort_map.get(s.effort, 60) for s in steps)
    if total < 60:   return f"{total}min"
    if total < 480:  return f"{total//60}h {total%60}min"
    return f"{total//480}d {(total%480)//60}h"


async def build_structured_output(
    h: HiddenState, request: str, domain: str,
    plan: Optional[ExecutionPlan], cfg: MythosCognitiveConfig,
) -> StructuredOutput:
    """FIX-18: structured output schema for executor handoff."""
    insights     = h.recent_insights
    workspace    = h.workspace
    key_decisions = list({c[:80] for c in workspace.consensus if c})[:3]
    open_qs      = workspace.open_questions[:2]
    risks        = [r for loop in h.loop_history for c in loop.contributions for r in c.risks][:4]

    return StructuredOutput(
        summary       = workspace.current_best or f"Analysis complete: {request[:80]}",
        key_decisions = key_decisions if key_decisions else insights[:3],
        open_questions = open_qs if open_qs else ["Edge cases require validation"],
        risks         = list(dict.fromkeys(risks))[:4],
        execution_plan= plan,
        confidence    = h.confidence,
        domain        = domain,
    )
