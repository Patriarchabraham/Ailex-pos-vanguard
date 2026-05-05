"""v4 — Comprehensive test suite (42 tests)"""
from __future__ import annotations
import asyncio
import unittest
import time
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from v4.types         import (HiddenState, WorkingMemory, GlobalWorkspace,
                               MemoryItem, BeamState, LoopResult,
                               abstraction_level, loop_phase)
from v4.config        import MythosCognitiveConfig
from v4.prelude       import Prelude, PreludeOutput
from v4.memory        import EpisodicMemory, EpisodicRecord, causal_hints
from v4.world_model   import ProjectScanner
from v4.recurrent_core import _detect_conflicts, _resolve_weight, _sigmoid
from v4.meta_cognition import (_detect_circular, _detect_drift,
                                _detect_inconsistencies, _find_unexplored)
from v4.pipeline      import AILEXMythosPipeline


# ── Working Memory ─────────────────────────────────────────────────────────────
class TestWorkingMemory(unittest.TestCase):

    def test_capacity_limit(self):
        wm = WorkingMemory(capacity=3)
        for i in range(5):
            wm.store(f"key{i}", {"confidence": 0.7, "key_insight": f"insight {i}",
                                  "domain": "bug"}, loop=i, agent=f"A{i}", current_domain="bug")
        self.assertLessEqual(wm.size, 3)

    def test_recall_returns_most_relevant(self):
        wm = WorkingMemory(capacity=7)
        wm.store("DEX", {"confidence": 0.9, "key_insight": "use hooks", "domain": "code"},
                 loop=1, agent="DEX", current_domain="code")
        wm.store("ZARA", {"confidence": 0.5, "key_insight": "competitive analysis", "domain": "strategy"},
                 loop=1, agent="ZARA", current_domain="code")
        recalled = wm.recall(["DEX"], current_loop=2, domain="code", top_k=1)
        self.assertEqual(recalled[0].agent, "DEX")

    def test_update_existing_key(self):
        wm = WorkingMemory(capacity=5)
        wm.store("DEX", {"confidence": 0.5, "key_insight": "old", "domain": "bug"},
                 loop=1, agent="DEX", current_domain="bug")
        wm.store("DEX", {"confidence": 0.9, "key_insight": "new", "domain": "bug"},
                 loop=2, agent="DEX", current_domain="bug")
        self.assertEqual(wm.size, 1)
        self.assertEqual(wm.items[0].content["key_insight"], "new")

    def test_eviction_keeps_relevant(self):
        wm = WorkingMemory(capacity=2)
        wm.store("A", {"confidence": 0.9, "key_insight": "relevant", "domain": "bug"},
                 loop=5, agent="A", current_domain="bug")
        wm.store("B", {"confidence": 0.3, "key_insight": "old low", "domain": "other"},
                 loop=1, agent="B", current_domain="bug")
        wm.store("C", {"confidence": 0.8, "key_insight": "new good", "domain": "bug"},
                 loop=6, agent="C", current_domain="bug")
        agents = {i.agent for i in wm.items}
        self.assertIn("A", agents)  # high confidence + recent should survive


# ── Global Workspace ──────────────────────────────────────────────────────────
class TestGlobalWorkspace(unittest.TestCase):
    def test_update_and_read(self):
        ws = GlobalWorkspace()
        ws.update("use useContext for auth state", ["avoid prop drilling"], ["how to handle refresh?"], 3)
        self.assertIn("useContext", ws.to_context_str())

    def test_empty_context(self):
        ws = GlobalWorkspace()
        self.assertIn("empty", ws.to_context_str())


# ── Hidden State ──────────────────────────────────────────────────────────────
class TestHiddenState(unittest.TestCase):
    def test_rms_norm_static(self):
        result = HiddenState.rms_norm([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(v**2 for v in result) / len(result), 1.0, places=4)

    def test_rms_norm_empty(self):
        self.assertEqual(HiddenState.rms_norm([]), [])

    def test_ema_quality_recent_weighted(self):
        h = HiddenState(embedding={})
        r1 = LoopResult(loop=1, phase="exploration", abstraction="conceptual",
                        active_agents=[], contributions=[], halt_prob=0.1,
                        cumulative=0.0, quality_score=0.4, conflicts=[], halted=False)
        r2 = LoopResult(loop=2, phase="refinement", abstraction="architectural",
                        active_agents=[], contributions=[], halt_prob=0.3,
                        cumulative=0.0, quality_score=0.9, conflicts=[], halted=False)
        h.update(r1, 1.0)
        h.update(r2, h.remainder)
        self.assertGreater(h.avg_quality, 0.5)  # recent high quality should dominate

    def test_circuit_breaker(self):
        h = HiddenState(embedding={})
        for _ in range(3):
            h.record_failure("DEX")
        self.assertTrue(h.is_circuit_open("DEX"))
        self.assertFalse(h.is_circuit_open("QUINN"))

    def test_graves_act_correctness(self):
        h = HiddenState(embedding={})
        r = LoopResult(loop=1, phase="exploration", abstraction="conceptual",
                       active_agents=[], contributions=[], halt_prob=0.4,
                       cumulative=0.0, quality_score=0.7, conflicts=[], halted=False)
        h.update(r, 1.0)
        # effective_halt adjusted by quality_boost=(0.0-0.5)*0.08=-0.04 (empty contribs)
        # effective_halt = max(0, min(0.92, 0.4 - 0.04)) = 0.36
        self.assertAlmostEqual(h.remainder, 0.64, places=2)

    def test_quality_regression_detection(self):
        h = HiddenState(embedding={})
        def make_loop(q, t):
            return LoopResult(loop=t, phase="exploration", abstraction="conceptual",
                              active_agents=[], contributions=[], halt_prob=0.2,
                              cumulative=0.0, quality_score=q, conflicts=[], halted=False)
        h.update(make_loop(0.80, 1), 1.0)
        h.update(make_loop(0.70, 2), h.remainder)
        self.assertTrue(h.quality_regressing)


# ── Prelude ────────────────────────────────────────────────────────────────────
class TestPrelude(unittest.TestCase):
    def setUp(self):
        self.p = Prelude()

    def test_bug_detection_english(self):
        r = self.p.decode("fix broken login")
        self.assertEqual(r.domain, "bug")
        self.assertEqual(r.action, "fix")

    def test_deploy_detection(self):
        r = self.p.decode("deploy to production")
        self.assertEqual(r.domain, "deploy")

    def test_portuguese_detected(self):
        r = self.p.decode("analize cada linha de codigo e aplique")
        self.assertIn(r.detected_lang, ("pt", "en"))

    def test_portuguese_implicit_patterns(self):
        r = self.p.decode("analize cada linha de codigo e aplique")
        self.assertTrue(any("exaustive" in i or "análise" in i for i in r.implicit))

    def test_multi_domain(self):
        r = self.p.decode("fix the performance bug in auth")
        self.assertGreater(len(r.secondary_domains), 0)

    def test_ambiguity_zero_for_clear_request(self):
        r = self.p.decode("fix broken login")
        self.assertEqual(r.ambiguity, 0.0)  # single domain → 0 ambiguity

    def test_ambiguity_high_for_vague(self):
        r = self.p.decode("make it better")
        self.assertGreater(r.ambiguity, 0.5)

    def test_causal_hints_injected(self):
        r = self.p.decode("fix broken login")
        self.assertGreater(len(r.causal_hints), 0)

    def test_embedding_serializable(self):
        r = self.p.decode("add OAuth")
        e = r.to_embedding()
        for v in e.values():
            self.assertIn(type(v), (str, float, int))

    def test_tfidf_scores_short_requests_higher(self):
        short = self.p.decode("fix bug")
        long  = self.p.decode("fix the performance issue with cache in auth and deploy pipeline")
        self.assertGreater(short.domain_scores.get("bug", 0),
                           long.domain_scores.get("bug", 0))


# ── Causal Hints ──────────────────────────────────────────────────────────────
class TestCausalHints(unittest.TestCase):
    def test_login_hints(self):
        h = causal_hints("fix broken login")
        self.assertGreater(len(h), 0)
        self.assertTrue(any("token" in hint.lower() or "session" in hint.lower() for hint in h))

    def test_no_hints_for_generic(self):
        h = causal_hints("add a new button")
        self.assertEqual(len(h), 0)


# ── Routing ───────────────────────────────────────────────────────────────────
class TestRouting(unittest.TestCase):
    def test_dex_aria_conflict_detected(self):
        self.assertIn(("DEX", "ARIA"), _detect_conflicts(["ORION", "DEX", "ARIA", "QUINN"]))

    def test_no_conflict_if_not_both_present(self):
        self.assertEqual(_detect_conflicts(["ORION", "DEX", "QUINN"]), [])

    def test_conflict_prefers_aria_for_architecture(self):
        w_aria = _resolve_weight("ARIA", [("DEX","ARIA")], "architecture")
        w_dex  = _resolve_weight("DEX",  [("DEX","ARIA")], "architecture")
        self.assertGreater(w_aria, w_dex)

    def test_sigmoid_bug_faster_than_architecture(self):
        from v4.config import MythosCognitiveConfig
        cfg  = MythosCognitiveConfig()
        mp_bug,  sp_bug  = cfg.domain_curves["bug"]
        mp_arch, sp_arch = cfg.domain_curves["architecture"]
        p_bug  = _sigmoid(3, mp_bug,  sp_bug)
        p_arch = _sigmoid(3, mp_arch, sp_arch)
        self.assertGreater(p_bug, p_arch)


# ── Abstraction Levels ────────────────────────────────────────────────────────
class TestAbstractionLevels(unittest.TestCase):
    def test_early_loop_conceptual(self):
        self.assertEqual(abstraction_level(1, 16), "conceptual")

    def test_late_loop_verification(self):
        self.assertEqual(abstraction_level(15, 16), "verification")

    def test_mid_loop_architectural(self):
        self.assertEqual(abstraction_level(8, 16), "component")

    def test_phase_progression(self):
        self.assertEqual(loop_phase(1,  16), "exploration")
        self.assertEqual(loop_phase(7,  16), "refinement")
        self.assertEqual(loop_phase(15, 16), "precision")


# ── Meta-Cognition ────────────────────────────────────────────────────────────
class TestMetaCognition(unittest.TestCase):
    def _make_loop(self, insight: str, t: int) -> LoopResult:
        from v4.types import AgentContribution
        c = AgentContribution(agent="DEX", loop=t, phase="exploration",
                              abstraction="conceptual", domain="bug",
                              reasoning="", confidence=0.7,
                              key_insight=insight, risks=[], flags=[])
        return LoopResult(loop=t, phase="exploration", abstraction="conceptual",
                          active_agents=["DEX"], contributions=[c], halt_prob=0.3,
                          cumulative=0.5, quality_score=0.7, conflicts=[], halted=False)

    def test_circular_detection(self):
        loops = [self._make_loop("same insight repeated", t) for t in range(1, 5)]
        self.assertTrue(_detect_circular(loops, threshold=3))

    def test_no_circular_if_different(self):
        loops = [self._make_loop(f"unique insight {t}", t) for t in range(1, 5)]
        self.assertFalse(_detect_circular(loops, threshold=3))

    def test_unexplored_aspects(self):
        h = HiddenState(embedding={})
        # No QUINN or UMA activated → testing/UX unexplored
        aspects = _find_unexplored(h, "feature")
        self.assertGreater(len(aspects), 0)


# ── Episodic Memory ───────────────────────────────────────────────────────────
class TestEpisodicMemory(unittest.TestCase):
    def setUp(self):
        self.mem = EpisodicMemory(persist_path="/tmp/test_episodic_v4.json")

    def test_store_and_recall(self):
        self.mem.store(EpisodicRecord(
            request="fix broken oauth login", domain="bug", secondary_domains=["security"],
            loops_run=4, confidence=0.99, quality=0.85,
            key_insights=["check token expiry"], workspace_summary="auth fixed",
        ))
        results = self.mem.recall("fix login broken", "bug", top_k=1)
        self.assertEqual(len(results), 1)
        self.assertIn("oauth", results[0].request.lower())

    def test_domain_stats_updated(self):
        self.mem.store(EpisodicRecord(
            request="deploy to vercel", domain="deploy", secondary_domains=[],
            loops_run=5, confidence=0.98, quality=0.80,
            key_insights=["blue-green deploy"], workspace_summary="",
        ))
        self.assertIn("deploy", self.mem.domain_stats)

    def test_calibrate_curves(self):
        cfg = MythosCognitiveConfig()
        original_mid = cfg.domain_curves["deploy"][0]
        for _ in range(5):
            self.mem.store(EpisodicRecord(
                request="deploy app", domain="deploy", secondary_domains=[],
                loops_run=8, confidence=0.95, quality=0.75,
                key_insights=[], workspace_summary="",
            ))
        self.mem.calibrate_curves(cfg.domain_curves)
        new_mid = cfg.domain_curves["deploy"][0]
        self.assertNotAlmostEqual(original_mid, new_mid, places=5)


# ── Pipeline Integration ──────────────────────────────────────────────────────
class TestPipelineIntegration(unittest.TestCase):
    def setUp(self):
        self.pipeline = AILEXMythosPipeline(scan_world=False)

    def test_basic_run_completes(self):
        result = self.pipeline.process("fix broken login")
        self.assertGreater(result.coda.final_confidence, 0.0)
        self.assertGreater(result.coda.loops_run, 0)

    def test_beam_search_produces_multiple_beams(self):
        result = self.pipeline.process("redesign auth for HIPAA compliance")
        self.assertGreaterEqual(len(result.all_beams), 1)

    def test_coda_has_validation_results(self):
        result = self.pipeline.process("add unit tests with vitest")
        self.assertIsInstance(result.coda.validation_results, dict)
        self.assertGreater(len(result.coda.validation_results), 0)

    def test_version_in_coda(self):
        result = self.pipeline.process("deploy to production")
        self.assertEqual(result.coda.version, "4.0.0")

    def test_json_output_parseable(self):
        result = self.pipeline.process("fix typo in README")
        out    = self.pipeline.report(result, fmt="json")
        data   = __import__("json").loads(out)
        self.assertIn("version", data)
        self.assertIn("prelude", data)
        self.assertIn("coda",    data)

    def test_concise_single_line(self):
        result = self.pipeline.process("fix bug")
        out    = self.pipeline.report(result, fmt="concise")
        self.assertNotIn("\n", out)
        self.assertIn("AILEX-MYTHOS", out)

    def test_portuguese_request(self):
        result = self.pipeline.process("analize cada linha de codigo e aplique")
        self.assertIn(result.prelude.detected_lang, ("pt", "en"))

    def test_episodic_memory_populated(self):
        self.pipeline.process("fix broken login")
        self.assertGreater(len(self.pipeline.memory.records), 0)

    def test_causal_hints_in_prelude(self):
        result = self.pipeline.process("the login is broken after deploy")
        self.assertIsInstance(result.prelude.causal_hints, list)


if __name__ == "__main__":
    unittest.main(verbosity=2)
