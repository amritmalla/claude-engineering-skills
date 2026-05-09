## System Architecture

> **Status:** stub. This file describes a generic example system. Forkers should replace its contents with their own system's architecture.

## System Overview

The example system used by skills in this repo is a multi-tier web application. Stack:
- **Frontend:** single-page application (SPA)
- **Backend:** REST API
- **Database:** PostgreSQL on AWS RDS
- **Orchestration:** AWS EKS
- **CDN:** AWS CloudFront + S3

This is illustrative, not prescriptive. Skills must work for any equivalent stack; the names below are placeholders forkers replace with their own.

## Components

### Frontend
- Single-page application (SPA)
- Static bundle served via S3 + CloudFront
- CloudFront distribution provides global caching and TLS termination
- Bucket: `<env>-app-frontend-bundle`

### Backend
- REST API
- Containerized (Docker), deployed on AWS EKS
- Service: `api` (ClusterIP)
- Pods scaled via Kubernetes Horizontal Pod Autoscaler
- Health check endpoint: `GET /health`

### Database
- PostgreSQL instance on AWS RDS
- Bouncer proxy: `postgres-bouncer` (ClusterIP in cluster)
- Connection pooling handled by PgBouncer
- Automated backups: daily snapshots, 7-day retention

### Ingress
- AWS ALB Ingress Controller routes traffic
- One ALB per environment
- TLS termination at ALB
- Route: `*.app.<env>.internal` → `api` service

## Component Diagram

```
┌─────────────┐
│    User     │
└──────┬──────┘
       │
       v
┌─────────────────────────────┐
│ CloudFront (global cache)   │
└──────┬──────────────────────┘
       │
       ├──────────────────┬─────────────────┐
       v                  v                 v
   [S3 bundle]      [ALB]          (pre-cached)
    (SPA)            │
                     v
            ┌────────────────────────┐
            │ EKS (app-<env>)        │
            │  ┌──────────────────┐  │
            │  │ api pods         │  │
            │  │ (Service:        │  │
            │  │  ClusterIP)      │  │
            │  └────────┬─────────┘  │
            └───────────┼────────────┘
                        │
                        v
            ┌────────────────────────┐
            │ postgres-bouncer svc   │
            │ (ClusterIP)            │
            └────────┬───────────────┘
                     │
                     v
            ┌────────────────────────┐
            │ RDS PostgreSQL         │
            │ (prod-app-rds-...      │
            │  primary)              │
            └────────────────────────┘
```

## Deployment Topology

### Namespaces
- `app-dev`
- `app-staging`
- `app-prod`

Each namespace is isolated. Cross-namespace traffic is restricted by NetworkPolicy.

### Services
- `api` (ClusterIP) — backend service, exposed via ALB Ingress
- `postgres-bouncer` (ClusterIP) — connection pool to RDS

### Ingress
- Managed by AWS ALB Ingress Controller
- One ALB per environment
- TLS certificate managed via AWS Certificate Manager
- Listener rule: routes traffic on port 443 to `api` service on port 8080

### Storage
- ConfigMaps: application configuration (non-secrets)
- Secrets: database credentials, API keys (stored in AWS Secrets Manager, synced to cluster)
- Persistent volumes: none (stateless design)
