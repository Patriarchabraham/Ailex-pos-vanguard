# AILEX Pilot — Module Overview

AILEX Pilot is the production co-pilot layer: 42 modules covering every aspect of software engineering from code analysis to autonomous task execution.

## Module Categories

### Core Infrastructure
| Module | File | Description |
|--------|------|-------------|
| PilotPipeline | `pipeline.py` | Main orchestrator — wraps v6 with all pilot capabilities |
| ProjectReader | `context.py` | Index any codebase: files, symbols, tech stack |
| CodeExecutor | `executor.py` | Run Python/Node/TS/Bash in subprocess with timeout |
| ConversationMemory | `conversation.py` | SQLite multi-turn sessions |
| SecretsManager | `secrets.py` | Load API keys from env/.env/encrypted file |
| ConfigLoader | `config_schema.py` | `.ailex.yml` YAML configuration |

### Code Intelligence
| Module | File | Description |
|--------|------|-------------|
| ASTAnalyzer | `ast_analyzer.py` | Structural analysis: dead code, cyclomatic complexity, symbols |
| ComplexityAnalyzer | `complexity.py` | Cyclomatic + cognitive complexity, maintainability index |
| SemanticCodeSearch | `code_search.py` | Semantic search across codebase (embeddings or Jaccard) |
| DependencyAnalyzer | `dependency_graph.py` | Import graph, circular deps, coupling metrics |
| SecurityScanner | `security.py` | SAST, secret detection (13 patterns), CVE scanning |
| CodeQualityGate | `code_quality.py` | pylint, tsc --noEmit, eslint post-generation |

### Git & Collaboration
| Module | File | Description |
|--------|------|-------------|
| GitIntegration | `git_integration.py` | diff, commit (AILEX co-author), push, PR via gh CLI |
| AutoPRReviewer | `auto_pr_reviewer.py` | Fetch PR diff, AILEX analysis, post review comment |

### Autonomy
| Module | File | Description |
|--------|------|-------------|
| TaskQueue | `task_queue.py` | Persistent task queue with dependency graph |
| LongHorizonPlanner | `planner.py` | Break goals into ordered steps, execute sequentially |
| WorkflowGraph | `graph_workflow.py` | Directed graph state machine, resumable via checkpoints |
| ActionBlocks | `action_blocks.py` | Composable single-responsibility action blocks |
| MultiHypothesisEngine | `multi_hypothesis.py` | Run 3 framings in parallel, synthesize best answer |

### Memory & Learning
| Module | File | Description |
|--------|------|-------------|
| SmartCache | `cache.py` | Semantic cache — reuse outputs for similar requests |
| FeedbackLoop | `feedback.py` | Thumbs up/down calibrates agent routing weights |
| KnowledgeBase | `knowledge_base.py` | SQLite FTS5 team knowledge base |
| MemoryCompressor | `memory_compress.py` | Summarise old sessions to save context window |
| SelfImprover | `self_improve.py` | Analyse failures, generate prompt improvements |
| ABTestingEngine | `self_improve.py` | A/B test agent prompt variants |
| FineTuneExporter | `finetune_export.py` | Export sessions as JSONL fine-tuning data |

### Interface
| Module | File | Description |
|--------|------|-------------|
| AILEXShell | `interactive_shell.py` | REPL with Tab-complete, history, @-directives |
| TUI | `tui.py` | Full Textual TUI for tablet (fallback to shell) |
| StreamingOutput | `streaming.py` | Real-time ORION token streaming |
| FuzzySearch | `fuzzy_search.py` | Fuzzy matching over sessions, files, templates |

### Automation
| Module | File | Description |
|--------|------|-------------|
| FileWatcher | `file_watcher.py` | Watch directory for changes, auto-trigger analysis |
| ProactiveMonitor | `proactive.py` | Background: new commits, security, dead code, tests |
| JobScheduler | `scheduler.py` | Interval, daily, one-shot background jobs |
| Notifier | `notify.py` | Push: Telegram, Slack, desktop, terminal bell |
| WebhookServer | `webhooks.py` | HTTP triggers from GitHub/Slack |

### Prompt & Context
| Module | File | Description |
|--------|------|-------------|
| PromptLibrary | `prompt_templates.py` | 12 built-in templates + custom via .md files |
| DirectiveProcessor | `context_directives.py` | @file @folder @url @git @function @kb @session |
| RoleHandoffManager | `role_handoff.py` | Formal handoff contracts between agents |
| HumanInTheLoop | `human_loop.py` | Approval gates: interactive/auto/callback modes |
| PluginManager | `plugins.py` | Load custom agents from ~/.aiox-core/plugins/ |

### Data & Infrastructure
| Module | File | Description |
|--------|------|-------------|
| DocumentAnalyzer | `docs.py` | PDF, DOCX, TXT content extraction |
| DatabaseAssistant | `database.py` | NL → SQL → execute (SQLite, read-only) |
| ProviderRegistry | `provider_registry.py` | Auto-detect: Anthropic → Ollama → OpenAI |
| CostController | `cost_control.py` | Per-model budget tracking and enforcement |
| AILEXTelemetry | `telemetry.py` | OpenTelemetry traces + Prometheus metrics |
| RetryManager | `retry.py` | Exponential backoff + loop checkpoints |
| TDDLoop | `tdd_loop.py` | Generate → test → fix → iterate until passing |

## Quick Reference

```python
from ailex_pilot import PilotPipeline

# Create pilot
pilot = PilotPipeline(
    project_dir="./my-project",
    session_budget=10.0,
)

# Process a request
result = pilot.process(
    "fix broken login",
    domain="bug",
    run_code=True,
    auto_commit=False,
    include_context=True,
    fmt="full",
)

print(result["report"])
print(result["exec_results"])
print(f"Cost: ${result['cost_usd']}")
print(f"Session: {result['session_id']}")
```
