"""AILEX-MYTHOS v6 — tests.py"""
from __future__ import annotations
import json, os, unittest
from .config   import MythosCognitiveConfig, AGENT_MODEL_TIER
from .pipeline import AILEXMythosPipeline
from .prelude  import Prelude
from .routing  import ConflictDetector, HaltingUnit, HiddenState
from .types    import LoopResult
from .agents   import AnthropicAgentPool, CONFLICT_PAIRS, DOMAIN_AFFINITY
from .neural_layers import (L9_HippocampalLayer, L10_ACCLayer, L11_CerebellarLayer,
                             L12_DefaultModeLayer, L16_InsularLayer, NeuralLayerBundle)
from .constitutional_critic import _parse_critique
from .config import MEMORY_DB


class TestPrelude(unittest.TestCase):
    def setUp(self): self.p = Prelude()
    def test_bug(self): r = self.p.decode("fix broken login"); self.assertEqual(r.domain,"bug")
    def test_pt(self):
        r = self.p.decode("analize cada linha de codigo e aplique")
        self.assertIn(r.detected_lang, ("pt","en"))
    def test_vague(self): r = self.p.decode("make it better"); self.assertGreater(r.ambiguity, 0.5)
    def test_multi_domain(self):
        r = self.p.decode("fix performance bug in auth")
        self.assertGreater(len(r.secondary_domains), 0)
    def test_improve_action(self): r = self.p.decode("melhorar sistema"); self.assertEqual(r.action,"improve")


class TestHiddenState(unittest.TestCase):
    def _loop(self, q, t):
        return LoopResult(loop=t,mode="exploration",active_agents=["ORION"],
            contributions=[],halt_prob=0.1,cumulative=0.0,quality_score=q,conflicts=[],halted=False)
    def test_rms_norm(self):
        r = HiddenState.rms_norm([1.0,2.0,3.0])
        self.assertAlmostEqual(sum(v**2 for v in r)/len(r), 1.0, places=5)
    def test_circuit(self):
        h = HiddenState(embedding={})
        for _ in range(3): h.record_circuit_failure("DEX")
        self.assertTrue(h.is_circuit_open("DEX"))
    def test_graves_act(self):
        h = HiddenState(embedding={})
        h.update(LoopResult(loop=1,mode="exploration",active_agents=[],contributions=[],
            halt_prob=0.3,cumulative=0.0,quality_score=0.7,conflicts=[],halted=False), 1.0)
        self.assertAlmostEqual(h.remainder, 0.74, places=2)


class TestNeuralLayers(unittest.TestCase):
    def test_l10_conflict(self):
        l10 = L10_ACCLayer(CONFLICT_PAIRS)
        conflicts, tension = l10.process(["DEX","ARIA","ORION"])
        self.assertIn(("DEX","ARIA"), conflicts)
        self.assertGreater(tension, 0)

    def test_l11_cascade_auth(self):
        l11 = L11_CerebellarLayer()
        risks, files = l11.process("fix broken auth login", "bug")
        self.assertTrue(any("auth" in r or "Cascade" in r for r in risks))

    def test_l12_reframes(self):
        l12 = L12_DefaultModeLayer()
        frames = l12.process("fix broken login", "bug")
        self.assertGreater(len(frames), 0)

    def test_l16_threshold_calibration(self):
        l16 = L16_InsularLayer(MEMORY_DB)
        threshold, familiarity = l16.process("bug", 0.0, 0.99)
        self.assertGreaterEqual(threshold, 0.98)
        self.assertLessEqual(threshold, 0.999)

    def test_neural_bundle_pre(self):
        bundle = NeuralLayerBundle(MEMORY_DB, CONFLICT_PAIRS)
        out = bundle.process_pre_loop("fix broken login", "bug", 0.2, ["DEX","ARIA","QUINN"])
        self.assertIn("L16", out.active_layers)
        self.assertGreater(out.dynamic_threshold, 0.97)


class TestChaos(unittest.TestCase):
    def test_parse_critical(self):
        text = ("VIOLATED_PRINCIPLE: 1\nFLAW: addresses symptom not root\n"
                "SEVERITY: CRITICAL\nCONFIDENCE: 0.92\n"
                "REVISED_SYNTHESIS: fix the underlying session management")
        r = _parse_critique(text)
        self.assertEqual(r.violated_principle, 1)
        self.assertEqual(r.severity, "CRITICAL")
        self.assertTrue(r.triggered_revision)
        self.assertIn("symptom", r.flaw)

    def test_parse_none(self):
        text = "VIOLATED_PRINCIPLE: NONE\nFLAW: none\nSEVERITY: NONE\nCONFIDENCE: 0.95"
        r = _parse_critique(text)
        self.assertFalse(r.triggered_revision)
        self.assertEqual(r.severity, "NONE")


class TestConflict(unittest.TestCase):
    def test_detect(self):
        cd = ConflictDetector()
        self.assertIn(("DEX","ARIA"), cd.detect(["DEX","ARIA","ORION"]))
    def test_v6_new_conflicts(self):
        cd = ConflictDetector()
        self.assertIn(("TESLA","NEWTON"), cd.detect(["TESLA","NEWTON"]))
        self.assertIn(("PROMETHEUS","LOGOS"), cd.detect(["PROMETHEUS","LOGOS"]))


class TestAgentPool(unittest.TestCase):
    def test_demo(self): self.assertFalse(AnthropicAgentPool(demo=True).available)
    def test_33_agents_tiered(self):
        self.assertIn("claude-opus", AGENT_MODEL_TIER["TESLA"])
        self.assertIn("claude-opus", AGENT_MODEL_TIER["NEWTON"])
        self.assertIn("claude-haiku", AGENT_MODEL_TIER["SOCRATES"])
        self.assertIn("claude-sonnet", AGENT_MODEL_TIER["PROMETHEUS"])


class TestPipeline(unittest.TestCase):
    def setUp(self): self.pl = AILEXMythosPipeline(demo=True)
    def test_version(self): _,_,c = self.pl.process("fix bug"); self.assertEqual(c.version,"6.0.0")
    def test_run(self):
        p,h,c = self.pl.process("fix broken login")
        self.assertGreater(c.final_confidence, 0.90)
        self.assertIn("ORION", c.agents_activated)
    def test_demo_no_api(self): _,_,c = self.pl.process("deploy"); self.assertFalse(c.real_api)
    def test_json(self):
        p,h,c = self.pl.process("add tests")
        data = json.loads(self.pl.report(p,h,c,fmt="json"))
        self.assertIn("prelude", data); self.assertIn("coda", data)
    def test_concise(self):
        p,h,c = self.pl.process("fix bug")
        out = self.pl.report(p,h,c,fmt="concise")
        self.assertIn("AILEX-MYTHOS",out); self.assertNotIn("\n",out)
    def test_tiered_routing(self):
        self.assertIn("opus",    AGENT_MODEL_TIER["DEX"])
        self.assertIn("opus",    AGENT_MODEL_TIER["CHAOS"])
        self.assertIn("haiku",   AGENT_MODEL_TIER["QUINN"])
        self.assertIn("sonnet",  AGENT_MODEL_TIER["ORION"])
    def test_33_agents_in_affinity(self):
        all_agents = set(a for agents in DOMAIN_AFFINITY.values() for a in agents)
        self.assertIn("TESLA", all_agents)
        self.assertIn("PROMETHEUS", all_agents)
        self.assertIn("SOCRATES", all_agents)
    def test_memory_records(self):
        before = self.pl.memory.conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        self.pl.process("add dark mode")
        after  = self.pl.memory.conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        self.assertGreater(after, before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
