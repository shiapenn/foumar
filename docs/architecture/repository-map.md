# Repository map

Paths marked *planned* do not exist yet; the named task creates them.

## `foumar/` (public-bound)

```
foumar/
├── AGENTS.md  .agents/  scripts/        exist
├── .github/workflows/                   planned T000   Foumar's own CI
├── pyproject.toml                       planned T000
├── skills/<name>/SKILL.md               planned T401 (init, entity-judge, remediate); Phase 2 (query-gen, competitor-gap)
├── src/foumar_core | foumar_mcp | foumar_providers
├── evals/run_capability.py              planned Phase 2
├── tests/regression/test_regression.py  planned T302
├── templates/                           planned T302   workflows, example config, report notebook
└── docs/
```

`skills/` is packaged into the wheel by the build configuration.

## Where the v2.0 components are

| v2.0 path | Public `foumar/` | Private `foumar-lab/` |
| --- | --- | --- |
| `skills/foumar-init.md` | `skills/foumar-init/SKILL.md` | |
| `skills/foumar-entity-judge.md` | `skills/foumar-entity-judge/SKILL.md` (baseline rubric) | `algorithms/skills/foumar-entity-judge/` (tuned) |
| `skills/foumar-remediate.md` | `skills/foumar-remediate/SKILL.md` | |
| `skills/foumar-query-gen.md` | `skills/foumar-query-gen/SKILL.md` (baseline) | `algorithms/skills/foumar-query-gen/` (tuned) |
| `skills/foumar-competitor-gap.md` | `skills/foumar-competitor-gap/SKILL.md` (baseline) | `algorithms/skills/foumar-competitor-gap/` (tuned) |
| `evals/datasets/` | synthetic examples only, `tests/fixtures/` | `data/datasets/` |
| `evals/notebooks/` | `templates/notebooks/` (users' report plots) | `notebooks/` (judge tuning) |
| `evals/test_regression.py` | `tests/regression/test_regression.py` | |
| `evals/run_capability.py` | `evals/run_capability.py` (takes a dataset path) | |

## `foumar-lab/` (private)

```
foumar-lab/
├── data/datasets/   data/calibration/
├── models/          model profiles (provider, pinned model, parameters)
├── algorithms/      tuned graders, query generation, gap analysis, tuned Skills
├── notebooks/  scripts/
└── docs/            specification, decisions, owner review, labelling guide
```

## End user's project

```
their-project/
├── foumar.config.json     committed by them; no secrets
└── .foumar/               reports, probes, cache; ignores itself
```
