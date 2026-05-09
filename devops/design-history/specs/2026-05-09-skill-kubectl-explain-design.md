# Skill Design — `kubectl-explain`

**Date:** 2026-05-09
**Skill:** `kubectl-explain`
**Bucket:** Foundational (ships in v0.1)
**Status:** Approved (brainstorming complete)
**Repo:** `claude-devops-skills`

---

## 1. Purpose

A `kubectl` output triager. The skill takes raw `kubectl` CLI output (`get`, `describe`, or `events` shape) and surfaces what's actually wrong with the cluster state shown — pattern-matched against a catalog of well-known K8s failure modes.

This is the fifth foundational lens in the v0.1 catalog. Each foundational skill triages a different input domain:

- `analyze-yaml` validates declared state (manifests).
- `summarize-logs` triages application logs.
- `explain-diff` translates change.
- `generate-rca-summary` assembles RCA documents.
- `kubectl-explain` triages live cluster state from `kubectl` CLI output.

Same triage shape as `summarize-logs` — catalog-driven, severity-ranked findings — applied to a different input domain.

## 2. Job Framing — Output Triager

The skill performs catalog-driven triage. It does NOT:

- Generate root-cause hypotheses. That is `propose-remediation`'s lane (Article 6, the AI-failure-case skill).
- Validate manifests. `analyze-yaml` validates declared state; `kubectl-explain` triages live state.
- Deep-diagnose rollouts. `diagnose-rollout` (Article 4 bucket) does that.
- Audit pod security posture. `inspect-pod-security` (Article 4 bucket) does that.
- Translate `kubectl` output for educational purposes — that is the model's general capability and does not need a skill.

Lane discipline: this skill is a *triager*. Catalog of patterns → severity-ranked findings → stop.

## 3. Input Scope — Three `kubectl` Output Shapes

The skill accepts three kubectl output shapes, auto-detected:

| Shape | Detection rule |
|---|---|
| `events` | first non-blank line contains `LAST SEEN` AND `TYPE` AND `REASON` (the `kubectl get events` table header) |
| `describe` | first non-blank line is `Name: <value>` (the `kubectl describe <resource>` header) |
| `get` | otherwise (assumes generic table output with `NAME`/`STATUS`/`READY` columns from `kubectl get <resource>`) |

When the input matches none of the three shapes (empty, non-kubectl text, etc.), the skill emits a single `unsupported-shape` finding and stops.

Out of scope at v0.1: structured `-o yaml/json` output (overlaps with `analyze-yaml`), node-level (`get nodes`, `top nodes`), `--watch` streaming.

## 4. Output Shape — Mirror `summarize-logs`

Output is markdown with the same predictable section structure as `summarize-logs`. Always four sections, in fixed order, even when a section is empty:

```markdown
## Critical Signals
- **<pattern-name>** at `<resource-ref>` ×N — <one-line description>.

## Notable Signals
- ...

## Informational
- ...

## Summary
N critical, M notable, K informational findings. Shape detected: <get|describe|events>.
```

When a section has no findings, emit `None.`

When the input shape is unsupported, emit a single `## Unsupported` section instead:

```markdown
## Unsupported
- **unsupported-shape** at `<root>` — input did not match any of get/describe/events shapes. <Detected shape: brief description.>
```

### Severity Ladder

Same three levels as `summarize-logs`, applied to cluster state:

| Severity | Section | Meaning for kubectl output |
|---|---|---|
| `CRITICAL` | `## Critical Signals` | Workload is broken right now: `CrashLoopBackOff`, `ImagePullBackOff` / `ErrImagePull`, recent `OOMKilled`, `Pending` > 5 min with no schedulable node, `ContainerCreating` stuck > 5 min, `Failed` job/pod. |
| `NOTABLE` | `## Notable Signals` | Concerning but not down: `Evicted` pods, restart count > 0 and growing, probe failures in events, `Unschedulable` taints, image pull from non-pinned tag, `Terminating` stuck > 1 min. |
| `INFO` | `## Informational` | Context only: recent successful deploys, normal scaling events, expected lifecycle transitions. Includes the `unsupported-shape` and `no-issues-detected` markers. |

### Finding format

Each finding records four parts:

1. **Pattern name** — stable identifier from the catalog (`crashloopbackoff`, `imagepullbackoff`, etc.).
2. **Resource reference** — `pod/<name>`, `deployment/<name>`, `node/<name>`, etc., extracted from the input.
3. **Frequency** — `×N` count when the pattern matches multiple resources in the same input.
4. **Description** — one-line description from the catalog entry.

Format:

```
- **<pattern-name>** at `<resource-ref>` ×N — <description>.
```

When `N == 1`, the `×N` may be omitted for readability. When matches span multiple resources, list the resources in the description (truncate to first 3, then `… and N more`).

## 5. File Layout

```
claude-devops-skills/skills/kubectl-explain/
├── SKILL.md                          # ≈ 150 lines: shape detection + dispatch + output contract
└── references/
    ├── severity-ladder.md            # CRITICAL / NOTABLE / INFO definitions + worked examples
    └── patterns.md                   # catalog of recognized kubectl failure patterns
```

Mirrors `summarize-logs` exactly.

## 6. Frontmatter

```yaml
---
name: kubectl-explain
description: Triages raw kubectl CLI output (get/describe/events) to surface
  recognized K8s failure modes — CrashLoopBackOff, ImagePullBackOff, OOMKilled,
  scheduling failures, probe failures, resource pressure — ranked by severity.
  Use when reviewing pod or deployment status, when a kubectl output looks
  suspicious, or when triaging an unfamiliar cluster state. Does not produce
  root-cause hypotheses — see propose-remediation.
license: Apache-2.0
metadata:
  mode: read-only
  blast-radius: none
  approval: none
  environments: [dev, staging, prod]
  escalation: |
    If the input does not match any supported kubectl output shape (get,
    describe, or events), return a single INFO finding "unsupported-shape"
    describing the detected shape and stop. Do not invent patterns.
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context: []
allowed-tools: Read Grep
---
```

All 8 contract metadata fields populated. Read-only with no blast radius — no approval gate needed.

`requires-context: []` — kubectl output triage is generic.
`allowed-tools: Read Grep` — Read for files; Grep for efficient pattern scanning on large outputs.

## 7. SKILL.md Body Structure

The body covers (in order):

1. **When to invoke** — pod/deploy status review, suspicious kubectl output, unfamiliar cluster triage.
2. **Inputs** — raw kubectl text OR file path.
3. **Shape detection** — the three regexes in §3.
4. **Pattern scan** — load `references/patterns.md`, apply each pattern's match logic.
5. **Output contract** — exact markdown format, linked to `references/severity-ladder.md`.
6. **Edge cases** — empty input, no patterns matched, unsupported shape. Each handled per the escalation rule.
7. **What this skill is NOT** — disclaim hypothesis generation (`propose-remediation`), manifest validation (`analyze-yaml`), rollout diagnosis (`diagnose-rollout`), pod security audit (`inspect-pod-security`).

Target length: ≈ 150 lines. Hard cap: 500 lines per agentskills.io spec.

## 8. `references/patterns.md` — The Catalog

Seven category sections; ~18 patterns. v0.1 ships:

### Pod lifecycle (default `CRITICAL`)
- `crashloopbackoff` — `STATUS=CrashLoopBackOff` in get; or `Back-off restarting failed container` event.
- `oomkilled` — describe shows `Last State: Terminated, Reason: OOMKilled`.
- `failed-pod` — `STATUS=Failed` in get.
- `evicted-pod` — `STATUS=Evicted` (severity: `NOTABLE`).

### Image (default `CRITICAL`)
- `imagepullbackoff` — `STATUS=ImagePullBackOff`; or `Failed to pull image` event.
- `errimagepull` — `STATUS=ErrImagePull`.
- `image-not-found` — describe shows `Failed: ErrImagePull` with `not found` message.

### Scheduling (default `CRITICAL`)
- `pending-no-node` — `STATUS=Pending`; describe events: `0/N nodes are available`.
- `failed-scheduling` — events: `Reason=FailedScheduling`.
- `taints-untolerated` — events: `node(s) had untolerated taint`.

### Probes (default `NOTABLE`)
- `liveness-probe-failed` — events: `Liveness probe failed`.
- `readiness-probe-failed` — events: `Readiness probe failed`.
- `startup-probe-failed` — events: `Startup probe failed`.

### Resources (default `NOTABLE`)
- `insufficient-cpu` — events: `Insufficient cpu`.
- `insufficient-memory` — events: `Insufficient memory`.
- `resourcequota-exceeded` — events: `exceeded quota`.

### Workload health (default `NOTABLE`)
- `replica-mismatch` — get deploy/sts: `READY` column shows `X/Y` where `X<Y`.
- `rollout-stuck` — describe deploy: `Progressing` condition False with reason `ProgressDeadlineExceeded`.

### Edge case markers (default `INFO`)
- `unsupported-shape` — input did not match get/describe/events.
- `no-issues-detected` — input was processable, no catalog patterns matched.

**Total: 18 patterns + 2 edge markers.**

Each pattern in the canonical catalog documents: name, default severity, match logic (regex or column condition), description, one-line suggested next step.

When humans disagree about a finding, this file is the source of truth.

## 9. `references/severity-ladder.md` — The Output Contract

Defines the three severity levels with one worked example each. Mirrors `summarize-logs`'s `severity-ladder.md` in structure (so a future contributor reading both files learns one pattern).

### Worked examples
- `CRITICAL`: a `crashloopbackoff` finding with line numbers and frequency.
- `NOTABLE`: a `liveness-probe-failed` finding showing 3 occurrences.
- `INFO`: an `unsupported-shape` finding for non-kubectl text.

## 10. Out of Scope (v0.1)

Explicit deferrals:

- **Root-cause hypothesis generation** — `propose-remediation` (Article 6).
- **Manifest validation** — `analyze-yaml`.
- **Rollout-specific deep diagnosis** — `diagnose-rollout` (Article 4).
- **Pod security audit** — `inspect-pod-security` (Article 4).
- **Structured `-o yaml`/`-o json` output** — overlaps with `analyze-yaml`; deferred.
- **Node-level (`get nodes`, `top nodes`, `top pods`)** — rarely pasted into triage; deferred.
- **`--watch` streaming output** — deferred.
- **Structured (JSON) output mode** — deferred to v0.5 along with the broader `outputs`-schema evolution.

## 11. Acceptance Criteria

The skill is complete when:

1. `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/kubectl-explain` returns `OK: kubectl-explain`.
2. `SKILL.md` body ≤ 500 lines (target ≈ 150).
3. `references/patterns.md` enumerates at least: 3 Pod lifecycle, 2 Image, 2 Scheduling, 2 Probes, 2 Resources, 1 Workload health pattern. Catalog ships 4/3/3/3/3/2 — exceeds all minimums.
4. `references/severity-ladder.md` defines all three levels (`CRITICAL`, `NOTABLE`, `INFO`) with at least one worked example each.
5. Edge cases (`unsupported-shape`, `no-issues-detected`) are explicitly documented in `SKILL.md` body and `patterns.md`.
6. The skill body explicitly disclaims hypothesis generation (`propose-remediation`), manifest validation (`analyze-yaml`), and rollout diagnosis (`diagnose-rollout`).
7. Three shape-detection rules from §3 are documented in `SKILL.md` body verbatim.

---

*End of design document.*
