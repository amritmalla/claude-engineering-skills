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
