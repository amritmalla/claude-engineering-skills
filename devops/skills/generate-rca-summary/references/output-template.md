# RCA Output Template — `generate-rca-summary`

This file is the canonical template `generate-rca-summary` renders. When humans disagree about output shape, this file is the source of truth.

The template has 11 sections in fixed order. Auto-filled sections render content synthesized from the caller's labeled-block inputs. Human-scaffolded sections render the `> [!]` callout plus prompting questions; AI never supplies content for these sections.

---

## Auto-filled sections (1-6, 11)

### 1. Title

```markdown
# Incident: <title from `## Incident metadata`>
```

### 2. Summary

One paragraph synthesized from `## Incident metadata` and the top critical signals from `## Log triage` (if provided). Describes what happened factually. Never infers cause.

```markdown
## Summary

On <date>, <service> in <environment> experienced a <severity> incident lasting <duration>. <One sentence describing observable effects, drawn from incident metadata and log triage.> The incident was <detected via alert | reported manually | observed during routine review>.
```

### 3. Impact

Render from `## Incident metadata`:

```markdown
## Impact

- **Service:** <service>
- **Environment:** <environment>
- **Severity:** <severity>
- **Start:** <ISO 8601>
- **End:** <ISO 8601, or "ongoing">
- **Duration:** <computed if both timestamps present, else "ongoing">
- **User-facing effects:** <if present in metadata; else omit this line>
```

### 4. Timeline

Merge entries from `## Timeline events` and timestamps from `## Log triage` chronologically. Each line is `<timestamp> — <event>`.

```markdown
## Timeline

- <ts> — <event>
- <ts> — <event>
- ...
```

If both blocks are missing: emit a single line `_No timeline data provided. See Investigation checklist._`

### 5. Detection

If `## Alert text` is present: render its content under this heading, prefixed with one sentence describing the alert source if detectable.

If `## Alert text` is absent: render the human-scaffolded form (see below).

```markdown
## Detection

<alert text content from input, OR human-scaffold callout if missing>
```

### 6. Changes in the window

If `## Deploy diff` is present: render its content under this heading. If the diff appears to be `explain-diff` output, preserve its section structure (Additive / Removed / In-Place Modified / Replaced / Renamed / Summary).

If `## Deploy diff` is absent: render the human-scaffolded form.

```markdown
## Changes in the window

<deploy diff content from input, OR human-scaffold callout if missing>
```

### 11. Investigation checklist

Auto-built. List one entry per missing optional input block, plus suggested follow-ups.

```markdown
## Investigation checklist

- [ ] <one entry per missing optional block, e.g. "No deploy diff provided — investigate whether a deploy preceded the incident.">
- [ ] <follow-up suggestion based on what is in the artifacts, e.g. "Log triage shows http-5xx spike but no upstream service named — confirm which dependency was failing.">
```

If all 5 optional blocks are provided AND no follow-up suggestions are obvious, emit `_All artifacts present. Reviewer should confirm completeness._`

---

## Human-scaffolded sections (5 fallback, 6 fallback, 7-10)

Every human-scaffolded section renders this exact pattern:

```markdown
> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- <question 1>
- <question 2>
- <question 3>

<!-- Write your answer below. Delete this comment when done. -->
```

The four always-human sections (7-10) and their exact prompting questions:

### 7. Root cause

```markdown
## Root cause

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What is the immediate technical cause?
- What state was the system in when the failure happened?
- Why did it fail now and not earlier?

<!-- Write your answer below. Delete this comment when done. -->
```

### 8. Contributing factors

```markdown
## Contributing factors

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What latent conditions made this incident possible?
- What recent changes (deploys, config, traffic) preceded the incident?
- Were any guardrails missing or bypassed?

<!-- Write your answer below. Delete this comment when done. -->
```

### 9. Resolution

```markdown
## Resolution

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What action restored service?
- Who took it?
- When (timestamp)?

<!-- Write your answer below. Delete this comment when done. -->
```

### 10. Action items

```markdown
## Action items

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What will prevent this class of failure?
- Who owns each action?
- When is it due?

<!-- Write your answer below. Delete this comment when done. -->
```

### 5/6 fallback — when Detection or Changes-in-the-window has no input

When `## Alert text` or `## Deploy diff` is missing, sections 5 or 6 render this human-scaffold instead:

```markdown
> [!] This section requires human input. No `## Alert text` block was provided.

**Prompting questions:**

- How was the incident detected?
- Was an alert fired? If so, where?
- What was the time-to-detect?

<!-- Write your answer below. Delete this comment when done. -->
```

(Adapt the missing-block name and prompting questions to which fallback section is being filled.)

---

## Worked example

### Input (labeled blocks)

```markdown
## Incident metadata
- Title: API 5xx spike during deploy
- Start: 2026-05-09T12:03:00Z
- End: 2026-05-09T12:47:00Z
- Service: app-prod-api
- Environment: prod
- Severity: SEV-2

## Log triage
## Critical Signals
- **oom-kill** ×3 (lines 1842, 2107, 2389) — kernel killed the process for exceeding memory. First seen: line 1842. Last seen: line 2389.

## Notable Signals
- **http-5xx** ×47 (lines 1200, 1234, 1289, 1301, 1356) — server-side error responses (status 500-599). First seen: line 1200. Last seen: line 2098.

## Informational
None.

## Summary
1 critical, 1 notable, 0 informational signals across 2400 total lines.

## Deploy diff
## In-Place Modified
- **deployment.yaml:14-22** — `image` changed from `api:1.2.0` to `api:1.3.0`; `resources.limits.memory` changed from `512Mi` to `256Mi`.

## Timeline events
- 2026-05-09T12:00:00Z — deploy v1.3.0 to prod
- 2026-05-09T12:05:00Z — alert fired (5xx rate)
- 2026-05-09T12:30:00Z — rollback initiated
- 2026-05-09T12:47:00Z — service restored

## Alert text
PagerDuty: app-prod-api 5xx rate > 5% for 2m (firing 12:05 UTC)
```

### Output (assembled RCA)

```markdown
# Incident: API 5xx spike during deploy

## Summary

On 2026-05-09, app-prod-api in prod experienced a SEV-2 incident lasting 44 minutes. Pods were OOM-killed and the API returned elevated 5xx responses. The incident was detected via alert.

## Impact

- **Service:** app-prod-api
- **Environment:** prod
- **Severity:** SEV-2
- **Start:** 2026-05-09T12:03:00Z
- **End:** 2026-05-09T12:47:00Z
- **Duration:** 44 minutes

## Timeline

- 2026-05-09T12:00:00Z — deploy v1.3.0 to prod
- 2026-05-09T12:03:00Z — first http-5xx logged
- 2026-05-09T12:05:00Z — alert fired (5xx rate)
- 2026-05-09T12:14:00Z — first oom-kill logged
- 2026-05-09T12:30:00Z — rollback initiated
- 2026-05-09T12:47:00Z — service restored

## Detection

PagerDuty: app-prod-api 5xx rate > 5% for 2m (firing 12:05 UTC)

## Changes in the window

## In-Place Modified
- **deployment.yaml:14-22** — `image` changed from `api:1.2.0` to `api:1.3.0`; `resources.limits.memory` changed from `512Mi` to `256Mi`.

## Root cause

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What is the immediate technical cause?
- What state was the system in when the failure happened?
- Why did it fail now and not earlier?

<!-- Write your answer below. Delete this comment when done. -->

## Contributing factors

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What latent conditions made this incident possible?
- What recent changes (deploys, config, traffic) preceded the incident?
- Were any guardrails missing or bypassed?

<!-- Write your answer below. Delete this comment when done. -->

## Resolution

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What action restored service?
- Who took it?
- When (timestamp)?

<!-- Write your answer below. Delete this comment when done. -->

## Action items

> [!] This section requires human input.
> AI does not generate root cause, contributing factors, resolution, or action items.

**Prompting questions:**

- What will prevent this class of failure?
- Who owns each action?
- When is it due?

<!-- Write your answer below. Delete this comment when done. -->

## Investigation checklist

- [ ] No `## Config snapshots` provided — confirm whether config changes accompanied the deploy.
- [ ] Log triage shows oom-kill ×3 with memory limit halved in deploy diff — confirm whether the new memory limit is the root cause.
```

The example shows: factual auto-fill from artifacts; honesty markers preserved on every human-scaffolded section; investigation checklist surfaces missing artifacts (no `## Config snapshots`) and a concrete follow-up suggestion based on the visible signal/diff correlation.
