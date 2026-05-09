---
name: explain-diff
description: Translates a diff (terraform plan or unified diff) into a
  structured per-change report tagged by change type — additive, removal,
  in-place-modify, replace, or rename. Use when reviewing a plan before apply,
  reading an unfamiliar PR, or auditing what a deploy will change. Does not
  judge whether a change is risky — see analyze-tf-plan and audit-helm-chart.
license: Apache-2.0
metadata:
  mode: read-only
  blast-radius: none
  approval: none
  environments: [dev, staging, prod]
  escalation: |
    If the input does not match either supported format (terraform plan or
    unified diff), return a single entry under "## Unsupported" with the
    detected shape and recommend the per-domain skill (e.g. analyze-tf-plan
    for tf-plan-style audit, audit-helm-chart for Helm values audit). Stop.
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context: []
allowed-tools: Read Grep
---

# `explain-diff`

A diff translator. Given a diff (terraform plan output or unified diff), produce a structured per-change report tagged by change type — `additive`, `removal`, `in-place-modify`, `replace`, or `rename`. The skill describes structural change; it does not judge whether a change is safe.

## When to invoke

- **Pre-apply review** — before `terraform apply`, `kubectl apply`, or `helm upgrade`, when the engineer needs to know what is about to change.
- **PR review** — when reading an unfamiliar diff in a pull request.
- **Deploy-impact triage** — when a deploy is being planned and the engineer needs a checklist of what will move.

Do NOT invoke this skill for:

- Risk or blast-radius judgment. Use `analyze-tf-plan` (Article 3) for terraform plans and `audit-helm-chart` (Article 4) for Helm values.
- Schema validation of the changed resources. Use `analyze-yaml` for the resulting K8s manifests.
- Cross-file impact analysis (e.g., "this rename breaks 5 callers"). Different skill; not in v0.1 catalog.

## Inputs

- A diff as raw text, OR
- A path to a file containing the diff.

Optional natural-language scoping is **tag-based**, not risk-based. Examples:

- "only show removals" → emit `## Removed` only.
- "skip additive changes" → omit `## Additive`.

The skill does NOT interpret phrasings like "destructive" or "risky" — those imply judgment, which this skill does not perform.

## Workflow

1. **Format detection.** Inspect the input:
   - If the input contains a line matching `# .+ will be (created|destroyed|updated|read|replaced)` OR the plan summary line `Plan: \d+ to add, \d+ to change, \d+ to destroy.`, treat as `terraform-plan`.
   - Otherwise, treat as `unified` (covers git diff, kubectl diff, helm-diff plugin output, and any standard unified patch).
   - If the input matches neither pattern, emit a single `## Unsupported` section per the escalation rule and stop.
2. **Format dispatch.** Load the matching `references/formats/<format>.md` and apply its parsing rules to extract per-change entries. For very large inputs that arrived as a file path, prefer using `Grep` to pre-filter candidate sections rather than loading the full file into context.
3. **Tag each entry.** Apply the change-type tagging from `references/change-types.md` based on format-specific markers.
4. **Apply truncation.** Each section caps at 30 entries; emit `… and N more (see full diff for details).` when over the cap. The Summary line still reflects total counts, not truncated counts.
5. **Render output.** Use the exact format below.

## Output format

Always emit exactly six sections, in this order, even when a section has no entries.

```markdown
## Additive
- **<resource or file:path>** — <one-line description>.

## Removed
- **<resource or file:path>** — <one-line description>.

## In-Place Modified
- **<resource or file:path>** — <one-line description>.

## Replaced
- **<resource or file:path>** — <one-line description>.

## Renamed
- **<old-path> → <new-path>** — <one-line description>.

## Summary
N additions, M removals, K modifications, L replacements, X renames. Format detected: <terraform-plan|unified>.
```

When a section has no findings, emit:

```markdown
## Additive
None.
```

When the input matches neither format, emit a single section instead of the six:

```markdown
## Unsupported
- **<root>** — input did not match terraform-plan or unified-diff signatures. <Detected shape: brief description>. Recommended: <per-domain skill name>.
```

## What this skill is NOT

- A risk auditor. Tags are structural; the skill never says a change is "safe" or "destructive". For terraform-plan risk, use `analyze-tf-plan`. For Helm values, use `audit-helm-chart`.
- A schema validator. For the K8s manifests that result from a diff, use `analyze-yaml`.
- A cross-file impact analyzer.
- A summarizer. The skill enumerates each change up to the truncation cap; it does not collapse changes into prose.

## References

- Output contract and tag definitions: `references/change-types.md`.
- Per-format parsing rules: `references/formats/<format>.md`.
