"""v6 — Tests"""
from __future__ import annotations
import unittest
from .pipeline import AILEXv6Pipeline, _decode, VERSION
from .config   import V6Config
from .constitutional_critic import _parse_critique, _extract_synthesis_confidence
from .hierarchical_teams    import _parse_confidence, SPECIALIST_DEFS, run_all_teams
import asyncio


class TestPreludeV6(unittest.TestCase):
    def test_bug_domain(self):
        p = _decode("fix broken login")
        self.assertEqual(p.domain, "bug")

    def test_vague_high_ambiguity(self):
        p = _decode("make it better")
        self.assertGreater(p.ambiguity, 0.5)

    def test_secondary_domains(self):
        p = _decode("fix performance bug in auth")
        self.assertIn(p.domain, ("bug", "performance", "security"))
        self.assertGreater(len(p.secondary), 0)

    def test_portuguese_lang(self):
        p = _decode("analize cada linha de código e aplique")
        self.assertEqual(p.lang, "pt")


class TestConstitutionalCritic(unittest.TestCase):
    def test_parse_critical(self):
        text = "VIOLATED_PRINCIPLE: 3\nFLAW: Synthesis ignores rollback scenario.\nSEVERITY: CRITICAL\nCONFIDENCE: 0.91"
        r = _parse_critique(text)
        self.assertEqual(r.severity, "CRITICAL")
        self.assertEqual(r.violated_principle, 3)
        self.assertAlmostEqual(r.confidence, 0.91)

    def test_parse_none(self):
        text = "VIOLATED_PRINCIPLE: NONE\nFLAW: No flaw found.\nSEVERITY: NONE\nCONFIDENCE: 0.95"
        r = _parse_critique(text)
        self.assertIsNone(r.violated_principle)
        self.assertEqual(r.severity, "NONE")

    def test_confidence_extraction(self):
        self.assertAlmostEqual(_extract_synthesis_confidence("CONFIDENCE: 0.88"), 0.88)
        self.assertEqual(_extract_synthesis_confidence("no confidence"), 0.78)

    def test_confidence_clamp_high(self):
        self.assertEqual(_extract_synthesis_confidence("CONFIDENCE: 1.50"), 0.97)


class TestHierarchicalTeams(unittest.TestCase):
    def test_parse_confidence_valid(self):
        self.assertAlmostEqual(_parse_confidence("CONFIDENCE: 0.82"), 0.82)

    def test_parse_confidence_missing(self):
        self.assertEqual(_parse_confidence("no conf here"), 0.72)

    def test_all_leads_have_specialists(self):
        expected = {"DEX","QUINN","ARIA","UMA","NOVA","KAI","FELIX","ZARA","DARA","RIVER"}
        self.assertEqual(set(SPECIALIST_DEFS.keys()), expected)

    def test_each_lead_has_two_specialists(self):
        for lead, specs in SPECIALIST_DEFS.items():
            self.assertEqual(len(specs), 2, f"{lead} should have 2 specialists")

    def test_demo_teams_run(self):
        results = asyncio.run(run_all_teams(
            agents=["DEX","QUINN"],
            request="fix broken login",
            domain="bug",
            context="loop 1",
            client=None,
            model="claude-opus-4-7",
            thinking_budget=2000,
            timeout_s=10.0,
        ))
        self.assertEqual(len(results), 2)
        for r in results:
            self.assertIn(r.lead, ("DEX","QUINN"))
            self.assertEqual(len(r.spec_outputs), 2)
            self.assertGreater(r.confidence, 0.0)
            self.assertFalse(r.used_real_api)


class TestV6Pipeline(unittest.TestCase):
    def setUp(self):
        self.p = AILEXv6Pipeline(demo=True)

    def test_full_run_bug(self):
        r = self.p.process("fix broken login")
        self.assertGreater(r.final_confidence, 0.80)
        self.assertGreater(r.loops_run, 0)
        self.assertGreater(len(r.agents_used), 0)

    def test_demo_flag(self):
        r = self.p.process("deploy to production")
        self.assertFalse(r.real_api)

    def test_version(self):
        r = self.p.process("add unit tests")
        self.assertEqual(r.version, VERSION)

    def test_concise_format(self):
        r = self.p.process("fix typo")
        out = self.p.report(r, fmt="concise")
        self.assertIn("AILEX", out)
        self.assertNotIn("\n", out)

    def test_json_format(self):
        import json
        r   = self.p.process("refactor login")
        out = self.p.report(r, fmt="json")
        data = json.loads(out)
        self.assertIn("domain", data)
        self.assertIn("final_confidence", data)

    def test_token_budget(self):
        cfg = V6Config(max_loops=2, n_experts=2)
        p   = AILEXv6Pipeline(cfg=cfg, demo=True)
        r   = p.process("redesign auth")
        self.assertGreater(r.loops_run, 0)

    def test_critique_present(self):
        r = self.p.process("fix login bug")
        self.assertIn(r.critique_severity, ("NONE", "MINOR", "MAJOR", "CRITICAL", "N/A"))

    def test_portuguese_request(self):
        r = self.p.process("analize cada linha de código e aplique")
        self.assertEqual(r.lang, "pt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
