# Skill Design — `summarize-logs`

**Date:** 2026-05-09
**Skill:** `summarize-logs`
**Bucket:** Foundational (ships in v0.1)
**Status:** Approved (brainstorming complete; implementation plan pending)
**Repo:** `claude-devops-skills`

---

## 1. Purpose

A log triage skill. The skill takes raw log output (text or file path) and returns a structured report of recognized signals — errors, exceptions, restart loops, retry storms, 5xx patterns, lifecycle events — ranked by severity and annotated with frequency.

This is a foundational skill: it surfaces *signals*, not diagnoses. Downstream skills (`propose-remediation`, `correlate-incident-signals`, both in the Article 6 bucket) build root-cause hypotheses on top of this skill's output.

## 2. Job Framing — Triage Only

The skill performs pure triage. It does NOT:

- Produce root-cause hypotheses. That's `propose-remediation`'s job (the skill explicitly designated as the AI-failure-case demonstration in Article 6).
- Compose timelines across log lines beyond a best-effort timespan in the summary.
- Correlate logs across multiple sources or pods. That's `correlate-incident-signals`.
- Compress or faithfully shorten logs for skimming. Different skill, not in catalog.

Keeping this skill as a triage-only signal extractor preserves a clean responsibility boundary: this skill *finds* the lines that matter; downstream skills *interpret* them.

## 3. Input Scope — Single Stream, Format-Agnostic

The skill accepts one log stream:

- Raw text pasted into the prompt, OR
- A path to a `.log` / `.txt` file on disk.

No caller-facing format hint. Inside the skill, shape is auto-detected:

- If every non-empty line parses as JSON, treat as JSON-lines and use parsed fields (`level`, `msg`, `error`, `trace_id`, etc.) when ranking severity.
- Otherwise, treat as unstructured text.
- Multi-line stack traces are grouped via heuristic: continuation lines that are indented OR start with `at ` / `Caused by:` / `\tat ` / `  File "` are merged into the preceding finding.

Format-specific parsers (Spring Boot, nginx access, syslog, etc.) are intentionally not added at v0.1 — auto-detection over format hints was decided during brainstorming because logs are far more heterogeneous than YAML manifests and a format-hint surface gets unwieldy fast.

## 4. Output Shape — Severity Sections with Frequency Annotation

Output is markdown with predictable section structure. Always four sections, in fixed order, even when a section is empty:

```markdown
## Critical Signals
- **<signal-name>** ×N (lines 1234, 1456, 1789) — one-line description. First seen: line 1234. Last seen: line 1789.

## Notable Signals
- ...

## Informational
- ...

## Summary
N critical, M notable, K informational signals across X total lines spanning <timespan>.
```

When a section has no findings: emit `None.` as the section's body.

When timestamps are not parseable, omit the `spanning <timespan>` clause from the Summary.

### Severity Ladder

| Severity | Section | Meaning for logs |
|---|---|---|
| `CRITICAL` | `## Critical Signals` | Fatals, panics, OOM kills, segfaults, repeated restart loops, exhausted retries, "service unavailable" patterns. The workload is failing or has failed. |
| `NOTABLE` | `## Notable Signals` | Exceptions, errors, 5xx responses, connection failures, timeouts, TLS handshake failures. Could be the cause; could be noise. |
| `INFO` | `## Informational` | Deploys, config reloads, graceful shutdown, lifecycle events. Useful for context, not actionable. |

### Each finding records four parts

1. **Signal name** (stable identifier from the catalog).
2. **Frequency** — count of matches.
3. **Locations** — line numbers (truncate to first 5 if >5; show first/last in summary).
4. **Description** — one-line description from the catalog entry.

## 5. File Layout

```
claude-devops-skills/skills/summarize-logs/
├── SKILL.md                          # ≈ 150 lines: shape detection + dispatch + output contract
└── references/
    ├── severity-ladder.md            # CRITICAL / NOTABLE / INFO definitions + worked examples
    └── signals.md                    # catalog of recognized signals
```

This mirrors `analyze-yaml`'s layout. The skill body stays slim by design; detail lives in `references/`, loaded on demand per the agentskills.io progressive-disclosure model.

## 6. Frontmatter

```yaml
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
```

All 8 contract metadata fields populated. The skill is `read-only` with `blast-radius: none` — no approval gate needed. The escalation rule covers the three edge cases (empty, no signals, non-text).

`requires-context` is empty: log triage is generic and does not depend on org-specific context (no naming conventions, no infra topology — the catalog is universal).

`allowed-tools` is `Read Grep`: `Read` for loading log files; `Grep` for efficient pattern scanning on large logs (loading a 100k-line log into context for line-by-line scanning is wasteful when the agent can pre-filter via `Grep`).

## 7. SKILL.md Body Structure

The body covers (in order):

1. **When to invoke** — three triggers: post-failure pod log review, noisy-service code review, unfamiliar log stream triage.
2. **Inputs** — raw text OR file path. Optional natural-language scoping ("focus on the last 1000 lines", "ignore lines before 12:00:00") interpreted by the agent.
3. **Shape detection** — auto-detect JSON-lines vs. unstructured. Multi-line stack-trace grouping heuristic.
4. **Signal scan** — load `references/signals.md`, apply each signal's pattern, record matches with line numbers and counts. For very large files, use `Grep` to pre-filter candidate lines per signal pattern.
5. **Output contract** — exact markdown format (linked to `references/severity-ladder.md`).
6. **Edge cases**:
   - Empty input → emit a single INFO `untriagable-input` finding and stop.
   - Non-text input (file fails UTF-8 decode, OR > 30% of the first 1000 bytes are non-printable, OR the agent's `Read` of the path returns binary content) → same.
   - Zero recognized signals despite non-empty text → emit a single INFO `no-signals-matched` finding stating the catalog did not match anything; do not invent signals.
7. **What this skill is NOT** — disclaim root-cause hypotheses, multi-source correlation, log compression. Point readers to the relevant per-domain or per-article skill.

Target length: ≈ 150 lines. Hard cap: 500 lines per agentskills.io spec.

## 8. `references/signals.md` — The Catalog

Three sections. v0.1 ships 17 signals total.

### Runtime signals (default severity: `CRITICAL`)

| Signal | Pattern (illustrative) | Description |
|---|---|---|
| `oom-kill` | `Out of memory`, `OOMKilled`, `oom-killer invoked` | Kernel killed a process for exceeding memory. |
| `panic` | `panic:`, `PanicException`, runtime panic stack frames | Go panic, .NET panic, or equivalent runtime crash. |
| `segfault` | `segmentation fault`, `SIGSEGV` | Memory violation crash. |
| `fatal-error` | `FATAL`, `fatal:`, `Fatal Exception` | Application-declared fatal condition. |
| `restart-loop` | repeated `Started container` / `Killing container` cycles within ≤ 50 lines | Pod is in a restart cycle; usually paired with CrashLoopBackOff. |
| `stack-overflow` | `StackOverflowError`, `stack overflow` | Recursion or unbounded stack growth crash. |
| `uncaught-exception` | `UncaughtException`, language-specific top-level markers | Unhandled exception bubbled to the runtime. |

### HTTP / Network signals (default severity: `NOTABLE`)

| Signal | Pattern (illustrative) | Description |
|---|---|---|
| `http-5xx` | access-log-style line with status code 500-599 | Server-side error responses. |
| `connection-refused` | `connection refused`, `ECONNREFUSED` | Target service did not accept connection. |
| `connection-reset` | `connection reset`, `ECONNRESET` | Mid-stream disconnect. |
| `dns-failure` | `getaddrinfo`, `EAI_AGAIN`, `unable to resolve` | DNS resolution failed. |
| `timeout` | `timeout`, `i/o timeout`, `context deadline exceeded` | Operation exceeded its deadline. |
| `tls-failure` | `tls handshake`, `x509:`, `certificate verify failed` | TLS / certificate trust failure. |
| `retry-storm` | same retry-flavored message repeated ≥ 10× within ≤ 100 lines | Client is retrying aggressively; backoff likely missing or insufficient. |

### Lifecycle signals (default severity: `INFO`)

| Signal | Pattern (illustrative) | Description |
|---|---|---|
| `deploy-event` | `Started container`, `Pulling image`, `Successfully pulled` | Container or image lifecycle event. |
| `config-reload` | `reloading config`, `SIGHUP`, `configuration reloaded` | Config change applied at runtime. |
| `health-check-fail` | `Liveness probe failed`, `Readiness probe failed` | Probe failure logged by kubelet. |

Each signal in the canonical catalog file documents: rule name, severity, exact pattern (regex or substring), description, suggested next step (one line: e.g. "check container memory limits", "verify upstream service is up").

When humans disagree about a finding, this file is the source of truth.

## 9. `references/severity-ladder.md` — The Output Contract

Defines the three severity levels with one worked example each (analogous to `analyze-yaml`'s severity-ladder file). This file is the contract that downstream skills (`propose-remediation`, `correlate-incident-signals`) rely on.

### Worked examples
- `CRITICAL`: an `oom-kill` finding with line numbers and frequency.
- `NOTABLE`: a `http-5xx` finding showing 47 occurrences across lines 1200-2100.
- `INFO`: an `untriagable-input` finding for an empty log.

## 10. Out of Scope (v0.1)

Explicit deferrals:

- **Root-cause hypothesis generation** — owned by `propose-remediation` (Article 6). Deliberate boundary.
- **Multi-source / multi-pod correlation** — owned by `correlate-incident-signals` (Article 6).
- **Log compression / faithful summarization** — different problem; not in v0.1 catalog.
- **Format-specific parsers** (Spring Boot, nginx access, etc.) — auto-detection covers the common 80%; format hints rejected during Q2 brainstorming.
- **Timestamp parsing across formats** — best-effort timespan in Summary; omit when no parseable timestamps. Not a structured field.
- **Structured (JSON) output mode** — deferred to v0.5 along with the broader `outputs`-schema evolution noted in the repo design spec section 2.

## 11. Acceptance Criteria

The skill is complete when:

1. `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/summarize-logs` returns `OK: summarize-logs`.
2. `SKILL.md` body is ≤ 500 lines (target ≈ 150).
3. `references/signals.md` enumerates at least 5 runtime, 5 HTTP/Network, and 3 lifecycle signals. The catalog ships 7 / 7 / 3 — exceeds all three minimums.
4. `references/severity-ladder.md` defines all three levels (`CRITICAL`, `NOTABLE`, `INFO`) with at least one worked example each.
5. Edge cases (empty input, no signals matched, non-text input) are explicitly documented in `SKILL.md` body and mirror `metadata.escalation`.
6. The skill body explicitly disclaims root-cause hypothesis generation and points at `propose-remediation`.

---

*End of design document.*
