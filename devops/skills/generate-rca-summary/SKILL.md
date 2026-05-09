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

# `generate-rca-summary`

A structured RCA document generator. Given labeled-block inputs (incident metadata + optional artifacts), produce a fixed-shape RCA in Markdown. Sections that require judgment are scaffolded for human input with prompting questions — AI never supplies their content.

## When to invoke

- **Post-incident RCA assembly** — after an incident has resolved and the team is preparing the postmortem.
- **Postmortem prep** — to give the on-call engineer a structured starting point that contains everything the artifacts have established.
- **Incident-review prep** — before a review meeting, to package the known-facts skeleton so reviewers focus on the human-judgment sections.

Do NOT invoke this skill for:

- Root-cause hypothesis generation. Use `propose-remediation` (Article 6) — and read the Operational Reality section in that article first.
- Multi-incident pattern correlation. Different skill; not in v0.1.
- Auto-extraction from raw log files. Run `summarize-logs` first, then pass its output as a labeled block.
- Auto-extraction from monitoring APIs (PagerDuty, Datadog, etc.). Manual paste only at v0.1.

## Inputs — labeled blocks

The caller provides a Markdown document with named sections. Only `## Incident metadata` is required. Missing optional blocks become entries in the Investigation checklist; the skill never invents content for them.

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

If `## Incident metadata` is missing, return the escalation error and stop. The skill never invents incident metadata.

## Recommended workflow

This skill is designed to compose with the other foundational skills:

1. Run `summarize-logs` on the incident's log output → paste output under `## Log triage`.
2. Run `explain-diff` on the deploy diff (terraform plan or git diff) preceding the incident → paste output under `## Deploy diff`.
3. Add manual blocks for `## Incident metadata`, `## Timeline events`, `## Alert text`, `## Config snapshots` as available.
4. Invoke this skill on the assembled labeled-block document.

This compose-from-prior-skills pattern is the most reliable path to a high-quality RCA: each foundational skill contributes its structured output, and this skill assembles them with explicit honesty about what was missing.

## Workflow

1. **Validate input.** Check that `## Incident metadata` is present and parses (Title, Start, End, Service, Environment, Severity). If not, return the escalation error and stop.
2. **Parse blocks.** Extract each labeled block. Record which optional blocks are missing — these become Investigation checklist entries.
3. **Assemble Timeline.** Merge entries from `## Timeline events` (if present) with timestamps from `## Log triage` (if present), chronologically. If both are absent, the Timeline section emits a placeholder and a checklist entry.
4. **Synthesize Summary.** One paragraph drawn from `## Incident metadata` (date, service, environment, severity, duration) and the top critical signals from `## Log triage`. Describe what happened factually. Never infer cause.
5. **Render document.** Load `references/output-template.md` and fill auto-filled sections from inputs. Emit human-scaffolded sections with the exact `> [!] This section requires human input.` callout and prompting questions block.
6. **Build Investigation checklist.** One entry per missing optional input block, plus suggested follow-ups based on visible signal/diff correlations (e.g., "Log triage shows oom-kill but no config snapshot — confirm memory limits").

## Output format

Single Markdown document with 11 sections in fixed order. Sections 1-6 and 11 are auto-filled from inputs (with section 5 and 6 falling back to a human scaffold when their input block is missing). Sections 7-10 are always human-scaffolded.

| # | Section | Source |
|---|---|---|
| 1 | `# Incident: <title>` | autofilled |
| 2 | `## Summary` | autofilled |
| 3 | `## Impact` | autofilled |
| 4 | `## Timeline` | autofilled |
| 5 | `## Detection` | autofilled if `## Alert text` present, else human-scaffolded |
| 6 | `## Changes in the window` | autofilled if `## Deploy diff` present, else human-scaffolded |
| 7 | `## Root cause` | **human-scaffolded** |
| 8 | `## Contributing factors` | **human-scaffolded** |
| 9 | `## Resolution` | **human-scaffolded** |
| 10 | `## Action items` | **human-scaffolded** |
| 11 | `## Investigation checklist` | autofilled |

Full template with auto-fill placeholders, the exact human-scaffold pattern, and a worked example: `references/output-template.md`.

## Honesty principle

Human-scaffolded sections **never** receive AI-supplied content. They render only the `> [!] This section requires human input.` callout, the exact prompting questions, and a comment marking where the human writes their answer. Prompting questions are guidance, not answers.

This boundary is the design's whole point. If the skill inferred a root cause, it would compete with `propose-remediation` and become the AI-failure-case skill the catalog already has.

## What this skill is NOT

- A hypothesis generator. See `propose-remediation` (Article 6) for that lane — and read the Operational Reality section in that article.
- A correlator. Single incident at a time; no multi-incident analysis.
- A monitoring-API integration. Inputs are pasted text only at v0.1.
- A template variant generator. One template at v0.1; postmortem-light, blameless-formal, etc., are deferred.

## References

- Output template (auto-filled sections + human scaffolds + worked example): `references/output-template.md`.
