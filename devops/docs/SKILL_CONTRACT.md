# Skill Contract

Every skill in this repository must satisfy this contract before it can be merged. Read this document in full before opening a pull request.

## Specification reference

Skills in this repo conform to the [agentskills.io specification](https://agentskills.io/specification). That spec defines the base frontmatter schema and the optional `metadata` block. This contract layers 8 required `metadata` fields on top of the spec. All 8 fields are mandatory here regardless of how the upstream spec classifies them; a skill that omits any one of them will fail linting and will not be merged. The agentskills.io spec governs everything not explicitly overridden below.

## Frontmatter overview

Every `SKILL.md` file must have a YAML frontmatter block containing exactly these top-level fields:

| Field | Required |
|---|---|
| `name` | yes |
| `description` | yes |
| `license` | yes |
| `metadata` | yes |
| `allowed-tools` | yes |

## Field rules

### `name`

- Max 64 characters.
- Lowercase alphanumeric characters and hyphens only.
- No leading, trailing, or consecutive hyphens.
- MUST match the parent directory name exactly.

### `description`

- 1–1024 characters.
- Must describe what the skill does and when to invoke it.

### `license`

- A valid SPDX license identifier.
- Recommended value for skills contributed to this repo: `Apache-2.0`.

### `metadata`

See the [Metadata fields](#metadata-fields) section below.

### `allowed-tools`

- Required and non-empty.
- Space-separated string of pre-approved tool identifiers.
- Glob syntax is supported for subcommands (e.g. `Bash(terraform:*)`).
- Example: `Bash(terraform:*) Read`.
- The agentskills.io spec marks this field experimental/optional; this repo elevates it to required.

## Metadata fields

Each skill must include all 8 fields under the `metadata` key.

| Field | Purpose |
|---|---|
| `mode` | Whether the skill reads, advises, or mutates state. Determines review gate. |
| `blast-radius` | Worst-case impact scope if the skill misbehaves. Drives approval requirement. |
| `approval` | Required human-in-the-loop checkpoint before/during execution. |
| `environments` | Allow-list of environments where this skill may run. |
| `escalation` | Free-text rule for what to do when the skill is uncertain or hits a guard. |
| `owner` | Maintainer responsible for the skill. |
| `version` | Semver per-skill, independent of repo version. |
| `requires-context` | Paths to `shared-context/*.md` files this skill depends on. |

### Allowed values

- `mode`: `read-only` | `advisory` | `mutating`
- `blast-radius`: `none` | `local` | `cluster` | `production`
- `approval`: `none` | `human-review` | `production-gate`
- `environments`: subset of `[dev, staging, prod]`
- `escalation`: free text, must be non-empty if `mode != read-only`
- `owner`: GitHub handle starting with `@`
- `version`: semver (e.g. `0.1.0`)
- `requires-context`: list of relative paths to `shared-context/*.md`

## Worked example

Complete, copy-pasteable frontmatter for the skill `analyze-tf-plan`:

```yaml
---
name: analyze-tf-plan
description: Analyzes a Terraform plan output to flag destructive changes,
  drift from convention, and missing safety guards. Use before terraform apply.
license: Apache-2.0
metadata:
  mode: read-only            # read-only | advisory | mutating
  blast-radius: none         # none | local | cluster | production
  approval: human-review     # none | human-review | production-gate
  environments: [dev, staging, prod]
  escalation: |
    If plan contains resource deletions affecting RDS, EKS, or VPC peering,
    halt and require explicit human acknowledgment in chat.
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context:
    - shared-context/aws-environments.md
    - shared-context/naming-conventions.md
allowed-tools: Read Bash(terraform:*) Bash(jq:*)
---
```

## Body content rules

Markdown after the closing `---` constitutes the skill body. The agent runtime reads this as the primary instruction set.

### Recommended sections

- Step-by-step instructions for what the agent must do.
- Examples of expected inputs and outputs.
- Common edge cases and how to handle them.

### Size limit

Keep the `SKILL.md` body under 500 lines. Move reference material, extended examples, and supporting documentation to `references/*.md` files inside the skill directory.

## Optional directories

Each skill directory may contain the following subdirectories as defined by the agentskills.io spec:

| Directory | Purpose |
|---|---|
| `references/` | Extended documentation, runbooks, and background material the agent may read at runtime. |
| `scripts/` | Helper scripts invoked by the skill body. Must be referenced explicitly in `allowed-tools`. |
| `assets/` | Static files (schemas, templates, sample data) used by the skill or its tests. |

None of these directories are required; include them only when the skill needs them.

## Validation

Run the linter against a skill directory before opening a pull request:

```bash
python scripts/lint-skill.py skills/<skill-name>
```

The linter (`scripts/lint-skill.py`) validates frontmatter schema, enforces all field constraints listed above, and checks that `name` matches the directory name.
