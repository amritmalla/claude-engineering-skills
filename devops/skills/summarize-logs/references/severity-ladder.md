# Severity Ladder — `summarize-logs` Output Contract

This file defines the three severity levels emitted by `summarize-logs`. It is the contract that downstream skills (and humans) rely on when reading the skill's output.

Downstream skills include `propose-remediation` and `correlate-incident-signals` (Article 6 bucket), which build root-cause hypotheses on top of the findings emitted here.

## Levels

### `CRITICAL`
Fatals, panics, OOM kills, segfaults, repeated restart loops, exhausted retries, "service unavailable" patterns. The workload is failing or has failed.

Findings at this level appear in the `## Critical Signals` section of the output.

### `NOTABLE`
Exceptions, errors, 5xx responses, connection failures, timeouts, TLS handshake failures. Could be the cause; could be noise. Frequency annotation often disambiguates.

Findings at this level appear in the `## Notable Signals` section of the output.

### `INFO`
Deploys, config reloads, graceful shutdown, lifecycle events. Useful for context, not actionable on their own. Includes the `untriagable-input` and `no-signals-matched` notices.

Findings at this level appear in the `## Informational` section of the output.

## Worked examples

### `CRITICAL` example

```
## Critical Signals
- **oom-kill** ×3 (lines 1842, 2107, 2389) — kernel killed the process for exceeding memory. First seen: line 1842. Last seen: line 2389.
```

### `NOTABLE` example

```
## Notable Signals
- **http-5xx** ×47 (lines 1200, 1234, 1289, 1301, 1356) — server-side error responses (status 500-599). First seen: line 1200. Last seen: line 2098.
```

### `INFO` example (untriagable input)

```
## Informational
- **untriagable-input** at `<root>` — the input is empty or contains no parseable text. Nothing to triage.
```

## Output section order

The output always emits sections in this fixed order, even if a section is empty:

```markdown
## Critical Signals
<bullet list, or "None.">

## Notable Signals
<bullet list, or "None.">

## Informational
<bullet list, or "None.">

## Summary
N critical, M notable, K informational signals across X total lines [spanning <timespan>].
```

The `spanning <timespan>` clause is included only when timestamps in the input are parseable; otherwise it is omitted.

## Finding format

Each finding records four parts:

1. **Signal name** — stable identifier from the catalog (`references/signals.md`).
2. **Frequency** — total count of matches, written as `×N`.
3. **Locations** — line numbers in the input. If more than 5 matches, show the first 5 and use the Summary line to record first/last.
4. **Description** — one-line description from the catalog entry.

Format:

```
- **<signal-name>** ×N (lines L1, L2, L3, ...) — <description>. First seen: line F. Last seen: line L.
```

This fixed shape is what downstream skills rely on.
