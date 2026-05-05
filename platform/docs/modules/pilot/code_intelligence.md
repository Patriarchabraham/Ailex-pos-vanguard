# Code Intelligence Modules

## ASTAnalyzer — `ast_analyzer.py`

Structural code analysis without running the code.

```python
from ailex_pilot import ASTAnalyzer

analyzer = ASTAnalyzer()

# Single file
report = analyzer.analyze_file("src/auth.py")
print(f"Lines: {report.lines}")
print(f"Dead code: {report.dead_code}")
print(f"Issues: {report.issues}")
print(analyzer.format_report(report))

# Full project
reports = analyzer.analyze_project("./src")

# Cross-file dead code detection
dead = analyzer.find_dead_code(reports)
for func_name, file_path in dead:
    print(f"  Unused: {func_name} in {file_path}")
```

**Supported:** Python (stdlib `ast`), TypeScript/JavaScript (regex)
**Detects:** functions, classes, imports, cyclomatic complexity, dead code, syntax errors

---

## ComplexityAnalyzer — `complexity.py`

Code complexity metrics with grades A–F.

```python
from ailex_pilot import ComplexityAnalyzer

analyzer = ComplexityAnalyzer()

# Project metrics
metrics = analyzer.analyze_project(".")
print(analyzer.format_project(metrics))
# Complexity Report: 45 files | 12,340 LOC | 287 functions
# Avg complexity: 3.2 (A) | Max: 18
# Hotspots:
#   C CC=18  src/auth.py:45 validate_token()
#   B CC=11  src/api.py:120 handle_request()

# Single file
fm = analyzer.analyze_file("src/auth.py")
for func in fm.functions:
    print(f"  {func.grade} CC={func.cyclomatic:2d} {func.name}()")
```

**Metrics:** Cyclomatic complexity, Cognitive complexity, LOC/LLOC/blank/comment, Maintainability Index (0–100)
**Grades:** A (≤5) B (≤10) C (≤20) D (≤30) E (≤50) F (>50)

---

## SemanticCodeSearch — `code_search.py`

Find code by meaning, not just text matching.

```python
from ailex_pilot import SemanticCodeSearch

search = SemanticCodeSearch()

# Index project (do once, persists to SQLite)
count = search.index_project("./src")
print(f"Indexed {count} functions")

# Search by description
results = search.search("handle user authentication", top_k=5)
for r in results:
    print(f"  {r.score:.2f}  {r.file}:{r.line}  {r.symbol}()")
    print(f"  → {r.snippet[:80]}")

print(search.format_results(results, "handle user authentication"))
```

**Upgrade path:** Installs `sentence-transformers` automatically if available for semantic embeddings; falls back to Jaccard similarity.

---

## DependencyAnalyzer — `dependency_graph.py`

Import graph, circular dependencies, coupling analysis.

```python
from ailex_pilot import DependencyAnalyzer

analyzer = DependencyAnalyzer()
report   = analyzer.analyze("./src")

print(analyzer.format_report(report))
# Dependency Analysis: 45 modules
#   Circular deps:  2
#   Max depth:      8
#   Orphan modules: 3
#
# Circular dependencies (fix these):
#   ⟳ auth.utils ↔ auth.models
#
# Most depended on (high coupling risk):
#    12 importers — config
#     8 importers — database

# Mermaid.js diagram (paste into mermaid.live)
print(report.mermaid)

# Save as HTML diagram
from ailex_vision import DiagramGenerator
dg = DiagramGenerator(client=anthropic_client)
result = dg.from_description(report.mermaid, kind="architecture")
print(f"Diagram: {result.saved_path}")
```

---

## SecurityScanner — `security.py`

SAST + secret detection + dependency CVE scanning. No external services.

```python
from ailex_pilot import SecurityScanner

scanner = SecurityScanner()
report  = scanner.scan_project("./src")

print(scanner.format_report(report))
# Security Scan: 45 files | score=94%
# SECRETS (fix immediately):
#   🔴 src/config.py:23 — Anthropic API key
# SAST Issues:
#   🔴 src/api.py:67 — subprocess shell=True — injection risk
#   🟡 src/auth.py:34 — MD5 — weak hash for passwords
# Dependency CVEs:
#   🟠 requests: CVE-2023-32681 — high

# Scan a single file
from ailex_pilot.security import SecurityScanner as SS
issues = SS()._scan_secrets("src/config.py", open("src/config.py").read())
```

**Secret patterns:** Anthropic, OpenAI, GitHub tokens, AWS keys, MongoDB/PostgreSQL URIs, RSA private keys, hardcoded passwords, Slack/Replicate tokens

**SAST patterns:** `eval()`, `os.system()`, `subprocess shell=True`, `pickle.loads()`, `innerHTML=`, SQL injection, weak hashes (MD5/SHA1), SSL verification disabled

---

## CodeQualityGate — `code_quality.py`

Run linters as post-generation quality gates.

```python
from ailex_pilot import CodeQualityGate

gate = CodeQualityGate()

# Check Python
result = gate.check_python("""
def login(user, password):
    return db.query(f"SELECT * FROM users WHERE user='{user}'")
""")
print(gate.format_result(result))
# ✗ pylint: score=40%
#   ⚠ SQL injection: string formatting in query

# Check TypeScript
result = gate.check_typescript(ts_code, cwd="./frontend")

# Check in TDD loop (automatic)
from ailex_pilot import TDDLoop, CodeExecutor, PilotPipeline
tdd = TDDLoop(PilotPipeline(), CodeExecutor())
result = tdd.run("write email validator", language="python")
```
