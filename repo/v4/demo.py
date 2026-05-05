"""v4 — Demo runner"""
from __future__ import annotations
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from v4 import AILEXMythosPipeline, MythosCognitiveConfig

def main():
    # Scan the manipulator-band project if available, otherwise current dir
    project = os.path.expanduser("~/manipulator-band")
    if not os.path.exists(project):
        project = "."

    pipeline = AILEXMythosPipeline(project_root=project, scan_world=True)

    cases = [
        ("fix broken login",                       "full"),
        ("add OAuth login flow to the app",         "full"),
        ("redesign auth for HIPAA compliance",      "full"),
        ("analize cada linha de codigo e aplique",  "full"),
        ("deploy to production please",             "trace_only"),
        ("slow performance on mobile devices",      "concise"),
        ("fix the performance bug in auth security","full"),
        ("make it better",                          "full"),
    ]

    for req, fmt in cases:
        print(f"\n{'═'*72}")
        result = pipeline.process(req, output_format=fmt)
        print(pipeline.report(result, fmt=fmt))

    print(f"\n{'═'*72}")
    print("SESSION MEMORY")
    print(pipeline.memory_summary())

    print(f"\n{'═'*72}")
    print("RUNNING TESTS...")
    import unittest
    loader  = unittest.TestLoader()
    suite   = loader.discover(os.path.dirname(__file__), pattern="tests.py")
    runner  = unittest.TextTestRunner(verbosity=1, stream=sys.stderr)
    result  = runner.run(suite)
    print(f"\nTests: {result.testsRun} run, "
          f"{len(result.failures)} failures, {len(result.errors)} errors",
          file=sys.stderr)
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    sys.exit(main())
