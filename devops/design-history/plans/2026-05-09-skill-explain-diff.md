# `explain-diff` Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the `explain-diff` skill (foundational; ships in v0.1) — a diff translator that emits a per-change report tagged with one of five structural change types (`additive`, `removal`, `in-place-modify`, `replace`, `rename`).

**Architecture:** Four markdown files inside `claude-devops-skills/skills/explain-diff/`. The slim `SKILL.md` body (~130 lines) handles format detection and the output contract. The output contract lives in `references/change-types.md`. Per-format parsing rules live in `references/formats/terraform-plan.md` and `references/formats/unified-diff.md`. Mirrors the dialect-per-file pattern from `analyze-yaml`.

**Tech Stack:** Markdown, YAML frontmatter. No application code. Validation: `claude-devops-skills/scripts/lint-skill.py` (already exists).

**Reference spec:** [docs/superpowers/specs/2026-05-09-skill-explain-diff-design.md](../specs/2026-05-09-skill-explain-diff-design.md)

**Working directory:** `D:/projects/amt_portfolio_resources`. Branch: `master` (per ongoing user consent).

---

## File Structure

```
claude-devops-skills/skills/explain-diff/
├── SKILL.md                              # Task 4: dispatch + output contract
└── references/
    ├── change-types.md                   # Task 1: tag definitions + worked examples + truncation rule
    └── formats/
        ├── terraform-plan.md             # Task 2: tf plan parsing rules
        └── unified-diff.md               # Task 3: unified diff parsing rules
```

Build order: Task 1 (change-types) → Tasks 2 & 3 (per-format rulebooks) → Task 4 (SKILL.md referencing all three) → Task 5 (lint + acceptance).

---

## Task 1: Create the skill directory + `references/change-types.md`

**Files:**
- Create: `claude-devops-skills/skills/explain-diff/references/change-types.md`
- Create: `claude-devops-skills/skills/explain-diff/references/formats/.gitkeep` (parent dir for Tasks 2-3)

- [ ] **Step 1: Create the directory tree**

```bash
mkdir -p claude-devops-skills/skills/explain-diff/references/formats
touch claude-devops-skills/skills/explain-diff/references/formats/.gitkeep
```

Verify with:
```bash
find claude-devops-skills/skills/explain-diff -type d
```

Expected three lines: skill dir, `references/`, `references/formats/`.

- [ ] **Step 2: Write `change-types.md`**

Write to `claude-devops-skills/skills/explain-diff/references/change-types.md` exactly this content:

```markdown
# Change Types — `explain-diff` Output Contract

This file defines the five change-type tags emitted by `explain-diff`. It is the contract that downstream skills (and humans) rely on when reading the skill's output.

`explain-diff` emits structural tags only. It never classifies a change as "safe" or "risky" — that is the lane of `analyze-tf-plan` (Article 3) and `audit-helm-chart` (Article 4).

## The five tags

| Tag | Meaning | Terraform marker | Unified marker |
|---|---|---|---|
| `additive` | Net-new resource or content | `+ resource ...` | hunk with only `+` lines (no preceding `-` block) |
| `removal` | Existing resource or content removed | `- resource ...` | hunk with only `-` lines |
| `in-place-modify` | Existing resource updated without recreation | `~ resource ...` | hunk with both `+` and `-` lines |
| `replace` | Resource recreated; old destroyed, new created | `+/- resource ...` or `<= resource ...` | (rare in unified — only when a file is wholly replaced) |
| `rename` | Path/name changed but content unchanged | (rare in tf-plan) | `rename from ... rename to ...` (git-diff `R` mode) |

## Worked examples

### `additive`
```
## Additive
- **aws_db_instance.replica** — new RDS replica resource will be created.
```

### `removal`
```
## Removed
- **aws_security_group.legacy** — existing security group will be destroyed.
```

### `in-place-modify`
```
## In-Place Modified
- **aws_db_instance.main** — `instance_class` changes from `db.t3.medium` to `db.t3.large`; `backup_retention_period` changes from 7 to 14.
```

### `replace`
```
## Replaced
- **aws_iam_role.app** — role will be destroyed and re-created (immutable attribute changed).
```

### `rename`
```
## Renamed
- **config/old-name.yaml → config/new-name.yaml** — file renamed; content unchanged.
```

## Output section order

Output always emits exactly six sections in this fixed order, even if a section is empty:

```markdown
## Additive
<bullet list, or "None.">

## Removed
<bullet list, or "None.">

## In-Place Modified
<bullet list, or "None.">

## Replaced
<bullet list, or "None.">

## Renamed
<bullet list, or "None.">

## Summary
N additions, M removals, K modifications, L replacements, X renames. Format detected: <terraform-plan|unified>.
```

When the input does not match either supported format, the skill emits a single section instead:

```markdown
## Unsupported
- **<root>** — input did not match terraform-plan or unified-diff signatures. <Detected shape: brief description>. Recommended: <per-domain skill name>.
```

## Truncation rule

Each section caps at **30 entries**. If more entries exist, the section ends with:

```
… and N more (see full diff for details).
```

The Summary line still reflects the *total* count, not the truncated count.

## Entry format

Each entry takes one of these two forms.

- For terraform plan inputs:
  ```
  - **<resource_address>** — <one-line description>.
  ```
  e.g. `- **aws_db_instance.main** — instance_class changes from db.t3.medium to db.t3.large.`

- For unified diff inputs:
  ```
  - **<file>:<line-range>** — <one-line description>.
  ```
  e.g. `- **config/api.yaml:23-45** — replicas changed from 3 to 2; resource limits added.`

Renames are an exception: their entry uses `<old-path> → <new-path>` instead of `<file>:<line-range>`.

This fixed shape is what downstream skills rely on.
```

- [ ] **Step 3: Verify**

```bash
wc -l claude-devops-skills/skills/explain-diff/references/change-types.md
grep -c "^## " claude-devops-skills/skills/explain-diff/references/change-types.md
grep -c "^### " claude-devops-skills/skills/explain-diff/references/change-types.md
```

Expected:
- line count > 80.
- `## ` section count ≥ 5 (The five tags, Worked examples, Output section order, Truncation rule, Entry format).
- `### ` count ≥ 5 (one per tag's worked example).

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/explain-diff/references/change-types.md \
        claude-devops-skills/skills/explain-diff/references/formats/.gitkeep
git commit -m "Add explain-diff change-types contract + skill directory tree"
```

---

## Task 2: Write `references/formats/terraform-plan.md`

**Files:**
- Create: `claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md`

- [ ] **Step 1: Write the file**

Write to `claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md` exactly this content:

```markdown
# Format: `terraform plan`

Parsing rules for the human-readable output of `terraform plan` (the form printed to stdout, not the binary `.tfplan` file).

`explain-diff` selects this format when the input contains either:

- A line matching `# <resource>.<name> will be (created|destroyed|updated|read|replaced)`, OR
- The plan summary line `Plan: \d+ to add, \d+ to change, \d+ to destroy.`

## Resource block headers

Each resource appears as a block introduced by a comment line like:

```
  # aws_db_instance.main will be updated in-place
  ~ resource "aws_db_instance" "main" {
        ...
    }
```

The resource address is on the comment line: `aws_db_instance.main`. Use this verbatim as the entry's bolded subject.

The five recognized verbs in the comment line:

| Verb | Tag |
|---|---|
| `created` | `additive` |
| `destroyed` | `removal` |
| `updated in-place` | `in-place-modify` |
| `read during apply` | `additive` (data source read; emit under Additive) |
| `replaced` | `replace` |

## Marker characters in resource bodies

The leading character on each line inside a resource block:

| Marker | Meaning |
|---|---|
| `+` | Attribute being created |
| `-` | Attribute being removed |
| `~` | Attribute being changed in place |
| `+/-` | Attribute forces resource replacement |
| `<=` | Read-only data source value |

For tagging the *resource* (the entry), trust the comment-line verb. For the *description* (right side of the entry), summarize attribute-level changes by listing up to three changed attribute names. For example:

```
- **aws_db_instance.main** — `instance_class` changes from `db.t3.medium` to `db.t3.large`; `backup_retention_period` changes from 7 to 14.
```

## Plan summary line

```
Plan: 3 to add, 5 to change, 2 to destroy.
```

Use this line to validate counts. The output's `## Summary` line must reflect the same totals (additions = 3, in-place modifications = 5, removals = 2 in this example).

## Worked example

### Input snippet

```
Terraform will perform the following actions:

  # aws_db_instance.main will be updated in-place
  ~ resource "aws_db_instance" "main" {
        id                = "db-abc123"
      ~ instance_class    = "db.t3.medium" -> "db.t3.large"
      ~ backup_retention_period = 7 -> 14
    }

  # aws_security_group.legacy will be destroyed
  - resource "aws_security_group" "legacy" {
      - id = "sg-789xyz"
    }

Plan: 0 to add, 1 to change, 1 to destroy.
```

### Expected output entries

```
## Additive
None.

## Removed
- **aws_security_group.legacy** — existing security group will be destroyed.

## In-Place Modified
- **aws_db_instance.main** — `instance_class` changes from `db.t3.medium` to `db.t3.large`; `backup_retention_period` changes from 7 to 14.

## Replaced
None.

## Renamed
None.

## Summary
0 additions, 1 removals, 1 modifications, 0 replacements, 0 renames. Format detected: terraform-plan.
```

When humans disagree about a tagging decision, this file is the source of truth.
```

- [ ] **Step 2: Verify**

```bash
wc -l claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md
grep -c "^## " claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md
```

Expected:
- line count > 70.
- `## ` count ≥ 4 (Resource block headers, Marker characters, Plan summary line, Worked example).

- [ ] **Step 3: Commit**

```bash
git add claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md
git commit -m "Add terraform-plan format rules for explain-diff"
```

---

## Task 3: Write `references/formats/unified-diff.md`

**Files:**
- Create: `claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md`

- [ ] **Step 1: Write the file**

Write to `claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md` exactly this content:

```markdown
# Format: unified diff

Parsing rules for unified-diff input. This format covers `git diff`, `kubectl diff`, `helm diff` plugin output, and any standard unified patch.

`explain-diff` selects this format as the fallback when terraform-plan signatures are absent.

## File headers

Each file in a multi-file diff is introduced by:

```
--- a/<path>
+++ b/<path>
```

`<path>` is the file path used in entries.

## Hunk headers

Within a file, each hunk starts with:

```
@@ -L1,N1 +L2,N2 @@ <optional-context>
```

- `L2` is the starting line number on the new side.
- `N2` is the line count of the hunk on the new side.

The entry's `<file>:<line-range>` uses `<path>:L2-(L2+N2-1)`.

## Line markers

Inside a hunk, the leading character on each line:

| Marker | Meaning |
|---|---|
| `+` | Line added |
| `-` | Line removed |
| ` ` (space) | Context line, unchanged |

## Git diff extensions

Git emits additional headers between `diff --git` and the first hunk:

| Header | Meaning |
|---|---|
| `new file mode <octal>` | Whole file is new |
| `deleted file mode <octal>` | Whole file is deleted |
| `rename from <path>` / `rename to <path>` | File renamed (with optional content changes) |
| `similarity index <pct>` | Used in conjunction with rename headers |

## Hunk classification logic

For each hunk in a file, apply these rules in order:

1. If the file has `new file mode` AND the hunk contains only `+` lines → tag `additive` (the whole file is new).
2. If the file has `deleted file mode` → tag `removal` (the whole file is deleted).
3. If the file has `rename from` / `rename to` AND the diff contains no `+`/`-` content lines → tag `rename` only.
4. If the file has `rename from` / `rename to` AND the diff contains `+`/`-` content lines → emit two entries: one `rename`, one `in-place-modify`.
5. Otherwise:
   - Hunk has only `+` lines (and context, no `-` lines) → tag `additive`.
   - Hunk has only `-` lines (and context, no `+` lines) → tag `removal`.
   - Hunk has both `+` and `-` lines → tag `in-place-modify`.

The `replace` tag is emitted only when a file is wholly replaced — i.e., the diff shows the entire file removed AND a new file at the same path added in the same diff. This is rare in unified format.

## Description format

The entry's description is a one-line summary of what the hunk changes. For YAML/JSON files, list up to three changed top-level keys. For code files, list up to three changed function/class names if detectable; otherwise, describe the hunk by line count: e.g., "12 lines added, 4 lines removed."

## Worked example

### Input snippet

```diff
diff --git a/config/api.yaml b/config/api.yaml
index abc123..def456 100644
--- a/config/api.yaml
+++ b/config/api.yaml
@@ -20,7 +20,8 @@ spec:
   replicas: 3
   template:
     spec:
       containers:
-      - image: api:1.2.0
+      - image: api:1.3.0
+        imagePullPolicy: IfNotPresent
diff --git a/config/old-name.yaml b/config/new-name.yaml
similarity index 100%
rename from config/old-name.yaml
rename to config/new-name.yaml
```

### Expected output entries

```
## Additive
None.

## Removed
None.

## In-Place Modified
- **config/api.yaml:20-27** — `image` changed from `api:1.2.0` to `api:1.3.0`; `imagePullPolicy` added.

## Replaced
None.

## Renamed
- **config/old-name.yaml → config/new-name.yaml** — file renamed; content unchanged.

## Summary
0 additions, 0 removals, 1 modifications, 0 replacements, 1 renames. Format detected: unified.
```

When humans disagree about a tagging decision, this file is the source of truth.
```

- [ ] **Step 2: Verify**

```bash
wc -l claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md
grep -c "^## " claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md
```

Expected:
- line count > 80.
- `## ` count ≥ 6 (File headers, Hunk headers, Line markers, Git diff extensions, Hunk classification logic, Description format, Worked example).

- [ ] **Step 3: Remove the placeholder and commit**

```bash
git rm claude-devops-skills/skills/explain-diff/references/formats/.gitkeep
git add claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md
git commit -m "Add unified-diff format rules for explain-diff"
```

---

## Task 4: Write the slim `SKILL.md`

**Files:**
- Create: `claude-devops-skills/skills/explain-diff/SKILL.md`

- [ ] **Step 1: Write `SKILL.md`**

Write to `claude-devops-skills/skills/explain-diff/SKILL.md` exactly this content. The file starts with `---` and ends with the line `- Per-format parsing rules: \`references/formats/<format>.md\`.`. The 4-backtick fences in this prompt wrap the content for transmission only — strip them when writing the file.

````markdown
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
````

- [ ] **Step 2: Verify line count**

```bash
wc -l claude-devops-skills/skills/explain-diff/SKILL.md
```

Expected: line count between 90 and 200 (target ≈ 130; hard cap 500 per agentskills.io spec).

- [ ] **Step 3: Verify section count**

```bash
grep -c "^## " claude-devops-skills/skills/explain-diff/SKILL.md
```

Expected: ≥ 6 (When to invoke, Inputs, Workflow, Output format, What this skill is NOT, References).

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/explain-diff/SKILL.md
git commit -m "Add explain-diff SKILL.md (slim body, references contracts)"
```

---

## Task 5: Lint pass + acceptance check

**Files:** none modified (unless cleanup needed in Step 2).

- [ ] **Step 1: Run the contract linter**

```bash
python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/explain-diff
```

Expected output:
```
OK: explain-diff
```

Exit code 0.

If the linter reports any `FAIL:` lines, STOP and fix the SKILL.md frontmatter. Common issues:
- `version` not semver — must be `0.1.0`.
- `allowed-tools` empty — must contain `Read Grep`.
- `requires-context` not a list — must be `[]` (empty list, but the field must be present).

After fixing, re-run the linter until it returns `OK:`.

- [ ] **Step 2: Verify directory shape**

```bash
find claude-devops-skills/skills/explain-diff -type f
```

Expected exactly these 4 files (no `.gitkeep` remaining):
```
claude-devops-skills/skills/explain-diff/SKILL.md
claude-devops-skills/skills/explain-diff/references/change-types.md
claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md
claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md
```

If `.gitkeep` is still present under `references/formats/`:

```bash
git rm claude-devops-skills/skills/explain-diff/references/formats/.gitkeep
git commit -m "Remove placeholder gitkeep from explain-diff/references/formats"
```

- [ ] **Step 3: Acceptance criteria check (per spec section 13)**

Confirm each of the 8 criteria from the spec. Mark all eight before declaring the skill complete.

- [ ] (a) Linter returns `OK: explain-diff`. (Step 1.)
- [ ] (b) `SKILL.md` body ≤ 500 lines. Confirm: `wc -l claude-devops-skills/skills/explain-diff/SKILL.md`.
- [ ] (c) `change-types.md` defines all 5 tags with worked examples. Run: `grep -c "^### \`" claude-devops-skills/skills/explain-diff/references/change-types.md` — expect ≥ 5 (one per `### \`tag\``-style heading in the worked-examples section).
- [ ] (d) `formats/terraform-plan.md` exists and contains a worked example. Run: `grep -c "Worked example" claude-devops-skills/skills/explain-diff/references/formats/terraform-plan.md` — expect ≥ 1.
- [ ] (e) `formats/unified-diff.md` exists and contains a worked example. Run: `grep -c "Worked example" claude-devops-skills/skills/explain-diff/references/formats/unified-diff.md` — expect ≥ 1.
- [ ] (f) Format-detection regex documented in SKILL.md body. Run: `grep -c "will be (created|destroyed|updated|read|replaced)" claude-devops-skills/skills/explain-diff/SKILL.md` — expect ≥ 1. Run: `grep -c "Plan: \\\\d+ to add" claude-devops-skills/skills/explain-diff/SKILL.md` — expect ≥ 1.
- [ ] (g) Skill body disclaims risk judgment and points at `analyze-tf-plan` AND `audit-helm-chart`. Run: `grep -c "analyze-tf-plan\|audit-helm-chart" claude-devops-skills/skills/explain-diff/SKILL.md` — expect ≥ 2 matches.
- [ ] (h) Truncation rule (30 entries) documented in BOTH `change-types.md` AND `SKILL.md` body. Run: `grep -l "30 entries\|caps at 30" claude-devops-skills/skills/explain-diff/references/change-types.md claude-devops-skills/skills/explain-diff/SKILL.md` — expect both files listed.

- [ ] **Step 4: No commit unless cleanup happened in Step 2.**

This task ends without a commit (no file changes after Task 4). If a `.gitkeep` had to be removed in Step 2, commit it as shown above.

---

## Self-Review Checklist (run after the five tasks above)

Run this checklist yourself before declaring the skill complete.

- [ ] **Spec coverage:** every section of `2026-05-09-skill-explain-diff-design.md` maps to a task above.
  - §1 Purpose → SKILL.md "When to invoke" + description (Task 4).
  - §2 Job framing → SKILL.md "What this skill is NOT" (Task 4).
  - §3 Input format scope → SKILL.md Workflow step 1 + escalation in frontmatter (Task 4).
  - §4 Output shape → change-types.md (Task 1) + SKILL.md Output format (Task 4).
  - §5 Five tags → change-types.md table + tf-plan/unified-diff format docs (Tasks 1-3).
  - §6 File layout → directory tree (Tasks 1-4).
  - §7 Frontmatter → SKILL.md frontmatter (Task 4).
  - §8 Body structure → SKILL.md sections (Task 4).
  - §9 change-types.md → Task 1.
  - §10 terraform-plan.md → Task 2.
  - §11 unified-diff.md → Task 3.
  - §12 Out of scope → SKILL.md "What this skill is NOT" (Task 4).
  - §13 Acceptance criteria → Task 5 step 3.
- [ ] **Placeholder scan:** no `TBD`, `TODO`, or "implement later" anywhere in the four skill files.
- [ ] **Type consistency:**
  - Tag tokens (`additive`, `removal`, `in-place-modify`, `replace`, `rename`) are identical across `change-types.md`, `terraform-plan.md`, `unified-diff.md`, and `SKILL.md`.
  - Output section names (`Additive`, `Removed`, `In-Place Modified`, `Replaced`, `Renamed`, `Summary`, `Unsupported`) are identical across `change-types.md` and `SKILL.md`.
  - Format detected token (`terraform-plan` vs. `unified`) is consistent in all four files.
  - Resource address example `aws_db_instance.main` is consistent across `change-types.md` worked examples and `terraform-plan.md` worked example.

---

## Out of Scope (do NOT do in this plan)

- Implementing or testing skills other than `explain-diff`.
- Adding the Helm-diff plugin format as a distinct file (deferred per spec §12).
- JSON patch (RFC 6902) format (deferred per spec §12).
- Risk / blast-radius judgment — explicitly forbidden by §2 framing.
- Cross-file impact analysis.
- Structured (JSON) output mode (deferred to v0.5 per spec §12).
- Any change to `shared-context/`, `policies/`, or `docs/` files (out of skill scope).
