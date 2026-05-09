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
