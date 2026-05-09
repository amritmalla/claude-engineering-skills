# Skill Design — `analyze-yaml`

**Date:** 2026-05-09
**Skill:** `analyze-yaml`
**Bucket:** Foundational (ships in v0.1, before Article 1)
**Status:** Approved (brainstorming complete; implementation plan pending)
**Repo:** `claude-devops-skills`

---

## 1. Purpose

A Kubernetes YAML validator. The skill takes a K8s manifest (raw text or a file path) and returns structured findings about schema violations, operational convention violations, and security smells.

This is a foundational skill in the `claude-devops-skills` repo: it is invoked directly by engineers reviewing manifests, and called by per-domain skills (e.g., `audit-helm-chart`, `diagnose-rollout`) that need a baseline manifest analysis before applying their own logic.

## 2. Job Framing — Validator (not Explainer or Auditor)

The skill performs schema + convention validation against a known dialect. It does NOT:

- Translate YAML into prose (that overlaps with the agent's general capability — no skill needed).
- Run a full opinionated audit (that's the per-domain skills' job — `audit-helm-chart`, `inspect-pod-security`).
- Generate or patch YAML.

Keeping the skill focused as a validator avoids competing with the per-domain skills it underpins.

## 3. Dialect Strategy — Open-Ended via Dialect Hint

The skill detects dialect from manifest content (`apiVersion` + `kind` for K8s) and applies the matching ruleset.

**v0.1 supports:** Kubernetes manifests only.

**Architecture supports adding** (per article schedule, not v0.1):
- Helm values (Article 4)
- GitHub Actions workflows (later)
- Other dialects as `references/dialects/<name>.md` files

Unsupported dialects produce a single `INFO` finding directing the caller to the relevant per-domain skill (or stating "no skill yet"). The skill never silently fails on unknown YAML.

## 4. Output Shape — Structured Markdown

Output is markdown with predictable section structure, readable for humans and parseable for downstream skills.

```markdown
## Errors
- **rule-name** at `spec.template.spec.containers[0].image` — uses `latest` tag, breaks reproducibility. Fix: pin to an explicit version.

## Warnings
- **rule-name** at `<jsonpath>` — <one-line problem>. Fix: <one-line fix>.

## Suggestions
- **rule-name** at `<jsonpath>` — <observation>.

## Summary
N errors, M warnings, K suggestions.
```

Each finding has four parts: **rule name**, **JSONPath location**, **one-line problem**, **one-line fix** (suggestions omit the fix).

### Severity Ladder

| Severity | Section | Meaning |
|---|---|---|
| `ERROR` | `## Errors` | Schema violation OR definite operational hazard. Manifest will fail to apply, or will apply but cause production damage. |
| `WARN` | `## Warnings` | Convention violation or operational smell. Manifest applies cleanly but creates technical debt or hidden risk. |
| `INFO` | `## Suggestions` | Observation only, not actionable. Includes the unsupported-dialect notice. |

A small number of rules promote `WARN` → `ERROR` when the manifest targets `prod` (e.g., missing PodDisruptionBudget is a smell in dev, a hazard in prod). The skill detects `prod` from `metadata.namespace` containing the literal substring `prod` OR a top-level label `Environment: prod` per `shared-context/naming-conventions.md`. If neither signal is present, the skill treats the manifest as non-prod.

Structured JSON output is **deferred to v0.5** along with the broader `outputs`-schema evolution noted in the repo design spec section 2.

## 5. File Layout

```
claude-devops-skills/skills/analyze-yaml/
├── SKILL.md                                # ≈ 150 lines: dispatch + output contract
└── references/
    ├── severity-ladder.md                  # ERROR / WARN / INFO definitions + examples
    └── dialects/
        └── kubernetes.md                   # K8s ruleset (schema + conventions + security)
```

The body of `SKILL.md` stays slim by design. Detail lives in `references/`, loaded on demand per the agentskills.io progressive-disclosure model.

## 6. Frontmatter

```yaml
---
name: analyze-yaml
description: Validates Kubernetes YAML manifests against schema, operational
  conventions, and security checks. Returns structured findings ranked by severity.
  Use when reviewing a manifest before apply, during code review, or when
  triaging an unknown manifest before applying it.
license: Apache-2.0
metadata:
  mode: read-only
  blast-radius: none
  approval: none
  environments: [dev, staging, prod]
  escalation: |
    If the manifest's apiVersion/kind is not in the supported set, return a
    single INFO finding stating the dialect is unsupported and recommend the
    relevant per-domain skill (e.g. audit-helm-chart for Helm values).
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context:
    - shared-context/naming-conventions.md
allowed-tools: Read
---
```

All 8 contract metadata fields populated. The skill is `read-only` with `blast-radius: none` — no approval gate needed. The escalation rule covers the unsupported-dialect case.

`requires-context` includes only `naming-conventions.md` because that's the one shared-context file with rules the validator actually applies (the `<env>-<service>-<resource>` naming pattern). `aws-environments.md` and `system-architecture.md` are about infra topology and the application — not relevant to YAML structure validation.

`allowed-tools` is `Read` — the skill reads YAML from disk or from the provided text. No shell, no scripts.

## 7. SKILL.md Body Structure

The body covers (in order):

1. **When to invoke** — three trigger conditions: pre-apply review, code review, unknown-YAML triage.
2. **Dialect detection** — read top-level `apiVersion` and `kind`; if both present and `apiVersion` matches a known K8s API group, dialect is `kubernetes`. Else, emit the unsupported-dialect INFO and stop.
3. **Reference dispatch** — for `kubernetes`, load `references/dialects/kubernetes.md` and apply each rule.
4. **Output contract** — exact markdown format, linked to `references/severity-ladder.md`.
5. **Naming convention check** — explicitly references `shared-context/naming-conventions.md` for the `<env>-<service>-<resource>` rule and for required tags.
6. **What this skill is NOT** — disclaims Helm values, GH Actions, generic YAML linting; points to future skills.

Target length: ≈ 150 lines. Hard cap: 500 lines per agentskills.io spec.

## 8. `references/dialects/kubernetes.md` — The Rulebook

Three sections, each enumerating concrete rules:

### Schema rules (`ERROR` severity)
- Required fields per kind (e.g., `spec.replicas` for `Deployment`, `spec.selector` matches pod template labels).
- Allowed enums (e.g., `spec.strategy.type`).
- Type checks (e.g., `spec.replicas` is integer).

### Conventions rules (`WARN`, some promote to `ERROR` in prod)
- Resource `requests` and `limits` set on every container.
- Liveness and readiness probes set.
- Image tag is not `latest` (`ERROR` always).
- `replicas >= 2` for `Deployment` in prod (`ERROR` in prod, `WARN` otherwise).
- PodDisruptionBudget exists for prod-namespaced workloads (`WARN` in prod).
- Resource names follow `<env>-<service>-<resource>` per `shared-context/naming-conventions.md`.
- Required tags from `naming-conventions.md` are present as labels.

### Security rules (`ERROR` for hard violations, `WARN` for smells)
- `securityContext.privileged: true` (`ERROR`).
- Container runs as root (`runAsUser` unset or `0`) (`ERROR` in prod, `WARN` elsewhere).
- `hostPath` volume mounts (`ERROR`).
- `capabilities.add` non-empty (`WARN`, lists which caps).
- `securityContext` block missing entirely on a container (`WARN`).

Each rule is documented with: rule name, severity, what it catches, JSONPath of the relevant manifest location, suggested fix template.

The rulebook is the canonical document — when humans disagree about a finding, this file is the source of truth.

## 9. `references/severity-ladder.md` — The Output Contract

Defines the three severity levels with one worked example each. This file is the contract that downstream skills (`audit-helm-chart`, `diagnose-rollout`, etc.) rely on when they invoke `analyze-yaml` and parse its output.

### Worked examples
- `ERROR`: image uses `latest` tag.
- `WARN`: container has no `livenessProbe`.
- `INFO`: dialect is unsupported (Helm values detected); recommend `audit-helm-chart`.

## 10. Out of Scope (v0.1)

Explicit deferrals:

- **Helm values dialect** — deferred to Article 4 / `audit-helm-chart` (which will *call* `analyze-yaml` for any underlying manifests it processes).
- **GitHub Actions dialect** — deferred; no article currently scoped for it.
- **Generic structural-only mode** — intentionally not added. A "fallback" mode that does only YAML well-formedness is not useful enough to justify the surface; the agent's general YAML parsing covers that.
- **Auto-fix / patch generation** — the skill suggests fixes, never applies them. Consistent with `mode: read-only`.
- **JSON/structured output** — deferred to v0.5 along with the broader `outputs`-schema evolution.

## 11. Acceptance Criteria

The skill is complete when:

1. `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/analyze-yaml` returns `OK: analyze-yaml`.
2. `SKILL.md` body is ≤ 500 lines.
3. `references/dialects/kubernetes.md` enumerates at least: 3 schema rules, 5 convention rules, 3 security rules.
4. `references/severity-ladder.md` defines all three levels with a worked example each.
5. `metadata.requires-context` paths all resolve.
6. The unsupported-dialect escalation path is documented in the body and mirrors `metadata.escalation`.

---

*End of design document.*
