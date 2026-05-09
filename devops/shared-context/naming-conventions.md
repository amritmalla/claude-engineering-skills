## Naming Conventions

> **Status:** stub. This file documents the naming conventions skills in this repo apply when validating resources. Forkers should adapt the pattern and the example values to match their organization.

## Resource Naming

All AWS resources follow this pattern:

```
<env>-<service>-<resource>
```

- `<env>` — one of: `dev`, `staging`, `prod`
- `<service>` — service name (e.g., `app`, `monitoring`, `payments`)
- `<resource>` — resource type and identifier (e.g., `api`, `rds-primary`, `alb`)

Examples:
- `prod-app-api` — production API service
- `staging-app-rds-primary` — staging database primary
- `dev-app-frontend-bundle` — dev frontend S3 bucket
- `prod-app-eks` — production EKS cluster
- `staging-app-postgres-bouncer` — staging connection pool

## Tag Conventions

Every AWS resource MUST have these tags:

| Tag | Format | Example |
|---|---|---|
| `Environment` | Enum: `dev`, `staging`, `prod` | `prod` |
| `Service` | Lowercase, hyphenated | `app-api` |
| `Owner` | GitHub handle, starts with `@` | `@amritmalla` |
| `ManagedBy` | One of: `terraform`, `manual`, `eks`, `helm` | `terraform` |

Example resource tags:
```
Environment=prod
Service=app-api
Owner=@john-smith
ManagedBy=terraform
```

## Skill Name Conventions

Skill names use **lowercase + hyphens**. Names are **verb-first** to clarify intent.

Pattern: `<verb>-<noun>` or `<verb>-<object>`

**Recommended verbs:**
- `analyze-` — interpret data (Terraform plans, logs, metrics)
- `audit-` — check compliance or security posture
- `diagnose-` — identify failures or misconfigurations
- `summarize-` — condense complex information
- `explain-` — provide context or documentation
- `flag-` — highlight issues or risks
- `inspect-` — examine resource state
- `propose-` — suggest actions or configurations
- `correlate-` — connect related events or logs
- `validate-` — verify correctness
- `lint-` — check code/config style
- `enforce-` — apply policies or standards

**Examples (correct):**
- `analyze-tf-plan`
- `audit-iam-policies`
- `diagnose-cluster-health`
- `summarize-cost-report`
- `explain-deployment-failure`
- `flag-untagged-resources`
- `inspect-pod-logs`
- `propose-autoscaling-config`
- `correlate-error-logs`
- `validate-network-config`

**Examples (incorrect):**
- `tf-plan-analyzer` — noun-first, unclear action
- `resource-tagger` — unclear what tagging action occurs
- `cluster-health` — missing verb, ambiguous
