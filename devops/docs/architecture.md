# Architecture

## Why this repo exists

AI becomes operationally useful when engineering knowledge is packaged into reusable, contract-bound skills. This repo is an open-source library of those skills, designed to encode operational knowledge for an engineering team rather than rely on ad-hoc prompts. The skills here are built for real DevOps workflows: infrastructure review, deployment gating, log triage, and similar operational tasks where a hallucinated answer has consequences.

## agentskills.io conformance

Skills in this repo follow the [agentskills.io specification](https://agentskills.io/specification). The spec defines the base frontmatter schema, the optional `metadata` block, and the load model (metadata → body → optional subdirectories). This repo layers 8 required `metadata` fields on top of the spec (see `docs/SKILL_CONTRACT.md`).

The agentskills.io spec is a *skill* spec, not a *repository* spec. The composition of shared context, policies, and examples alongside spec-compliant skill directories is therefore conformant — this repo adds structure around skills, not inside them.

## The 4 layers

The repo is organized into four layers:

- **`skills/`** — agentskills.io-compliant skill directories. Each contains `SKILL.md` and optional subdirectories.
- **`shared-context/`** — cross-skill operational context: system architecture, environment definitions, naming conventions. Loaded alongside skill bodies.
- **`policies/`** — named governance policies referenced by skills via `metadata` fields. Skills point to policies; policies live here.
- **`examples/`** — end-to-end usage walkthroughs showing how skills compose in real workflows.

```
┌────────────────────────────────────────────────────────┐
│ Skills (skills/<name>/SKILL.md + references/scripts/)  │
│   ↑ uses                            ↑ enforces        │
│ Shared context (shared-context/)    Policies (policies/)│
│                                                        │
│ Reference walkthroughs: examples/                      │
└────────────────────────────────────────────────────────┘
```

## Progressive disclosure

The agentskills.io load model operates in three stages:

1. **Metadata** (~100 tokens) — loaded when the agent scans available skills. Enough to decide whether to activate a skill.
2. **`SKILL.md` body** — loaded on activation. Contains the full instruction set.
3. **`references/`, `scripts/`, `assets/`** — loaded on demand, only when the skill body explicitly calls for them.

The `metadata.requires-context` field is an extension of stage 1: it lists paths to `shared-context/*.md` files. Those files are loaded together with the skill body at stage 2, not deferred to stage 3. This ensures the agent has environment and naming context available before executing the first step.

## Audit log format

The `audit-skill-usage` skill (ships v1.0) consumes structured log entries produced by skill invocations. Log entries must conform to this schema:

```yaml
timestamp: 2026-05-07T11:51:00Z
skill: analyze-tf-plan
version: 0.1.0
environment: prod
approval-recorded-by: "@amritmalla"
blast-radius-claimed: none
outcome: success | escalation | error
```

Fields are mandatory. `outcome` is one of `success`, `escalation`, or `error`. Log entries are append-only; do not modify entries after writing.

## Out of scope at v0.1

The following were considered and explicitly deferred:

- **Structured `inputs`/`outputs` schemas in skill metadata.** The current contract carries no formal input/output types. Adding them requires agreeing on a schema language and validation tooling.
- **Enumerated `failure-modes` field in skill metadata.** Useful for audit correlation, but the value is low until more skills exist to establish patterns.

Both are deferred to v0.5 review per `docs/SKILL_CONTRACT.md` (note: the contract doc does not yet say this — both will be added when v0.5 is being scoped).
