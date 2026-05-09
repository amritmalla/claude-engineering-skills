## Destructive Change Policy

## Scope

This policy applies to any skill that may:
- Delete resources
- Replace-in-place resources
- Recreate stateful resources

Covered resource types: databases, persistent volumes, IAM roles, VPC components, S3 buckets with content, EKS clusters.

## Rule

A skill MUST halt execution and require explicit human acknowledgment before performing any destructive action. The acknowledgment MUST name the specific affected resource(s).

Example halt message:
```
This operation will delete RDS instance prod-app-rds-primary. 
Acknowledge by replying: acknowledge destructive-change.md prod-app-rds-primary
```

## No-Go List

The following actions are **prohibited** without explicit override. A skill MUST NOT perform these without direct human acknowledgment that names this policy file:

- RDS instance deletion
- EKS cluster deletion
- VPC peering teardown
- S3 bucket deletion with non-empty contents
- Persistent volume deletion in `prod`

## Override Mechanism

Override is granted only via direct human acknowledgment that:
1. Names this policy file explicitly: `policies/destructive-change.md`
2. Identifies the specific resource(s) affected
3. Comes from a project maintainer with write access

Example override:
```
acknowledge policies/destructive-change.md for deletion of prod-app-api-ebs-vol-xyz
```

The override is logged in the audit log (`docs/architecture.md`).

## Audit

Every destructive action attempt and its override (if granted) is recorded with:
- Policy name
- Resource name(s)
- Requester identity
- Timestamp
- Acknowledgment (if override was given)
