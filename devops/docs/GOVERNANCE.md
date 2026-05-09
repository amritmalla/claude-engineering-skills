# Governance

## Maintainer model

v0.1 ships with a single maintainer: Amrit Malla, GitHub `@amritmalla`.

This will be revisited at v1.0; until then, contribution decisions rest with the maintainer. There is no core team at this stage.

## Decision-making

The maintainer decides on all matters at v0.1: merges, skill lifecycle transitions, breaking changes, and policy updates. Decisions that affect the contract or governance model will be recorded in commit messages or in the relevant document.

Post-v1.0, the project will adopt a documented multi-maintainer model with explicit decision thresholds. That model will be written before the v1.0 tag is applied.

## Versioning

### Per-skill versioning

Each skill carries its own semver string in `metadata.version` (e.g. `0.1.0`). This version is scoped to the skill directory and is independent of any repo-level version.

### Repo versioning

The repository itself is versioned via git tags. Tags track the AI-Augmented DevOps article series:

- `v0.1` — ships before Article 1
- `v1.0` — ships with Article 8

The two version namespaces (per-skill and repo) are independent. A repo tag bump does not imply a version bump for any individual skill.

## Skill lifecycle

Skills move through the following states:

`proposed` → `experimental` → `stable` → `deprecated`

v0.1 skills ship as `stable`. Future skills may enter as `experimental` if they need a soak period before broad use. The lifecycle state is tracked in the skill's `metadata` block or in a CHANGELOG entry, not in `metadata.version`.

## Breaking changes

A breaking change is any modification to a skill that requires callers to update their configuration, invocation pattern, or expected outputs.

When a breaking change is introduced:

1. Bump the skill's major `metadata.version` (e.g. `0.1.0` → `1.0.0`).
2. Record the change in `CHANGELOG.md` under the skill's name and new version.
3. Maintain at least one minor release of the prior major before removing the old behavior. This gives consumers a migration window.

## Audit

The `audit-skill-usage` skill (ships v1.0) will consume structured log entries produced by skill invocations. The log format those entries must conform to is defined in `docs/architecture.md`.

Until v1.0, audit log collection is manual and out of scope.

## Security

Report security vulnerabilities to: `security@example.invalid`

- Replace with real address before v0.1 tag.

Disclosure window: 30 days from the date of private disclosure. The maintainer will acknowledge receipt within 72 hours and provide a remediation timeline within the disclosure window. Public disclosure follows once a fix is available or the window expires, whichever comes first.
