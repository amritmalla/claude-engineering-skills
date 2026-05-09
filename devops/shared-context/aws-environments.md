## AWS Environments

> **Status:** stub. This file describes a generic example environment topology. Forkers should replace its contents with their own.

## Environment List

The example system used by skills in this repo runs across three deployment environments:
- `dev`
- `staging`
- `prod`

## Account & Region Per Environment

| Environment | AWS Account ID | Region(s) |
|---|---|---|
| `dev` | `<dev-account-id>` | `us-east-1` |
| `staging` | `<staging-account-id>` | `us-east-1` |
| `prod` | `<prod-account-id>` | `us-east-1` |

**Note:** Account IDs are placeholders. Replace with real values before any skill is executed against AWS infrastructure.

## Resource Naming Per Environment

All resources follow the naming pattern: `<env>-<service>-<resource>`

Examples:
- `prod-app-api` — production backend service
- `staging-app-rds-primary` — staging RDS primary instance
- `dev-app-frontend-bundle` — dev S3 bucket for SPA bundle
- `prod-app-alb` — production Application Load Balancer
- `staging-app-eks` — staging EKS cluster

See `naming-conventions.md` for complete patterns and tag requirements.

## Network Boundaries

Each environment has its own VPC:
- `app-dev-vpc`
- `app-staging-vpc`
- `app-prod-vpc`

**No peering** between dev, staging, and prod environments. Network isolation is enforced via separate VPCs and restricted IAM cross-account assume roles (if any).

Subnets per VPC:
- Public subnets: ALB, NAT Gateway
- Private subnets: EKS nodes, RDS instance

Cross-environment access (e.g., dev code accessing staging database) is prohibited.

## Account Access Control

IAM roles and policies enforce:
- Developers have read-only access to `prod` (audit logs, metrics)
- Developers have full access to `dev` and `staging`
- Production deployments are gated by approval policy (`policies/production-approval.md`)
- Cross-account assume roles are restricted to automation only (CI/CD pipelines)
