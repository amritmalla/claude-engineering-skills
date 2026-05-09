# Skill Design — `explain-diff`

**Date:** 2026-05-09
**Skill:** `explain-diff`
**Bucket:** Foundational (ships in v0.1)
**Status:** Approved (brainstorming complete; implementation plan pending)
**Repo:** `claude-devops-skills`

---

## 1. Purpose

A diff translator. The skill takes a diff (terraform plan output or unified diff) and returns a structured per-change report tagged by change type — `additive`, `removal`, `in-place-modify`, `replace`, or `rename`.

This is the third foundational lens in the v0.1 catalog:

- `analyze-yaml` validates state against rules (state validator).
- `summarize-logs` triages signals from log streams (signal triager).
- `explain-diff` translates *change* between two states (change translator).

The skill makes no risk judgment. Risk judgment is the lane of per-domain auditor skills (`analyze-tf-plan` in Article 3, `audit-helm-chart` in Article 4).

## 2. Job Framing — Translator + Change-Type Tagging

The skill performs two things and exactly two:

1. **Translate** each change into a one-line plain-English description.
2. **Tag** each change with one of the five structural types: `additive`, `removal`, `in-place-modify`, `replace`, `rename`.

The skill does NOT:

- Classify changes as "safe" or "destructive". Tags are structural, not judgmental.
- Recommend whether to apply or roll back.
- Perform schema validation on the changed resources.
- Cross-reference impacted dependents ("this rename breaks 5 other files").

Keeping this skill as a structural translator preserves a clean responsibility boundary: this skill *describes* what changed; auditor skills (per-domain) *judge* whether to ship it.

## 3. Input Format Scope — Terraform Plan + Unified Diff

The skill auto-detects between two formats:

### Terraform plan
Detected if the input contains either of:
- `# <resource>.<name> will be (created|destroyed|updated|read|replaced)` (per-resource header lines), OR
- `Plan: \d+ to add, \d+ to change, \d+ to destroy` (the plan summary line).

### Unified diff
The fallback when terraform-plan signatures are absent. Handles `git diff`, `kubectl diff`, `helm diff`, and any standard unified patch output.

### Unsupported
If neither pattern matches, the skill emits a single entry under `## Unsupported` describing the detected shape and pointing the caller at the relevant per-domain skill, then stops.

Format-specific parsing rules live in `references/formats/<format>.md` (one file per format). Adding a new format is a clean append: drop a new file under `references/formats/` and bump the skill's minor version.

## 4. Output Shape — Sections by Change Type

Output is markdown with predictable section structure. Always six sections, in fixed order, even when a section is empty:

```markdown
## Additive
- **<resource or file:path>** — <one-line description>.

## Removed
- ...

## In-Place Modified
- ...

## Replaced
- ...

## Renamed
- ...

## Summary
N additions, M removals, K modifications, L replacements, X renames. <Format detected: terraform-plan|unified.>
```

When a section has no entries: emit `None.` as the section's body.

### Truncation rule
Each section caps at 30 entries. If more entries exist, the section ends with `… and N more (see full diff for details).` The Summary line still reflects the *total* count, not the truncated count.

### Entry format

```
- **<resource or file:path>** — <one-line description>.
```

- For terraform plan: `<resource>` is the resource address (e.g. `aws_db_instance.main`).
- For unified diff: `<file:path>` is the file plus the line range of the hunk (e.g. `config/api.yaml:23-45`).

## 5. Change-Type Tags

Five tags, mapped to format-specific markers.

| Tag | Meaning | Terraform marker | Unified marker |
|---|---|---|---|
| `additive` | Net-new resource or content | `+ resource ...` | hunk with only `+` lines (no preceding `-` block) |
| `removal` | Existing resource or content removed | `- resource ...` | hunk with only `-` lines |
| `in-place-modify` | Existing resource updated without recreation | `~ resource ...` | hunk with both `+` and `-` lines |
| `replace` | Resource recreated; old destroyed, new created | `+/- resource ...` or `<= resource ...` | (rare in unified — only when a file is wholly replaced) |
| `rename` | Path/name changed but content unchanged | (rare in tf-plan) | `rename from ... rename to ...` (git-diff `R` mode) |

Tags are deterministic from diff syntax. The skill never classifies a change as "safe" or "risky" — that is the lane of `analyze-tf-plan` and `audit-helm-chart`.

## 6. File Layout

```
claude-devops-skills/skills/explain-diff/
├── SKILL.md                              # ≈ 130 lines: format detection + dispatch + output contract
└── references/
    ├── change-types.md                   # 5 tag definitions + worked examples + truncation rule
    └── formats/
        ├── terraform-plan.md             # tf plan parsing → change-type-tagged entries
        └── unified-diff.md               # unified diff parsing → change-type-tagged entries
```

This mirrors `analyze-yaml`'s `references/dialects/` pattern: a clean per-format split that makes future format additions a one-file append.

## 7. Frontmatter

```yaml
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
```

All 8 contract metadata fields populated. The skill is `read-only` with `blast-radius: none` — no approval gate needed.

`requires-context: []` — diff translation is generic and independent of org-specific context.

`allowed-tools: Read Grep` — `Read` for loading diff files; `Grep` for pre-filtering very large diffs (e.g., a 1000-file PR diff) without loading the full content into context.

## 8. SKILL.md Body Structure

The body covers (in order):

1. **When to invoke** — three triggers: pre-apply review of a terraform plan, PR review of a code/YAML diff, deploy-impact triage.
2. **Inputs** — raw diff text OR a file path. Optional natural-language scoping is tag-based, not risk-based (e.g., "only show removals" → emit `## Removed` only; "skip additive changes" → omit `## Additive`). The skill never interprets phrasings like "destructive" or "risky" — those imply judgment, which this skill does not perform.
3. **Format detection** — the regex/heuristic from §3, in exact form.
4. **Format dispatch** — load `references/formats/<detected>.md`, apply parsing rules.
5. **Output contract** — exact markdown format, linked to `references/change-types.md`.
6. **Truncation** — explicit cap of 30 entries per section, with overflow marker.
7. **What this skill is NOT** — disclaim risk judgment, point at `analyze-tf-plan` and `audit-helm-chart`.

Target length: ≈ 130 lines. Hard cap: 500 lines per agentskills.io spec.

## 9. `references/change-types.md` — Output Contract

Defines the 5 change-type tags with one worked example each. Includes the format-marker mapping table from §5 and the truncation rule from §4.

This file is the contract that downstream skills (and humans) rely on when reading the skill's output.

## 10. `references/formats/terraform-plan.md` — Terraform Plan Parsing

Documents:

- **Resource block headers:** `# <resource>.<name> will be created` (and the other variants: `destroyed`, `updated`, `read`, `replaced`).
- **Marker characters in resource blocks:** `+` (create), `-` (destroy), `~` (in-place update), `+/-` (replace), `<=` (read or replace).
- **Plan summary line:** `Plan: N to add, M to change, K to destroy.`
- **Resource address extraction:** the line above each block contains the address (e.g., `aws_db_instance.main`).
- **One worked example:** a small terraform plan snippet plus its expected output entries.

When humans disagree about a tagging decision, this file is the source of truth.

## 11. `references/formats/unified-diff.md` — Unified Diff Parsing

Documents:

- **File headers:** `--- a/<path>` / `+++ b/<path>`.
- **Hunk headers:** `@@ -L1,N1 +L2,N2 @@`.
- **Line markers:** `+` (addition), `-` (removal), ` ` (context).
- **Git diff extensions:** `rename from <path>` / `rename to <path>` (git's `R` mode), `new file mode <octal>`, `deleted file mode <octal>`.
- **Hunk classification logic:**
  - Hunk has only `+` lines (and context) → `additive`.
  - Hunk has only `-` lines (and context) → `removal`.
  - Hunk has both `+` and `-` lines → `in-place-modify`.
  - File has `new file mode` AND only `+` lines → `additive` (whole file added).
  - File has `deleted file mode` → `removal` (whole file deleted).
  - File has `rename from` / `rename to` and no `+`/`-` content lines → `rename`.
  - File has `rename from` / `rename to` AND `+`/`-` content lines → `rename` AND `in-place-modify` entries (one each).
- **One worked example:** a small unified diff snippet plus its expected output entries.

## 12. Out of Scope (v0.1)

Explicit deferrals:

- **Risk / blast-radius judgment** — `analyze-tf-plan` (Article 3) and `audit-helm-chart` (Article 4) own this. Deliberate boundary.
- **Helm diff plugin output as a distinct format** — deferred. Helm diff output is mostly unified-style; unified detection covers it well enough at v0.1. Revisit at v0.5 if a real need emerges.
- **JSON patch (RFC 6902) format** — deferred; rare in human review.
- **Cross-file impact analysis** ("this rename breaks 5 other files") — different skill.
- **Structured (JSON) output mode** — deferred to v0.5 along with the broader `outputs`-schema evolution noted in the repo design spec section 2.

## 13. Acceptance Criteria

The skill is complete when:

1. `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/explain-diff` returns `OK: explain-diff`.
2. `SKILL.md` body is ≤ 500 lines (target ≈ 130).
3. `references/change-types.md` defines all 5 tags (`additive`, `removal`, `in-place-modify`, `replace`, `rename`) with at least one worked example each.
4. `references/formats/terraform-plan.md` exists with a worked example.
5. `references/formats/unified-diff.md` exists with a worked example.
6. The format-detection regex from §3 is documented in `SKILL.md` body and matches the spec verbatim.
7. The skill body explicitly disclaims risk judgment and points at both `analyze-tf-plan` and `audit-helm-chart`.
8. The truncation rule (30 entries max per section) is documented in both `change-types.md` and `SKILL.md` body.

---

*End of design document.*
