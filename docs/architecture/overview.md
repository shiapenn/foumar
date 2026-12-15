# Architecture overview

```
coding agent ──stdio──▶ foumar_mcp ──▶ foumar_core ◀── foumar_providers (Phase 2)
GitHub Actions ──CLI/pytest──────────▶ foumar_core
                                          │ StorageBackend
                                          ▼
                             user data root: local dir | private git branch
```

| Module | Does | Must not |
| --- | --- | --- |
| `foumar_core.schemas` | Config, report, evidence and verdict models | Do I/O |
| `foumar_core.graders` | Deterministic `[CODE]` checks returning evidence | Call an LLM, or write files |
| `foumar_core.storage` | The only reader/writer of the data root | Know what a report means |
| `foumar_mcp` | Tool and Skill exposure | Contain grading logic |
| `foumar_core.interfaces` | `Judge`, `QueryGenerator`, `GapAnalyzer` protocols; load a plugin only when named | Depend on any private package |
| `foumar_providers` | One adapter per platform, gated by a terms record | Enable itself without that record |

Check results are `pass`, `fail`, `info` or `unverified`. `unverified` is never counted as `pass` or placed in a denominator.
