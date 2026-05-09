---
name: summarize-logs
description: Triages raw log output to surface recognized signals (errors,
  exceptions, restart loops, retry storms, 5xx patterns) ranked by severity and
  annotated with frequency. Use when reviewing a pod's logs after a failure,
  during code review of a noisy service, or when triaging an unfamiliar log
  stream. Does not produce root-cause hypotheses — see propose-remediation.
license: Apache-2.0
metadata:
  mode: read-only
  blast-radius: none
  approval: none
  environments: [dev, staging, prod]
  escalation: |
    If the input is empty, contains zero recognized signals, or appears to be
    binary/non-text, return a single INFO finding stating the input is
    untriagable and stop. Do not invent signals.
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context: []
allowed-tools: Read Grep
---

# `summarize-logs`

A log triage skill. Given raw log output (text or file path), produce a structured report of recognized signals — errors, exceptions, restart loops, retry storms, 5xx patterns, lifecycle events — ranked by severity and annotated with frequency.

## When to invoke

- **Post-failure triage** — after a pod, container, or service has failed and the engineer has its log output.
- **Noisy-service code review** — when a service generates more log volume than expected and the engineer needs to know which signals are real.
- **Unknown-stream triage** — when an unfamiliar log file appears in the repo or chat and the reviewer needs to understand whether anything is on fire.

Do NOT invoke this skill for:

- Root-cause hypothesis generation (use `propose-remediation` once it ships in Article 6).
- Multi-source / multi-pod correlation (use `correlate-incident-signals` once it ships in Article 6).
- Faithful log compression / shortening for skimming (different problem; not in this repo's catalog).

## Inputs

- A log stream as raw text, OR
- A path to a `.log` / `.txt` / `.jsonl` file.

Optional natural-language scoping is honored when present in the request: e.g. "focus on the last 1000 lines", "ignore lines before 12:00:00 UTC". If no scoping is specified, the skill processes the entire input.

## Workflow

1. **Shape detection.**
   - If the input is a path, read it. If reading fails OR > 30% of the first 1000 bytes are non-printable OR the bytes do not decode as UTF-8, treat as binary and emit `untriagable-input` (see Edge cases).
   - If every non-empty line of the decoded text parses as JSON, treat as JSON-lines. Use parsed fields (`level`, `msg`, `error`, `trace_id`) when ranking severity.
   - Otherwise, treat as unstructured text.
2. **Multi-line stack-trace grouping.** When unstructured: continuation lines that are indented OR start with `at ` / `Caused by:` / `\tat ` / `  File "` are merged into the preceding finding's location set rather than counted as separate signals.
3. **Signal scan.** Load `references/signals.md`. For each signal in the catalog, scan the input for matches.
   - For inputs over ~5,000 lines that arrived as a file path, prefer using `Grep` to pre-filter candidate lines per signal pattern rather than loading the full file into context.
   - Record: matching line numbers, total count, first-seen line, last-seen line.
4. **Best-effort timespan.** If timestamps in the input are parseable (ISO 8601, common syslog formats, kubelet style), record the span between the first and last timestamp for the Summary line. Otherwise, omit the timespan clause.
5. **Render output.** Use the exact format below.

## Output format

Always emit exactly four sections, in this order, even when a section has no entries.

```markdown
## Critical Signals
- **<signal-name>** ×N (lines L1, L2, L3, ...) — <description>. First seen: line F. Last seen: line L.

## Notable Signals
- **<signal-name>** ×N (lines L1, L2, L3, ...) — <description>. First seen: line F. Last seen: line L.

## Informational
- **<signal-name>** ×N (lines L1, L2, L3, ...) — <description>. First seen: line F. Last seen: line L.

## Summary
N critical, M notable, K informational signals across X total lines [spanning <timespan>].
```

When a section has no findings, emit:

```markdown
## Critical Signals
None.
```

If a finding has more than 5 line numbers, show the first 5 in the locations list and rely on First seen / Last seen for the boundary.

The `spanning <timespan>` clause is included only when timestamps are parseable; otherwise it is omitted from the Summary.

## Edge cases

The skill emits a single INFO finding and stops in these cases:

- **Empty input** — emit `untriagable-input` with description "the input is empty".
- **Binary / non-text input** — emit `untriagable-input` with description "the input does not decode as text".
- **No signals matched** — emit `no-signals-matched` with description "the input was processable but no catalog signals matched". Do NOT invent signals to fill the report.

These markers are documented in `references/signals.md` under the "Edge case markers" section.

## What this skill is NOT

- A diagnoser. Findings are signals, not causes. See `propose-remediation` for root-cause hypotheses.
- A correlator. This skill processes one log stream at a time. See `correlate-incident-signals` for multi-source correlation.
- A log compressor or summarizer. Faithful compression of long logs is a different problem and is not in this repo's catalog.

## References

- Output contract and severity definitions: `references/severity-ladder.md`.
- The full signal catalog: `references/signals.md`.
