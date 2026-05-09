## Escalation Paths Policy

## When Skills Escalate

A skill stops and escalates to a maintainer when:

1. **Confidence threshold exceeded** — uncertainty above the skill's declared confidence limit.
2. **Imminent policy violation** — the skill detects it is about to violate `production-approval.md`, `destructive-change.md`, or another policy.
3. **Missing required context** — paths listed in `metadata.requires-context` are unreachable or inaccessible.
4. **Ambiguous input** — the skill cannot determine the intended action or environment from available parameters.

## Escalation Channels

**Immediate:** Direct chat with the maintainer in the current session.

**Async:** PR comment prefixed with the label `escalation:`. Example:

```
escalation: skill analyze-tf-plan could not access terraform state at dev/terraform/.  
Required context path metadata.requires-context[0] not reachable.
```

## Skill Responsibility

Every skill with `metadata.mode != read-only` MUST declare its escalation rule in `metadata.escalation`. The rule answers: "Under what conditions does this skill stop and ask?"

Escalation rules MUST be:
- Explicit (not vague)
- Testable (maintainers can verify the rule is followed)
- Recorded in skill metadata under `metadata.escalation`

Example escalation rule:
```yaml
metadata:
  escalation: |
    Stop and escalate if:
    - Terraform plan contains > 10 resource deletions
    - Any resource in the no-go list (policies/destructive-change.md) appears in the plan
    - Confidence in resource matching is < 95%
```

## Escalation Log

Every escalation is recorded in the audit log with:
- Skill name and version
- Timestamp
- Escalation reason (one of: confidence, policy, context, ambiguity)
- Context (details of what triggered the escalation)
- Escalation channel (chat, PR comment, etc.)
- Requester identity
- Resolution (if any)

See `docs/architecture.md` for audit log format and storage.
