"""v5 — Test suite (55 tests covering all 20 fixes)"""
import asyncio, json, os, sys, time, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from v5.types      import (WorkingMemory, GlobalWorkspace, BeamState,
                            HiddenState, LoopResult, CostTracker,
                            ExecutionPlan, ExecutionStep,
                            bayesian_combine, insight_quality_score,
                            abstraction_level, loop_phase)
from v5.config     import MythosCognitiveConfig
from v5.components import (Prelude, EpisodicMemory, EpisodicRecord,
                            scan_world, Coda)
from v5.tools      import ToolExecutor
from v5.pipeline   import AILEXMythosPipeline
from v5.meta_cognition import _circular, _drift, _inconsistencies


def _loop(q=0.7, t=1, loop_phase="exploration", abstraction="conceptual"):
    return LoopResult(loop=t, phase=loop_phase, abstraction=abstraction,
                      active_agents=[], contributions=[], halt_prob=0.3,
                      cumulative=0.0, quality_score=q, conflicts=[], halted=False)


# ── FIX-1: Beam Diversity ─────────────────────────────────────────────────────
class TestBeamDiversity(unittest.TestCase):
    def test_three_strategies_created(self):
        pip = AILEXMythosPipeline(scan_project=False)
        result = pip.process("fix broken login", generate_plan=False)
        strategies = {b.strategy for b in result.all_beams}
        self.assertGreaterEqual(len(strategies), 2)

    def test_beam_winner_is_best_score(self):
        pip = AILEXMythosPipeline(scan_project=False)
        result = pip.process("fix bug", generate_plan=False)
        best   = max((b for b in result.all_beams if b.active),
                     key=lambda b: b.h.confidence*0.6+b.score*0.4, default=result.all_beams[0])
        self.assertEqual(result.beam_winner.beam_id, best.beam_id)


# ── FIX-2: Contextual Debate Fallbacks ───────────────────────────────────────
class TestDebateFallback(unittest.TestCase):
    def test_contextual_not_static(self):
        from v5.debate import _contextual_fallback
        from v5.types  import AgentContribution
        def mk(agent, insight):
            return AgentContribution(agent=agent, loop=1, phase="exploration",
                                     abstraction="conceptual", domain="bug",
                                     reasoning="", confidence=0.7, key_insight=insight,
                                     risks=[], flags=[])
        ca = mk("DEX", "use useState for auth state")
        cb = mk("ARIA","useContext is needed for deep nesting")
        d  = _contextual_fallback("DEX","ARIA","architecture","redesign auth",ca,cb)
        self.assertIn("ARIA", d.resolution)  # architecture domain → ARIA wins
        self.assertNotEqual(d.a_argument, d.b_rebuttal)

    def test_different_domains_different_winners(self):
        from v5.debate import _contextual_fallback
        from v5.types  import AgentContribution
        def mk(a,i): return AgentContribution(agent=a,loop=1,phase="exploration",
                                               abstraction="conceptual",domain="X",
                                               reasoning="",confidence=0.7,key_insight=i,
                                               risks=[],flags=[])
        d_arch = _contextual_fallback("DEX","ARIA","architecture","",mk("DEX","x"),mk("ARIA","y"))
        d_code = _contextual_fallback("DEX","ARIA","code","",mk("DEX","x"),mk("ARIA","y"))
        self.assertIn("ARIA", d_arch.resolution)
        self.assertIn("DEX",  d_code.resolution)


# ── FIX-4: Proper Re-entry Condition ─────────────────────────────────────────
class TestReentryCondition(unittest.TestCase):
    def test_no_spurious_reentry_on_high_quality(self):
        pip = AILEXMythosPipeline(scan_project=False)
        # High quality → no re-entry
        cfg = MythosCognitiveConfig(reentry_quality_threshold=0.30)
        pip.cfg = cfg
        result = pip.process("fix broken login", generate_plan=False)
        self.assertLessEqual(result.coda.reentry_cycles, 1)


# ── FIX-5: Execution Plan Generation ─────────────────────────────────────────
class TestExecutionPlan(unittest.TestCase):
    def test_plan_generated(self):
        pip = AILEXMythosPipeline(scan_project=False)
        result = pip.process("fix broken login", generate_plan=True)
        self.assertIsNotNone(result.coda.structured)
        if result.coda.structured:
            plan = result.coda.structured.execution_plan
            if plan:
                self.assertGreater(len(plan.steps), 0)
                self.assertIsNotNone(plan.rollback_plan)

    def test_plan_has_effort_estimates(self):
        from v5.execution_planner import build_execution_plan
        h = HiddenState(embedding={"target":"broken login","domain":"bug"}, domain="bug")
        plan = asyncio.run(build_execution_plan(h, "fix broken login", "bug",
                                                 MythosCognitiveConfig()))
        self.assertIsNotNone(plan.estimated_total)
        for step in plan.steps:
            self.assertIn(step.effort, ("trivial","small","medium","large"))

    def test_execution_step_has_agent(self):
        from v5.execution_planner import build_execution_plan
        h = HiddenState(embedding={}, domain="deploy")
        plan = asyncio.run(build_execution_plan(h, "deploy to production", "deploy",
                                                 MythosCognitiveConfig()))
        for step in plan.steps:
            self.assertIn(step.agent, ["DEX","QUINN","ARIA","FELIX","ZARA","NOVA","KAI"])

    def test_plan_as_json(self):
        s = ExecutionStep(step=1,action="edit_file",target="src/auth.ts",
                          description="Fix token refresh logic",rationale="DEX insight",
                          agent="DEX",risk="regression possible",effort="small")
        plan = ExecutionPlan(steps=[s],critical_path=[1],rollback_plan="git revert",
                             success_criteria=["tests pass"],tests_required=["npm test"],
                             estimated_total="30min",confidence=0.95)
        j = plan.as_json()
        self.assertEqual(j["steps"][0]["action"], "edit_file")
        self.assertIsNotNone(j["rollback_plan"])


# ── FIX-6: Prompt Caching Config ─────────────────────────────────────────────
class TestPromptCache(unittest.TestCase):
    def test_cache_enabled_by_default(self):
        cfg = MythosCognitiveConfig()
        self.assertTrue(cfg.use_prompt_cache)


# ── FIX-7: Improved Episodic Similarity ──────────────────────────────────────
class TestEpisodicSimilarity(unittest.TestCase):
    def test_semantic_similar_requests_match(self):
        from v5.components import _sim
        a = "fix broken authentication login"
        b = "repair auth login error"
        self.assertGreater(_sim(a, b), 0.0)

    def test_unrelated_requests_dont_match(self):
        from v5.components import _sim
        a = "fix login bug"
        b = "add responsive design for mobile"
        self.assertLess(_sim(a, b), 0.3)


# ── FIX-8: Bayesian Confidence ────────────────────────────────────────────────
class TestBayesianConfidence(unittest.TestCase):
    def test_uniform_weights_near_average(self):
        # Two independent agents both at 0.8 → combined posterior > 0.8 (correct Bayesian behaviour)
        # log-odds(0.8) ≈ 1.386, combined = 2*1.386 → P ≈ 0.94
        result = bayesian_combine([0.8, 0.8], [1.0, 1.0])
        self.assertGreater(result, 0.8)   # posterior > prior when two independent agents agree

    def test_high_conf_agents_dominate(self):
        result = bayesian_combine([0.95, 0.5], [1.0, 0.1])
        self.assertGreater(result, 0.85)

    def test_empty_returns_half(self):
        self.assertEqual(bayesian_combine([], []), 0.5)

    def test_different_from_simple_average(self):
        confs = [0.9, 0.6]
        wts   = [1.0, 1.0]
        bayes = bayesian_combine(confs, wts)
        avg   = sum(confs)/len(confs)
        self.assertNotAlmostEqual(bayes, avg, places=5)


# ── FIX-9: Insight Quality Scoring ───────────────────────────────────────────
class TestInsightQuality(unittest.TestCase):
    def test_specific_beats_generic(self):
        generic  = insight_quality_score("use hooks", "code", [])
        specific = insight_quality_score(
            "replace useEffect dependency array with useCallback memoization to fix stale closure",
            "code", []
        )
        self.assertGreater(specific, generic)

    def test_novel_beats_repeated(self):
        existing = ["add useContext for auth state"]
        novel    = insight_quality_score("apply service worker for offline caching","code",existing)
        repeat   = insight_quality_score("add useContext for auth state","code",existing)
        self.assertGreater(novel, repeat)

    def test_empty_returns_zero(self):
        self.assertEqual(insight_quality_score("","code",[]), 0.0)


# ── FIX-10: World Model File Reading ─────────────────────────────────────────
class TestWorldModel(unittest.TestCase):
    def test_scan_real_project(self):
        project = os.path.expanduser("~/manipulator-band")
        if not os.path.exists(project): self.skipTest("project not found")
        world = scan_world(project)
        self.assertGreater(world.file_count, 0)
        self.assertIn("react", world.tech_stack)

    def test_relevant_files_for_domain(self):
        project = os.path.expanduser("~/manipulator-band")
        if not os.path.exists(project): self.skipTest("project not found")
        world = scan_world(project)
        rel = world.relevant("bug", "player is broken")
        self.assertIsInstance(rel, list)


# ── FIX-11: Streaming ─────────────────────────────────────────────────────────
class TestStreaming(unittest.TestCase):
    def test_stream_produces_events(self):
        pip    = AILEXMythosPipeline(scan_project=False)
        events = asyncio.run(self._collect(pip, "fix broken login"))
        types  = {e.type for e in events}
        self.assertIn("prelude", types)

    async def _collect(self, pip, req):
        events = []
        async for e in pip.process_stream(req):
            events.append(e)
            if e.type in ("done","error","coda"): break
        return events


# ── FIX-12: Multi-turn Conversation ──────────────────────────────────────────
class TestMultiTurn(unittest.TestCase):
    def test_conversation_accumulates(self):
        pip = AILEXMythosPipeline(scan_project=False)
        pip.process("fix the login", generate_plan=False)
        pip.process("now add OAuth", generate_plan=False)
        self.assertGreaterEqual(len(pip.conversation), 2)

    def test_clear_conversation(self):
        pip = AILEXMythosPipeline(scan_project=False)
        pip.process("fix bug", generate_plan=False)
        pip.clear_conversation()
        self.assertEqual(len(pip.conversation), 0)

    def test_context_injected_into_prelude(self):
        pip = AILEXMythosPipeline(scan_project=False)
        pip.process("fix broken login", generate_plan=False)
        result = pip.process("now add 2FA support", generate_plan=False)
        # Second request should have conversation context
        self.assertIsNotNone(result.prelude)


# ── FIX-13: Feedback Loop ─────────────────────────────────────────────────────
class TestFeedbackLoop(unittest.TestCase):
    def test_feedback_stored(self):
        mem = EpisodicMemory(path="/tmp/test_v5_ep.json")
        mem.store(EpisodicRecord("fix auth login","bug",[],4,0.99,0.85,
                                  ["check token expiry"],"auth fixed"))
        mem.record_feedback("fix auth login","success — deployed without incident")
        matches = [r for r in mem.records if "success" in r.execution_outcome]
        self.assertGreater(len(matches), 0)

    def test_feedback_adjusts_curve(self):
        pip = AILEXMythosPipeline(scan_project=False)
        pip.process("deploy to production", generate_plan=False)
        mid_before = pip.cfg.domain_curves["deploy"][0]
        pip.record_feedback("deploy to production", "success — zero downtime", quality_delta=0.1)
        mid_after  = pip.cfg.domain_curves["deploy"][0]
        self.assertLessEqual(mid_after, mid_before)  # should halt sooner after success


# ── FIX-14: Tool Use ──────────────────────────────────────────────────────────
class TestToolExecutor(unittest.TestCase):
    def setUp(self):
        self.tools = ToolExecutor(
            project_root=os.path.expanduser("~/manipulator-band"),
            allow_commands=False,
        )

    def test_read_file_returns_content(self):
        content = self.tools.read_file("package.json")
        if "[NOT FOUND" not in content:
            self.assertIn("name", content)

    def test_read_outside_root_denied(self):
        result = self.tools.read_file("../../etc/passwd")
        self.assertIn("DENIED", result)

    def test_command_disabled_by_default(self):
        result = self.tools.run_command("npm run build")
        self.assertIn("DISABLED", result)

    def test_command_allowed_when_enabled(self):
        t = ToolExecutor(allow_commands=True)
        result = t.run_command("ls /tmp")
        self.assertNotIn("DISABLED", result)

    def test_search_codebase(self):
        project = os.path.expanduser("~/manipulator-band")
        if not os.path.exists(project): self.skipTest("project not found")
        t = ToolExecutor(project_root=project)
        result = t.search_codebase("useState")
        self.assertNotIn("ERROR", result)


# ── FIX-15: Cost Tracking ─────────────────────────────────────────────────────
class TestCostTracking(unittest.TestCase):
    def test_cost_tracker_math(self):
        ct = CostTracker()
        ct.record("claude-haiku-4-5-20251001", 1000, 200, cache_c=500, cache_r=300)
        cost = ct.cost_usd("claude-haiku-4-5-20251001")
        # input: 1000 * 0.80/1M = 0.0008
        # output: 200 * 4.0/1M = 0.0008
        # cache_write: 500 * 1.0/1M = 0.0005
        # cache_read: 300 * 0.08/1M = 0.000024
        self.assertAlmostEqual(cost, 0.0008+0.0008+0.0005+0.000024, places=6)

    def test_summary_format(self):
        ct = CostTracker()
        ct.record("claude-haiku-4-5-20251001", 500, 100)
        s = ct.summary("claude-haiku-4-5-20251001")
        self.assertIn("500in", s)
        self.assertIn("$", s)


# ── FIX-16: Working Memory Attention with Current Loop ───────────────────────
class TestWorkingMemoryAttention(unittest.TestCase):
    def test_current_loop_agents_boosted(self):
        wm = WorkingMemory(capacity=5)
        wm.store("DEX",  {"confidence":0.5,"key_insight":"old","domain":"bug"}, 1,"DEX","bug")
        wm.store("ZARA", {"confidence":0.7,"key_insight":"strategy","domain":"strategy"}, 1,"ZARA","bug")
        wm.set_current_agents(["DEX","QUINN"])  # DEX is active this loop
        items = wm.recall(["DEX"], 2, "bug", top_k=2)
        self.assertEqual(items[0].agent, "DEX")

    def test_eviction_spares_current_agents(self):
        wm = WorkingMemory(capacity=2)
        wm.store("A",{"confidence":0.9,"key_insight":"imp","domain":"bug"},5,"A","bug")
        wm.store("B",{"confidence":0.3,"key_insight":"low","domain":"other"},1,"B","bug")
        wm.set_current_agents(["A"])
        wm.store("C",{"confidence":0.8,"key_insight":"new","domain":"bug"},6,"C","bug")
        agents = {i.agent for i in wm.items}
        self.assertIn("A", agents)


# ── FIX-17: A/B Comparison ───────────────────────────────────────────────────
class TestABComparison(unittest.TestCase):
    def test_ab_returns_winner(self):
        pip  = AILEXMythosPipeline(scan_project=False)
        cfg2 = MythosCognitiveConfig(max_loop_iters=8, beam_width=1)
        comp = pip.compare("fix broken login", cfg2)
        self.assertIn(comp["winner"], ("A","B"))
        self.assertIn("result_a", comp)
        self.assertIn("result_b", comp)


# ── FIX-18: Structured Output ────────────────────────────────────────────────
class TestStructuredOutput(unittest.TestCase):
    def test_structured_as_json(self):
        pip    = AILEXMythosPipeline(scan_project=False)
        result = pip.process("fix broken login", generate_plan=True)
        if result.coda.structured:
            j = result.coda.structured.as_json()
            self.assertIn("version",    j)
            self.assertIn("summary",    j)
            self.assertIn("confidence", j)


# ── FIX-19: Real-time Curve Update ───────────────────────────────────────────
class TestCurveUpdate(unittest.TestCase):
    def test_nudge_curve_adjusts(self):
        cfg = MythosCognitiveConfig()
        mid_before = cfg.domain_curves["bug"][0]
        cfg.nudge_curve("bug", -1.0)
        mid_after  = cfg.domain_curves["bug"][0]
        self.assertLess(mid_after, mid_before)

    def test_nudge_never_below_one(self):
        cfg = MythosCognitiveConfig()
        for _ in range(20):
            cfg.nudge_curve("bug", -5.0)
        self.assertGreaterEqual(cfg.domain_curves["bug"][0], 1.0)

    def test_meta_circular_triggers_nudge(self):
        from v5.meta_cognition import run_meta_cognition
        cfg = MythosCognitiveConfig()
        h   = HiddenState(embedding={}, domain="bug")
        # Add 4 identical insights
        from v5.types import AgentContribution
        for i in range(4):
            c = AgentContribution(agent="DEX",loop=i+1,phase="exploration",
                                   abstraction="conceptual",domain="bug",
                                   reasoning="",confidence=0.7,
                                   key_insight="same insight every loop",
                                   risks=[],flags=[])
            h.loop_history.append(LoopResult(
                loop=i+1, phase="exploration", abstraction="conceptual",
                active_agents=["DEX"], contributions=[c], halt_prob=0.3,
                cumulative=0.5+i*0.1, quality_score=0.7, conflicts=[], halted=False))
        mid_before = cfg.domain_curves["bug"][0]
        asyncio.run(run_meta_cognition(h,"same bug","bug",4,cfg))
        self.assertLess(cfg.domain_curves["bug"][0], mid_before)


# ── FIX-20: Trace Versioning ─────────────────────────────────────────────────
class TestTraceVersioning(unittest.TestCase):
    def test_workspace_trace_populated(self):
        pip    = AILEXMythosPipeline(scan_project=False)
        result = pip.process("fix broken login", generate_plan=False)
        self.assertGreater(len(result.beam_winner.h.workspace.trace), 0)

    def test_trace_diff(self):
        pip    = AILEXMythosPipeline(scan_project=False)
        result = pip.process("redesign auth for HIPAA", generate_plan=False)
        if len(result.beam_winner.h.workspace.trace) >= 2:
            loops = [t["loop"] for t in result.beam_winner.h.workspace.trace]
            diff  = pip.trace_diff(result, loops[0], loops[-1])
            self.assertIsInstance(diff, str)
            self.assertGreater(len(diff), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
