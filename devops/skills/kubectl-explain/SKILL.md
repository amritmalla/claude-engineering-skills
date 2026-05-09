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

# `kubectl-explain`

A `kubectl` output triager. Given raw `kubectl` CLI output (the result of `kubectl get`, `kubectl describe`, or `kubectl get events`), produce a structured report of recognized K8s failure modes — ranked by severity, annotated with the affected resource(s).

## When to invoke

- **Pod or deployment status review** — after running `kubectl get pods` (or similar) and seeing entries with non-Running statuses.
- **Suspicious kubectl output** — when an output looks wrong but the engineer is not sure what is wrong.
- **Unfamiliar cluster triage** — when working with someone else's cluster and a `kubectl get pods -A` produces a wall of mixed states.

Do NOT invoke this skill for:

- Root-cause hypothesis generation. Use `propose-remediation` (Article 6) — and read the Operational Reality section in that article first.
- Manifest validation (declared state). Use `analyze-yaml`.
- Rollout-specific deep diagnosis. Use `diagnose-rollout` (Article 4 bucket) once it ships.
- Pod security audit. Use `inspect-pod-security` (Article 4 bucket) once it ships.
- Educational explanation of `kubectl` output for onboarding — the model can do that without a skill.

## Inputs

- A `kubectl` output as raw text, OR
- A path to a `.txt` / `.log` file containing the output.

The skill works with three output shapes (auto-detected):

- `kubectl get <resource>` — table output with `NAME`/`STATUS`/`READY` columns.
- `kubectl describe <resource>` — verbose multi-section output starting with `Name: <value>`.
- `kubectl get events` (typically with `--sort-by=.lastTimestamp`) — events table with `LAST SEEN`/`TYPE`/`REASON` columns.

## Workflow

1. **Shape detection.** Inspect the input:
   - If the first non-blank line contains `LAST SEEN` AND `TYPE` AND `REASON` → shape is `events`.
   - Else if the first non-blank line is `Name: <value>` → shape is `describe`.
   - Else if the input has a header row containing `NAME` and at least one of `STATUS` / `READY` → shape is `get`.
   - Else → emit a single `unsupported-shape` finding under `## Unsupported` per the escalation rule and stop.
2. **Pattern scan.** Load `references/patterns.md`. For each pattern in the catalog, apply its match logic to the parsed input.
   - For inputs over ~5,000 lines that arrived as a file path, prefer using `Grep` to pre-filter candidate lines per pattern's match logic rather than loading the full file into context.
   - Record: matching resource refs (`pod/<name>`, `deployment/<name>`, etc.), total count.
3. **Render output.** Use the exact format below.

## Output format

Always emit exactly four sections, in this order, even when a section has no entries.

```markdown
## Critical Signals
- **<pattern-name>** at `<resource-ref>` ×N — <description>.

## Notable Signals
- **<pattern-name>** at `<resource-ref>` ×N — <description>.

## Informational
- **<pattern-name>** at `<resource-ref>` ×N — <description>.

## Summary
N critical, M notable, K informational findings. Shape detected: <get|describe|events>.
```

When a section has no findings, emit:

```markdown
## Critical Signals
None.
```

When the input does not match any of the three shapes, emit a single section instead of the four:

```markdown
## Unsupported
- **unsupported-shape** at `<root>` — input did not match any of get/describe/events shapes. <Detected shape: brief description.> Recommended: paste the output of `kubectl get`, `kubectl describe`, or `kubectl get events`.
```

When `N == 1`, the `×N` may be omitted for readability. When matches span multiple resources, list the first 3 resource refs in the description and append `… and N more`.

## Edge cases

The skill emits a single INFO finding (or `## Unsupported` section) and stops in these cases:

- **Empty input** — emit `unsupported-shape` with description "the input is empty".
- **Non-kubectl text** — emit `unsupported-shape` per shape detection step 1.
- **No patterns matched** — emit `no-issues-detected` under `## Informational` with description "input was processable, no catalog patterns matched". Do NOT invent patterns.

These markers are documented in `references/patterns.md` under the "Edge case markers" section.

## What this skill is NOT

- A diagnoser. Findings are pattern matches, not causes. See `propose-remediation` for root-cause hypotheses.
- A manifest validator. For YAML you wrote, use `analyze-yaml` (which validates declared state). This skill triages live state.
- A rollout deep-diagnoser. The `rollout-stuck` pattern surfaces the symptom; `diagnose-rollout` (Article 4) drills into rollout-specific causes.
- A pod security auditor. See `inspect-pod-security` (Article 4) for that.

## References

- Output contract and severity definitions: `references/severity-ladder.md`.
- The full pattern catalog: `references/patterns.md`.
