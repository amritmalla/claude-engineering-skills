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
