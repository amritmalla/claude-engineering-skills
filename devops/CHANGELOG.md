# Changelog

This changelog doubles as the index for the AI-Augmented DevOps article series. Each release tag accompanies an article (or, for v0.1, frames the series).

## [v0.1] — Unreleased

**Series moment:** Pre-Article 1.

### Added

#### Repo foundation
- Apache-2.0 LICENSE
- `README.md`, `CHANGELOG.md`
- Directory tree: `skills/`, `shared-context/`, `policies/`, `docs/`, `examples/`, `scripts/`

#### Governance documents (`docs/`)
- `SKILL_CONTRACT.md` — required frontmatter + 8 mandatory `metadata` fields
- `GOVERNANCE.md` — maintainer model, versioning, skill lifecycle, breaking-change policy, audit, security
- `CONTRIBUTING.md` — review checklist, lint command, commit conventions
- `architecture.md` — 4-layer model, agentskills.io conformance notes, audit log format

#### Policies (`policies/`)
- `production-approval.md` — when human approval is required
- `destructive-change.md` — no-go list and override mechanism
- `escalation-paths.md` — escalation triggers, channels, skill responsibility

#### Shared context (`shared-context/`) — generic stubs
- `system-architecture.md` — illustrative multi-tier system; forkers replace
- `aws-environments.md` — example dev/staging/prod topology
- `naming-conventions.md` — resource naming pattern, tag conventions, skill name conventions

#### Tooling (`scripts/`, `.github/workflows/`)
- `lint-skill.py` — contract validator (8 metadata fields, semver, allowed enums, requires-context resolution)
- `requirements.txt` — `pyyaml>=6.0`
- `.github/workflows/lint.yml` — CI lint on PR for any change to `skills/` or `scripts/lint-skill.py`

#### 5 foundational skills (`skills/`)
- `analyze-yaml` — Kubernetes manifest validator; schema, conventions, security checks; structured `## Errors` / `## Warnings` / `## Suggestions` / `## Summary` output.
- `summarize-logs` — log triager; auto-detects JSON-lines vs. unstructured; catalog of 17 signals across runtime / HTTP / lifecycle categories; CRITICAL / NOTABLE / INFO severity.
- `explain-diff` — diff translator; auto-detects terraform plan vs. unified diff; tags each change as additive / removal / in-place-modify / replace / rename; never judges risk.
- `generate-rca-summary` — RCA document assembler; takes labeled-block inputs (incident metadata + optional artifacts from `summarize-logs` and `explain-diff`); auto-fills factual sections, scaffolds judgment sections for human input.
- `kubectl-explain` — kubectl output triager (get / describe / events); catalog of 18 patterns across pod lifecycle / image / scheduling / probes / resources / workload health; same CRITICAL / NOTABLE / INFO severity ladder as `summarize-logs`.

#### Examples (`examples/`)
- `sample-deployment.yaml` — deliberately-flawed manifest used by the walkthrough
- `01-using-analyze-yaml.md` — end-to-end walkthrough: clone, invoke, read output, fix one finding

### Lane discipline at v0.1

Every foundational skill explicitly disclaims the responsibilities of its neighbors:

- `analyze-yaml` is not a runtime triager (→ `kubectl-explain`) and not a Helm chart auditor (→ `audit-helm-chart`, Article 4).
- `summarize-logs` is not a diagnoser (→ `propose-remediation`, Article 6) and not a multi-source correlator (→ `correlate-incident-signals`, Article 6).
- `explain-diff` is not a risk auditor (→ `analyze-tf-plan` / `audit-helm-chart`).
- `generate-rca-summary` is not a hypothesis generator (→ `propose-remediation`); judgment sections are scaffolded for human input only.
- `kubectl-explain` is not a deep rollout diagnoser (→ `diagnose-rollout`, Article 4) and not a pod security auditor (→ `inspect-pod-security`, Article 4).

These boundaries are deliberate and load-bearing for the article series.
