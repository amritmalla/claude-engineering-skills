# `summarize-logs` Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the `summarize-logs` skill (foundational; ships in v0.1) — a log triage skill that surfaces recognized signals from raw log output, ranked by severity and annotated with frequency.

**Architecture:** Three markdown files inside `claude-devops-skills/skills/summarize-logs/`. The slim `SKILL.md` body (~150 lines) handles shape detection, signal scan, and the output contract. The signal catalog lives in `references/signals.md`. The output contract / severity definitions live in `references/severity-ladder.md`. Mirrors the file layout of `analyze-yaml`.

**Tech Stack:** Markdown, YAML frontmatter. No application code. Validation: `claude-devops-skills/scripts/lint-skill.py` (already exists).

**Reference spec:** [docs/superpowers/specs/2026-05-09-skill-summarize-logs-design.md](../specs/2026-05-09-skill-summarize-logs-design.md)

**Working directory:** `D:/projects/amt_portfolio_resources`. Branch: `master` (per ongoing user consent).

---

## File Structure

```
claude-devops-skills/skills/summarize-logs/
├── SKILL.md                          # Task 3: dispatch + output contract
└── references/
    ├── severity-ladder.md            # Task 1: output contract details
    └── signals.md                    # Task 2: full signal catalog
```

Build order: Task 1 (severity-ladder) → Task 2 (signals catalog) → Task 3 (SKILL.md referencing both) → Task 4 (lint + acceptance).

Reasoning: SKILL.md references the other two files; they should exist first so relative links resolve.

---

## Task 1: Create the skill directory + `severity-ladder.md`

**Files:**
- Create: `claude-devops-skills/skills/summarize-logs/references/severity-ladder.md`

- [ ] **Step 1: Create the directory tree**

Run from repo root:
```bash
mkdir -p claude-devops-skills/skills/summarize-logs/references
```

Verify:
```bash
find claude-devops-skills/skills/summarize-logs -type d
```

Expected output (two lines):
```
claude-devops-skills/skills/summarize-logs
claude-devops-skills/skills/summarize-logs/references
```

- [ ] **Step 2: Write `severity-ladder.md`**

Write to `claude-devops-skills/skills/summarize-logs/references/severity-ladder.md` exactly this content:

```markdown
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
```

- [ ] **Step 3: Verify**

```bash
wc -l claude-devops-skills/skills/summarize-logs/references/severity-ladder.md
grep -c "^## " claude-devops-skills/skills/summarize-logs/references/severity-ladder.md
```

Expected: line count > 60; `## ` section count ≥ 4 (Levels, Worked examples, Output section order, Finding format).

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/summarize-logs/references/severity-ladder.md
git commit -m "Add summarize-logs severity ladder + skill directory tree"
```

---

## Task 2: Write the signal catalog (`references/signals.md`)

**Files:**
- Create: `claude-devops-skills/skills/summarize-logs/references/signals.md`

- [ ] **Step 1: Write `signals.md`**

Write to `claude-devops-skills/skills/summarize-logs/references/signals.md` exactly this content:

```markdown
# Signal Catalog — `summarize-logs`

The canonical set of signals `summarize-logs` recognizes. When a finding is produced, this file is the source of truth for what the signal means and what the engineer should look at next.

Each signal documents:

- **Signal name** — stable identifier emitted in the finding.
- **Severity** — default level (per `../severity-ladder.md`).
- **Pattern** — illustrative regex or substring used by the skill to detect occurrences. The skill applies the pattern after shape detection (JSON-lines or unstructured).
- **Description** — one-line description that appears in the finding output.
- **Suggested next step** — one-line pointer for the human reading the report.

A signal is considered to match when at least one input line satisfies the pattern. For frequency counting, each matching line counts once. For multi-line stack traces, the grouped trace counts as one match.

---

## Runtime signals (default severity: `CRITICAL`)

These signals indicate the workload is failing or has failed.

### `oom-kill`
- **Severity:** `CRITICAL`
- **Pattern:** `Out of memory` OR `OOMKilled` OR `oom-killer invoked`
- **Description:** kernel killed the process for exceeding memory.
- **Suggested next step:** check container memory limits and recent allocation patterns.

### `panic`
- **Severity:** `CRITICAL`
- **Pattern:** `panic:` OR `PanicException` OR runtime panic stack frames (e.g. `goroutine \d+ \[running\]:`)
- **Description:** runtime panic — Go panic, .NET panic, or equivalent unrecoverable crash.
- **Suggested next step:** locate the panic message and the immediate stack frame above it.

### `segfault`
- **Severity:** `CRITICAL`
- **Pattern:** `segmentation fault` OR `SIGSEGV`
- **Description:** memory violation crash.
- **Suggested next step:** check for native-code components, recent dependency upgrades, or memory corruption.

### `fatal-error`
- **Severity:** `CRITICAL`
- **Pattern:** `\bFATAL\b` OR `fatal:` OR `Fatal Exception`
- **Description:** application-declared fatal condition.
- **Suggested next step:** read the line itself — it is usually self-describing.

### `restart-loop`
- **Severity:** `CRITICAL`
- **Pattern:** repeated `Started container` / `Killing container` cycles within ≤ 50 lines.
- **Description:** the pod is in a restart cycle; usually paired with CrashLoopBackOff at the orchestrator level.
- **Suggested next step:** check earlier signals for the underlying crash cause.

### `stack-overflow`
- **Severity:** `CRITICAL`
- **Pattern:** `StackOverflowError` OR `stack overflow`
- **Description:** recursion or unbounded stack growth crash.
- **Suggested next step:** look for recursive call paths; check JVM `-Xss` or equivalent.

### `uncaught-exception`
- **Severity:** `CRITICAL`
- **Pattern:** `UncaughtException` OR `Unhandled exception` OR language-specific top-level markers (`Error: ` at column 0, `Traceback (most recent call last):`)
- **Description:** unhandled exception bubbled to the runtime.
- **Suggested next step:** locate the exception message and its first stack frame.

---

## HTTP / Network signals (default severity: `NOTABLE`)

These signals could be the cause of an incident or could be background noise. Frequency annotation usually disambiguates.

### `http-5xx`
- **Severity:** `NOTABLE`
- **Pattern:** access-log-style line with status code matching `\b5\d{2}\b` (excluding 5-digit numbers).
- **Description:** server-side error responses (status 500-599).
- **Suggested next step:** correlate with deploy events; if frequency is rising, treat as `CRITICAL` candidate for the calling service.

### `connection-refused`
- **Severity:** `NOTABLE`
- **Pattern:** `connection refused` OR `ECONNREFUSED`
- **Description:** target service did not accept the connection.
- **Suggested next step:** verify the upstream service is up and on the expected port.

### `connection-reset`
- **Severity:** `NOTABLE`
- **Pattern:** `connection reset` OR `ECONNRESET`
- **Description:** mid-stream disconnect from the peer.
- **Suggested next step:** check for upstream pod restarts, idle timeout settings, or load balancer interference.

### `dns-failure`
- **Severity:** `NOTABLE`
- **Pattern:** `getaddrinfo` (with error context) OR `EAI_AGAIN` OR `unable to resolve` OR `Temporary failure in name resolution`
- **Description:** DNS resolution failed.
- **Suggested next step:** check CoreDNS / kube-dns health and the resolv.conf inside the pod.

### `timeout`
- **Severity:** `NOTABLE`
- **Pattern:** `\btimeout\b` OR `i/o timeout` OR `context deadline exceeded`
- **Description:** operation exceeded its deadline.
- **Suggested next step:** check the upstream's latency; verify timeout values are not too aggressive.

### `tls-failure`
- **Severity:** `NOTABLE`
- **Pattern:** `tls handshake` (with failure context) OR `x509:` OR `certificate verify failed` OR `bad certificate`
- **Description:** TLS / certificate trust failure.
- **Suggested next step:** check certificate expiration, trust chain, and SNI configuration.

### `retry-storm`
- **Severity:** `NOTABLE`
- **Pattern:** the same retry-flavored message (e.g. `retrying`, `retry attempt`, `attempt N`) repeated ≥ 10 times within ≤ 100 lines.
- **Description:** client is retrying aggressively; backoff likely missing or insufficient.
- **Suggested next step:** verify the retry policy includes exponential backoff and a circuit breaker.

---

## Lifecycle signals (default severity: `INFO`)

These signals provide context, not actionable problems on their own.

### `deploy-event`
- **Severity:** `INFO`
- **Pattern:** `Started container` OR `Pulling image` OR `Successfully pulled` OR `Created container`
- **Description:** container or image lifecycle event.
- **Suggested next step:** correlate timing with other signals — a recent deploy is often the cause.

### `config-reload`
- **Severity:** `INFO`
- **Pattern:** `reloading config` OR `\bSIGHUP\b` OR `configuration reloaded`
- **Description:** configuration change applied at runtime.
- **Suggested next step:** correlate with errors that started shortly after.

### `health-check-fail`
- **Severity:** `INFO`
- **Pattern:** `Liveness probe failed` OR `Readiness probe failed` OR `Startup probe failed`
- **Description:** kubelet probe failure.
- **Suggested next step:** correlate with `restart-loop` and runtime signals.

---

## Edge case markers

These are not log signals — they are status markers the skill emits when it cannot do its job. They appear in the `## Informational` section.

### `untriagable-input`
- **Severity:** `INFO`
- **Description:** the input is empty, non-text, or otherwise unprocessable.

### `no-signals-matched`
- **Severity:** `INFO`
- **Description:** the input was processable but no catalog signals matched.

---

## Adding a signal

1. Append a new section under the appropriate category (Runtime / HTTP / Lifecycle), or create a new category section if the signal does not fit.
2. Document all five fields: name, severity, pattern, description, suggested next step.
3. Bump the skill's `metadata.version` minor.
4. Run the linter to confirm the skill still passes.
```

- [ ] **Step 2: Verify**

```bash
wc -l claude-devops-skills/skills/summarize-logs/references/signals.md
grep -c "^### " claude-devops-skills/skills/summarize-logs/references/signals.md
```

Expected:
- line count > 150.
- `### ` count ≥ 19 (17 catalog signals + 2 edge-case markers).

(Spec section 11 acceptance criteria require: ≥ 5 runtime, ≥ 5 HTTP/Network, ≥ 3 lifecycle. This catalog ships 7 / 7 / 3 — meets all three minimums.)

- [ ] **Step 3: Commit**

```bash
git add claude-devops-skills/skills/summarize-logs/references/signals.md
git commit -m "Add signal catalog for summarize-logs (17 signals + 2 edge markers)"
```

---

## Task 3: Write the slim `SKILL.md`

**Files:**
- Create: `claude-devops-skills/skills/summarize-logs/SKILL.md`

- [ ] **Step 1: Write `SKILL.md`**

Write to `claude-devops-skills/skills/summarize-logs/SKILL.md` exactly this content:

````markdown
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
````

- [ ] **Step 2: Verify line count**

```bash
wc -l claude-devops-skills/skills/summarize-logs/SKILL.md
```

Expected: line count between 80 and 200 (target ≈ 110; hard cap 500 per agentskills.io spec).

- [ ] **Step 3: Verify section count**

```bash
grep -c "^## " claude-devops-skills/skills/summarize-logs/SKILL.md
```

Expected: ≥ 6 (When to invoke, Inputs, Workflow, Output format, Edge cases, What this skill is NOT, References).

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/summarize-logs/SKILL.md
git commit -m "Add summarize-logs SKILL.md (slim body, references catalog)"
```

---

## Task 4: Lint pass + acceptance check

**Files:** none modified (unless cleanup needed in Step 2).

- [ ] **Step 1: Run the contract linter**

```bash
python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/summarize-logs
```

Expected output:
```
OK: summarize-logs
```

Exit code 0.

If the linter reports any `FAIL:` lines, STOP and fix the SKILL.md frontmatter. Common issues:
- `version` not semver — must be `0.1.0` (not `0.1` or `v0.1.0`).
- `allowed-tools` empty — must contain `Read Grep` (space-separated, both tokens non-empty).
- `requires-context` not a list — must be `[]` (empty list, but the field must be present).

After fixing, re-run the linter until it returns `OK:`.

- [ ] **Step 2: Verify directory shape**

```bash
find claude-devops-skills/skills/summarize-logs -type f
```

Expected exactly these 3 files:
```
claude-devops-skills/skills/summarize-logs/SKILL.md
claude-devops-skills/skills/summarize-logs/references/severity-ladder.md
claude-devops-skills/skills/summarize-logs/references/signals.md
```

- [ ] **Step 3: Acceptance criteria check (per spec section 11)**

Confirm each of the 6 criteria. Mark all six before declaring the skill complete.

- [ ] (a) Linter returned `OK: summarize-logs`. (Step 1.)
- [ ] (b) `SKILL.md` body ≤ 500 lines. Run: `wc -l claude-devops-skills/skills/summarize-logs/SKILL.md` — confirm ≤ 500.
- [ ] (c) `references/signals.md` enumerates ≥ 5 runtime, ≥ 5 HTTP/Network, ≥ 3 lifecycle signals. Confirmed by Task 2 verification (ships 7 / 7 / 3).
- [ ] (d) `references/severity-ladder.md` defines `CRITICAL`, `NOTABLE`, `INFO` with at least one worked example each. Confirmed by Task 1 verification.
- [ ] (e) Edge cases (empty input, no signals matched, non-text input) explicitly documented in SKILL.md body and mirror `metadata.escalation`. Run: `grep -c "untriagable-input\|no-signals-matched" claude-devops-skills/skills/summarize-logs/SKILL.md` — expect ≥ 3 matches.
- [ ] (f) The skill body explicitly disclaims root-cause hypothesis generation and points at `propose-remediation`. Run: `grep "propose-remediation" claude-devops-skills/skills/summarize-logs/SKILL.md` — expect at least 2 matches (in `description` frontmatter and in body).

- [ ] **Step 4: No commit unless cleanup happened.**

This task ends without a commit (no file changes after Task 3). If cleanup happened in Step 2, commit it.

---

## Self-Review Checklist (run after the four tasks above)

Run this checklist yourself before declaring the skill complete.

- [ ] **Spec coverage:** every section of `2026-05-09-skill-summarize-logs-design.md` maps to a task above.
  - §1 Purpose → SKILL.md "When to invoke" + description (Task 3).
  - §2 Job framing → SKILL.md "What this skill is NOT" (Task 3).
  - §3 Input scope → SKILL.md Workflow step 1 (shape detection) (Task 3).
  - §4 Output shape + severity ladder → severity-ladder.md (Task 1) + SKILL.md Output format (Task 3).
  - §5 File layout → directory tree (Tasks 1-3).
  - §6 Frontmatter → SKILL.md frontmatter (Task 3).
  - §7 Body structure → SKILL.md sections (Task 3).
  - §8 Signal catalog → signals.md (Task 2).
  - §9 Severity ladder → severity-ladder.md (Task 1).
  - §10 Out of scope → SKILL.md "What this skill is NOT" (Task 3).
  - §11 Acceptance criteria → Task 4 step 3.
- [ ] **Placeholder scan:** no `TBD`, `TODO`, or "implement later" anywhere in the three skill files.
- [ ] **Type consistency:** the signal names referenced in `severity-ladder.md` worked examples (`oom-kill`, `http-5xx`, `untriagable-input`) match the names defined in `signals.md`. The output section names (`Critical Signals`, `Notable Signals`, `Informational`, `Summary`) are identical across `severity-ladder.md` and `SKILL.md`. The severity tokens (`CRITICAL`, `NOTABLE`, `INFO`) are identical across all three files.

---

## Out of Scope (do NOT do in this plan)

- Implementing or testing skills other than `summarize-logs`.
- Adding format-specific parsers (Spring Boot, nginx access, etc.) — auto-detection covers v0.1.
- Root-cause hypothesis generation — explicitly forbidden by Q1 framing; that's `propose-remediation`'s job.
- Multi-source correlation — that's `correlate-incident-signals`'s job.
- Structured JSON output mode — deferred to v0.5 per spec section 10.
- Any change to `shared-context/`, `policies/`, or `docs/` files (out of skill scope).
