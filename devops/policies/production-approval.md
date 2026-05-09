## Production Approval Policy

## Scope

This policy applies to any skill where `metadata.environments` contains `prod` AND `metadata.mode != read-only`.

## Rule

All production executions require recorded human approval in chat or PR comment before the skill runs. The approval MUST explicitly reference the skill name and version in the format:

```
approve <skill-name>@<version> for prod
```

Example: `approve analyze-tf-plan@0.1.0 for prod`

## What Counts as Approval

Only explicit approvals count:
- "approved"
- "go"
- "ship"
- Direct approval statements that name the skill and version

These do NOT count:
- Silence or lack of objection
- Emoji reactions (thumbs-up, checkmarks, etc.)
- "Looks good" without explicit approval language
- General permission to proceed

Approval must come from a project maintainer with write access to the repository.

## Audit

Every approval is logged via the audit log format defined in `docs/architecture.md`. The log entry captures:
- Skill name and version
- Approver identity (GitHub handle)
- Timestamp
- Environment (`prod`)
- Chat URL or PR comment link

## No Exceptions

Skills MUST NOT execute in production without recorded approval. Pre-deployment testing in `dev` or `staging` does not grant approval for `prod`.
