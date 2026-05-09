# Severity Ladder — `kubectl-explain` Output Contract

This file defines the three severity levels emitted by `kubectl-explain`. It mirrors `summarize-logs`'s severity ladder in shape — three levels, same section names — applied to live cluster state instead of application logs.

Downstream skills (notably `correlate-incident-signals` in Article 6) consume both this skill's output and `summarize-logs`'s output; identical structure across both makes that composition trivial.

## Levels

### `CRITICAL`
Workload is broken right now: `CrashLoopBackOff`, `ImagePullBackOff` / `ErrImagePull`, recent `OOMKilled`, `Pending` > 5 min with no schedulable node, `ContainerCreating` stuck > 5 min, `Failed` job/pod.

Findings at this level appear in the `## Critical Signals` section of the output.

### `NOTABLE`
Concerning but not down: `Evicted` pods, restart count > 0 and growing, probe failures in events, `Unschedulable` taints, image pull from non-pinned tag, `Terminating` stuck > 1 min.

Findings at this level appear in the `## Notable Signals` section of the output.

### `INFO`
Context only: recent successful deploys, normal scaling events, expected lifecycle transitions. Includes the `unsupported-shape` and `no-issues-detected` markers.

Findings at this level appear in the `## Informational` section of the output.

## Worked examples

### `CRITICAL` example

```
## Critical Signals
- **crashloopbackoff** at `pod/api-server-abc123` ×3 — pod has restarted repeatedly and is in CrashLoopBackOff. Check pod logs for the crash reason.
```

### `NOTABLE` example

```
## Notable Signals
- **liveness-probe-failed** at `pod/web-frontend-xyz` — kubelet reports liveness probe failure; pod will be restarted if failures continue.
```

### `INFO` example (unsupported shape)

```
## Informational
- **unsupported-shape** at `<root>` — input did not match get/describe/events shapes. Detected shape: free-text paragraph. Recommended: paste the output of `kubectl get`, `kubectl describe`, or `kubectl get events`.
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
N critical, M notable, K informational findings. Shape detected: <get|describe|events>.
```

When the input shape is unsupported, the skill emits a single `## Unsupported` section instead of the four:

```markdown
## Unsupported
- **unsupported-shape** at `<root>` — input did not match any of get/describe/events shapes. <Detected shape: brief description.>
```

## Finding format

Each finding records four parts:

1. **Pattern name** — stable identifier from the catalog (`references/patterns.md`).
2. **Resource reference** — `pod/<name>`, `deployment/<name>`, `node/<name>`, etc., extracted from the input.
3. **Frequency** — `×N` count when the pattern matches multiple resources. When `N == 1`, the `×N` may be omitted.
4. **Description** — one-line description from the catalog entry.

Format:

```
- **<pattern-name>** at `<resource-ref>` ×N — <description>.
```

When matches span multiple resources, list the resources in the description (truncate to first 3, then `… and N more`).

This fixed shape is what downstream skills rely on.
