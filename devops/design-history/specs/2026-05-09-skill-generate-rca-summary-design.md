# Skill Design — `generate-rca-summary`

**Date:** 2026-05-09
**Skill:** `generate-rca-summary`
**Bucket:** Foundational (ships in v0.1)
**Status:** Approved (brainstorming complete; implementation proceeding directly per user choice — no separate writing-plans pass)
**Repo:** `claude-devops-skills`

---

## 1. Purpose

A structured RCA document generator. The skill takes labeled-block inputs (incident metadata + optional artifacts: log triage, deploy diff, timeline, alert text, config snapshots) and emits a fixed-shape RCA document. Sections that require judgment are scaffolded for human input with prompting questions, never AI-supplied content.

This skill is structurally different from the other foundational skills:

- `analyze-yaml`, `summarize-logs`, `explain-diff` are **input-driven extractors** (validate / triage / translate).
- `generate-rca-summary` is **output-shaped** — its job is to produce a specific document.

This shape change brings hallucination risk: synthesizing prose is exactly where AI fails. The design contains the risk by drawing a hard line between auto-filled (factual) and human-scaffolded (judgment) sections.

## 2. Job Framing — Template-Filler + Investigation Checklist

The skill performs three things and exactly three:

1. **Auto-fill** factual sections from artifacts the caller provides.
2. **Scaffold** judgment sections with `> [!] This section requires human input.` callouts and prompting questions — never AI-supplied content.
3. **Surface gaps** — list optional blocks that were missing in an Investigation checklist section, so reviewers see what evidence is absent.

The skill does NOT:

- Generate root-cause hypotheses. That is `propose-remediation`'s lane (Article 6 bucket — explicitly the AI-failure-case skill).
- Speculate about contributing factors, resolution actions, or prevention.
- Infer content for missing artifacts. A missing block becomes a checklist entry; it never becomes invented prose.

This boundary is the design's whole point. Without it, the skill becomes another AI-failure-case skill.

## 3. Input Contract — Labeled Blocks (Lenient)

The caller provides input as Markdown with named sections. Only `## Incident metadata` is required.

| Block | Source | Required? |
|---|---|---|
| `## Incident metadata` | human-provided | **required** |
| `## Log triage` | output of `summarize-logs`, or manual | optional |
| `## Deploy diff` | output of `explain-diff`, or manual | optional |
| `## Timeline events` | human-provided | optional |
| `## Alert text` | pasted from monitoring | optional |
| `## Config snapshots` | pasted YAML/env | optional |

### `## Incident metadata` schema

```markdown
## Incident metadata
- Title: <one-line incident name>
- Start: <ISO 8601 timestamp>
- End: <ISO 8601 timestamp, or "ongoing">
- Service: <service name>
- Environment: <dev|staging|prod>
- Severity: <SEV-1|SEV-2|SEV-3|SEV-4>
```

### Missing-block behavior

- Missing `## Incident metadata` → skill returns the escalation error and stops. The skill never invents incident metadata.
- Missing optional block → recorded as an entry in the Investigation checklist section. The skill never invents content for the section that block would have supplied.

### Recommended workflow

The skill is designed to compose with the other foundational skills. The recommended workflow is:

1. Run `summarize-logs` on the incident's log output → paste under `## Log triage`.
2. Run `explain-diff` on the deploy diff (terraform plan or git diff) preceding the incident → paste under `## Deploy diff`.
3. Add manual blocks for `## Incident metadata`, `## Timeline events`, `## Alert text`, `## Config snapshots` as available.
4. Invoke `generate-rca-summary` on the assembled labeled-block document.

The skill body documents this workflow explicitly.

## 4. Output Document Structure — 11 Sections

Output is a single Markdown document with these 11 sections in fixed order. Sections are either **auto-filled** from inputs or **scaffolded for human** — never both.

| # | Section | Source |
|---|---|---|
| 1 | `# Incident: <title>` | autofilled from `## Incident metadata` |
| 2 | `## Summary` | autofilled (one paragraph from incident metadata + top critical signals in log triage; never infers cause) |
| 3 | `## Impact` | autofilled (services, duration, severity, user-facing effects if present in metadata) |
| 4 | `## Timeline` | autofilled — merged chronologically from `## Timeline events` + log triage timestamps if present |
| 5 | `## Detection` | autofilled from `## Alert text` if present; otherwise scaffolded as human input |
| 6 | `## Changes in the window` | autofilled from `## Deploy diff` if present; otherwise scaffolded as human input |
| 7 | `## Root cause` | **scaffolded for human** |
| 8 | `## Contributing factors` | **scaffolded for human** |
| 9 | `## Resolution` | **scaffolded for human** |
| 10 | `## Action items` | **scaffolded for human** |
| 11 | `## Investigation checklist` | autofilled — gaps in artifacts (which optional blocks were missing) + suggested follow-ups |

### Honesty markers

Every human-scaffolded section MUST begin with this exact pattern:

```markdown
> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- <question 1>
- <question 2>
- <question 3>

<!-- Write your answer below. Delete this comment when done. -->
```

This pattern is non-negotiable for the four human sections. Honest visibility of what AI provided vs. what humans must fill is exactly the principle the article series is built around.

### Prompting questions per human section

These exact questions ship in `references/output-template.md`:

- **Root cause:**
  - What is the immediate technical cause?
  - What state was the system in when the failure happened?
  - Why did it fail now and not earlier?
- **Contributing factors:**
  - What latent conditions made this incident possible?
  - What recent changes (deploys, config, traffic) preceded the incident?
  - Were any guardrails missing or bypassed?
- **Resolution:**
  - What action restored service?
  - Who took it?
  - When (timestamp)?
- **Action items:**
  - What will prevent this class of failure?
  - Who owns each action?
  - When is it due?

## 5. File Layout

```
claude-devops-skills/skills/generate-rca-summary/
├── SKILL.md                          # ≈ 150 lines: input contract + workflow + reference
└── references/
    └── output-template.md            # full RCA template + prompting questions + worked example
```

Single reference file (mirrors `summarize-logs`'s `signals.md`-only pattern). The input contract specification lives in the SKILL.md body since it's small (~30 lines).

## 6. Frontmatter

```yaml
---
name: generate-rca-summary
description: Assembles a structured RCA document from labeled-block inputs
  (incident metadata + optional artifacts from summarize-logs, explain-diff,
  alert text, timeline events). Auto-fills factual sections; scaffolds
  judgment sections for human input. Use after an incident, when artifacts
  are gathered. Does not generate root-cause hypotheses — see propose-remediation.
license: Apache-2.0
metadata:
  mode: read-only
  blast-radius: none
  approval: none
  environments: [dev, staging, prod]
  escalation: |
    If the input is missing the required "## Incident metadata" block, return
    a single error message and stop. Do not generate an RCA from inference.
    If optional blocks are missing, proceed and record the gaps in the
    Investigation checklist section. Never invent content for missing blocks.
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context: []
allowed-tools: Read
---
```

All 8 contract metadata fields populated. The skill is `read-only` with `blast-radius: none` — no approval gate needed.

`requires-context: []` — RCA assembly is generic.
`allowed-tools: Read` — read the input file if a path is provided. No `Grep` (input is small structured blocks, not bulk text).

## 7. SKILL.md Body Structure

The body covers (in order):

1. **When to invoke** — three triggers: post-incident RCA assembly, postmortem prep, incident-review prep.
2. **Inputs** — the labeled-block input contract (the 6 blocks + the `## Incident metadata` schema).
3. **Recommended workflow** — compose-from-prior-skills (run `summarize-logs` and `explain-diff` first; paste outputs as labeled blocks).
4. **Workflow** — input validation, block parsing, timeline assembly, summary synthesis (factual only), template rendering, investigation checklist build.
5. **Output format** — pointer to `references/output-template.md`.
6. **Honesty principle** — explicit statement that human-scaffolded sections never receive AI content; prompting questions are guidance, not answers.
7. **What this skill is NOT** — disclaim hypothesis generation, multi-incident correlation, auto-extraction from monitoring APIs, RCA template variants.

Target length: ≈ 150 lines. Hard cap: 500 lines per agentskills.io spec.

## 8. `references/output-template.md` — The RCA Template

The full RCA template, rendered as it would appear in output. Auto-filled sections show placeholder content (e.g. `<service-name>`, `<duration>`); human sections show the exact `> [!] ...` callout + prompting questions block.

Includes one worked example at the bottom: a small but complete RCA built from a hypothetical incident's labeled blocks, showing both auto-filled and human-scaffolded sections side-by-side.

When humans disagree about output shape, this file is the source of truth.

## 9. Out of Scope (v0.1)

Explicit deferrals:

- **Root-cause hypothesis generation** — `propose-remediation` (Article 6) owns this. Deliberate boundary.
- **Multi-incident / pattern correlation** — different skill; not in v0.1 catalog.
- **Auto-extraction from raw log files** — caller is expected to run `summarize-logs` first per the recommended workflow.
- **Auto-extraction from monitoring APIs** (PagerDuty, Datadog, etc.) — manual paste only at v0.1.
- **RCA template variants** (postmortem-light, blameless-postmortem-formal, etc.) — single template at v0.1.
- **Output formats other than Markdown** — Markdown only at v0.1.
- **Structured (JSON) output mode** — deferred to v0.5 along with the broader `outputs`-schema evolution.

## 10. Acceptance Criteria

The skill is complete when:

1. `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/generate-rca-summary` returns `OK: generate-rca-summary`.
2. `SKILL.md` body ≤ 500 lines (target ≈ 150).
3. `references/output-template.md` defines all 11 sections in the order documented in §4.
4. The 4 human-scaffolded sections (Root cause, Contributing factors, Resolution, Action items) each contain the `> [!] This section requires human input.` callout and at least 2 prompting questions.
5. The labeled-blocks input contract is documented in `SKILL.md` body with the 6 blocks AND the `## Incident metadata` schema.
6. The skill body explicitly disclaims hypothesis generation and points at `propose-remediation`.
7. The skill body recommends the compose-from-prior-skills workflow.
8. `references/output-template.md` includes one worked example RCA showing both auto-filled and human-scaffolded sections.

---

*End of design document.*
