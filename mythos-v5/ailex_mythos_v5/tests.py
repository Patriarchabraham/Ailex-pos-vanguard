"""
AILEX-MYTHOS v5 — tests.py
Unit tests: Prelude, HiddenState, HaltingUnit, ConflictDetector, agents, pipeline.
"""
from __future__ import annotations

import json
import unittest

from .config   import MythosCognitiveConfig
from .pipeline import AILEXMythosPipeline
from .prelude  import Prelude
from .routing  import (
    ConflictDetector, HaltingUnit, HiddenState,
)
from .types  import LoopResult, AgentContribution
from .agents import AnthropicAgentPool


class TestPrelude(unittest.TestCase):
    def setUp(self):
        self.p = Prelude()

    def test_english_bug_detection(self):
        r = self.p.decode("fix broken login")
        self.assertEqual(r.domain, "bug")
        self.assertEqual(r.action, "fix")

    def test_portuguese_detection(self):
        r = self.p.decode("analize cada linha de codigo e aplique")
        self.assertIn(r.detected_lang, ("pt", "en"))
        self.assertIn("utilizador quer análise exaustiva linha a linha", r.implicit)

    def test_multi_domain(self):
        r = self.p.decode("fix the performance bug in auth")
        self.assertIn(r.domain, ("bug", "performance", "security"))
        self.assertGreater(len(r.secondary_domains), 0)

    def test_vague_ambiguity(self):
        r = self.p.decode("make it better")
        self.assertGreater(r.ambiguity, 0.5)

    def test_tfidf_weight(self):
        short = self.p.decode("fix bug")
        long  = self.p.decode(
            "fix the performance issue with cache in auth and also deploy pipeline"
        )
        self.assertGreater(short.domain_scores.get("bug", 0),
                           long.domain_scores.get("bug", 0))

    def test_entropy_ambiguity(self):
        clear = self.p.decode("add unit tests with vitest")
        vague = self.p.decode("make it better")
        self.assertLess(clear.ambiguity, vague.ambiguity)

    def test_embedding_serializable(self):
        r = self.p.decode("add OAuth")
        e = r.to_embedding()
        for v in e.values():
            self.assertIn(type(v), (str, float, int))

    def test_portuguese_literalmente(self):
        r = self.p.decode("quer melhorar literalmente estruturalmente e incorporando novas tecnologias")
        self.assertIn(r.detected_lang, ("pt", "en"))
        self.assertTrue(any("literal" in i or "estrutural" in i or "incorpor" in i for i in r.implicit))

    def test_improve_action(self):
        r = self.p.decode("melhorar o sistema")
        self.assertEqual(r.action, "improve")


class TestHiddenState(unittest.TestCase):
    def _make_loop(self, q: float, t: int) -> LoopResult:
        return LoopResult(
            loop=t, mode="exploration", active_agents=["ORION", "DEX"],
            contributions=[], halt_prob=0.1, cumulative=0.0,
            quality_score=q, conflicts=[], halted=False,
        )

    def test_rms_norm(self):
        result = HiddenState.rms_norm([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(v**2 for v in result) / len(result), 1.0, places=5)

    def test_ema_weights_recent(self):
        h = HiddenState(embedding={})
        h.update(self._make_loop(0.5, 1), 1.0)
        h.update(self._make_loop(0.9, 2), 0.9)
        self.assertGreater(h.avg_quality, 0.6)

    def test_circuit_breaker(self):
        h = HiddenState(embedding={})
        for _ in range(3):
            h.record_circuit_failure("DEX")
        self.assertTrue(h.is_circuit_open("DEX"))
        self.assertFalse(h.is_circuit_open("QUINN"))

    def test_quality_regressing(self):
        h = HiddenState(embedding={})
        h.update(self._make_loop(0.80, 1), 1.0)
        h.update(self._make_loop(0.73, 2), 0.9)
        self.assertTrue(h.quality_regressing)

    def test_graves_act_remainder(self):
        h    = HiddenState(embedding={})
        loop = LoopResult(
            loop=1, mode="exploration", active_agents=[],
            contributions=[], halt_prob=0.3, cumulative=0.0,
            quality_score=0.7, conflicts=[], halted=False,
        )
        h.update(loop, 1.0)
        self.assertAlmostEqual(h.remainder, 0.74, places=2)
        self.assertAlmostEqual(h.confidence, 0.26, places=2)


class TestHaltingUnit(unittest.TestCase):
    def setUp(self):
        self.cfg = MythosCognitiveConfig()
        self.h   = HiddenState(embedding={})

    def test_bug_halts_faster_than_architecture(self):
        hu = HaltingUnit()
        self.assertGreater(
            hu.compute(3, "bug",          self.h, self.cfg),
            hu.compute(3, "architecture", self.h, self.cfg),
        )

    def test_vague_slowest(self):
        hu = HaltingUnit()
        self.assertLess(
            hu.compute(5, "vague",         self.h, self.cfg),
            hu.compute(5, "documentation", self.h, self.cfg),
        )


class TestConflictDetector(unittest.TestCase):
    def test_dex_aria_conflict(self):
        cd = ConflictDetector()
        self.assertIn(("DEX", "ARIA"), cd.detect(["ORION", "DEX", "ARIA"]))

    def test_no_conflict(self):
        cd = ConflictDetector()
        self.assertEqual(cd.detect(["ORION", "DEX", "QUINN"]), [])

    def test_conflict_weight_domain_preference(self):
        cd        = ConflictDetector()
        conflicts = [("DEX", "ARIA")]
        self.assertGreater(
            cd.resolve_weight("ARIA", conflicts, "architecture"),
            cd.resolve_weight("DEX",  conflicts, "architecture"),
        )


class TestAgentPool(unittest.TestCase):
    def test_no_key_not_available(self):
        import os
        saved = os.environ.pop("ANTHROPIC_API_KEY", None)
        try:
            pool = AnthropicAgentPool(api_key="")
            self.assertFalse(pool.available)
        finally:
            if saved:
                os.environ["ANTHROPIC_API_KEY"] = saved

    def test_demo_not_available(self):
        pool = AnthropicAgentPool(demo=True)
        self.assertFalse(pool.available)

    def test_parse_confidence_valid(self):
        pool = AnthropicAgentPool()
        self.assertAlmostEqual(pool._parse_confidence_regex("text CONFIDENCE: 0.87"), 0.87)

    def test_parse_confidence_missing(self):
        pool = AnthropicAgentPool()
        self.assertEqual(pool._parse_confidence_regex("no confidence here"), 0.75)

    def test_parse_confidence_clamp(self):
        pool = AnthropicAgentPool()
        self.assertEqual(pool._parse_confidence_regex("CONFIDENCE: 1.50"), 0.97)
        self.assertEqual(pool._parse_confidence_regex("CONFIDENCE: 0.05"), 0.30)


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.pipeline = AILEXMythosPipeline(demo=True)

    def test_full_run(self):
        p, h, coda = self.pipeline.process("fix broken login")
        self.assertGreater(coda.final_confidence, 0.90)
        self.assertGreater(coda.loops_run, 0)
        self.assertIn("ORION", coda.agents_activated)

    def test_version_in_coda(self):
        _, _, coda = self.pipeline.process("deploy to production")
        self.assertEqual(coda.version, "5.0.0")

    def test_json_output(self):
        p, h, coda = self.pipeline.process("add unit tests")
        out  = self.pipeline.report(p, h, coda, fmt="json")
        data = json.loads(out)
        self.assertIn("prelude", data)
        self.assertIn("coda", data)

    def test_concise_output(self):
        p, h, coda = self.pipeline.process("fix typo")
        out = self.pipeline.report(p, h, coda, fmt="concise")
        self.assertIn("AILEX-MYTHOS", out)
        self.assertNotIn("\n", out)

    def test_demo_flag(self):
        _, _, coda = self.pipeline.process("deploy to prod")
        self.assertFalse(coda.real_api)

    def test_token_budget(self):
        cfg = MythosCognitiveConfig(token_budget=2000)
        pl  = AILEXMythosPipeline(cfg=cfg, demo=True)
        _, h, _ = pl.process("redesign auth for HIPAA")
        self.assertLessEqual(h.token_budget_used, 4000)

    def test_tiered_routing_config(self):
        from .config import AGENT_MODEL_TIER
        self.assertIn("claude-opus-4-7", AGENT_MODEL_TIER["DEX"])
        self.assertIn("claude-opus-4-7", AGENT_MODEL_TIER["ARIA"])
        self.assertIn("claude-haiku",     AGENT_MODEL_TIER["QUINN"])
        self.assertIn("claude-sonnet",    AGENT_MODEL_TIER["ORION"])

    def test_memory_records(self):
        before = int(self.pipeline.memory.conn.execute(
            "SELECT COUNT(*) FROM records"
        ).fetchone()[0])
        self.pipeline.process("add dark mode")
        after = int(self.pipeline.memory.conn.execute(
            "SELECT COUNT(*) FROM records"
        ).fetchone()[0])
        self.assertGreater(after, before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
