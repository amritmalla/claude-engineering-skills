# Kubernetes Dialect — `analyze-yaml` Rulebook

The canonical rule set applied by `analyze-yaml` when the manifest's `apiVersion` is a recognized Kubernetes API group. When a finding is produced, this file is the source of truth for what the rule means and how to fix it.

Each rule below documents:

- **Rule name** — stable identifier emitted in the finding.
- **Severity** — `ERROR`, `WARN`, or `WARN→ERROR in prod`.
- **What it catches** — the condition that triggers the rule.
- **Where to look** — JSONPath in the manifest.
- **Suggested fix** — one-line remediation template.

Severity promotion rules: see `../severity-ladder.md`.

---

## Schema rules (severity: `ERROR`)

These rules catch manifests that will be rejected by the K8s API server.

### `schema-missing-required-field`
- **Severity:** `ERROR`
- **Catches:** A required field for the `kind` is missing (e.g. `Deployment` without `spec.selector`, `Service` without `spec.ports`).
- **Where:** `spec.<field>` (varies by kind).
- **Fix:** Add the required field. See the K8s API reference for the kind.

### `schema-selector-mismatch`
- **Severity:** `ERROR`
- **Catches:** `Deployment.spec.selector.matchLabels` does not match all keys in `spec.template.metadata.labels`.
- **Where:** `spec.selector.matchLabels` and `spec.template.metadata.labels`.
- **Fix:** Make the selector a subset of the template labels.

### `schema-replicas-not-integer`
- **Severity:** `ERROR`
- **Catches:** `spec.replicas` is present but not an integer.
- **Where:** `spec.replicas`.
- **Fix:** Set `spec.replicas` to a non-negative integer.

---

## Convention rules

These rules catch operational smells. Some promote to `ERROR` for `prod` manifests (see `severity-ladder.md` for prod detection).

### `image-tag-latest`
- **Severity:** `ERROR` (always — including non-prod).
- **Catches:** A container image uses the `:latest` tag or has no tag.
- **Where:** `spec.template.spec.containers[*].image`.
- **Fix:** Pin to an explicit version (e.g. `nginx:1.27.2`).

### `missing-resource-requests-limits`
- **Severity:** `WARN` (→ `ERROR` in prod).
- **Catches:** A container has no `resources.requests` and no `resources.limits`.
- **Where:** `spec.template.spec.containers[*].resources`.
- **Fix:** Add both `requests` and `limits` for `cpu` and `memory`.

### `missing-liveness-probe`
- **Severity:** `WARN`.
- **Catches:** A container has no `livenessProbe`.
- **Where:** `spec.template.spec.containers[*].livenessProbe`.
- **Fix:** Add a `livenessProbe` (HTTP, TCP, or exec) appropriate to the workload.

### `missing-readiness-probe`
- **Severity:** `WARN`.
- **Catches:** A container has no `readinessProbe`.
- **Where:** `spec.template.spec.containers[*].readinessProbe`.
- **Fix:** Add a `readinessProbe` so the service does not receive traffic before the workload is ready.

### `replicas-below-two-in-prod`
- **Severity:** `WARN` (→ `ERROR` in prod).
- **Catches:** `Deployment.spec.replicas < 2` for a manifest targeting `prod`.
- **Where:** `spec.replicas`.
- **Fix:** Set `spec.replicas >= 2` in prod, or document the exception.

### `naming-convention-violation`
- **Severity:** `WARN`.
- **Catches:** `metadata.name` does not match the `<env>-<service>-<resource>` pattern from `shared-context/naming-conventions.md`.
- **Where:** `metadata.name`.
- **Fix:** Rename to follow the convention, or document the exception in the manifest's annotations.

### `missing-required-tags-as-labels`
- **Severity:** `WARN`.
- **Catches:** `metadata.labels` is missing one or more of the required tags from `shared-context/naming-conventions.md`: `Environment`, `Service`, `Owner`, `ManagedBy`.
- **Where:** `metadata.labels`.
- **Fix:** Add the missing labels with appropriate values.

---

## Security rules

### `security-context-privileged`
- **Severity:** `ERROR`.
- **Catches:** Any container has `securityContext.privileged: true`.
- **Where:** `spec.template.spec.containers[*].securityContext.privileged`.
- **Fix:** Remove `privileged: true`. If a privileged operation is genuinely required, isolate it to a dedicated workload with documented justification.

### `runs-as-root`
- **Severity:** `WARN` (→ `ERROR` in prod).
- **Catches:** A container does not set `securityContext.runAsUser` to a non-zero UID, OR sets it to `0`.
- **Where:** `spec.template.spec.securityContext.runAsUser` (or per-container override).
- **Fix:** Set `runAsUser` to a non-zero UID (e.g. `1000`). Set `runAsNonRoot: true` for belt-and-suspenders.

### `host-path-volume`
- **Severity:** `ERROR`.
- **Catches:** Any volume in `spec.template.spec.volumes` uses `hostPath`.
- **Where:** `spec.template.spec.volumes[*].hostPath`.
- **Fix:** Replace with a `persistentVolumeClaim` or `configMap`/`secret` as appropriate.

### `added-capabilities`
- **Severity:** `WARN`.
- **Catches:** A container has `securityContext.capabilities.add` non-empty.
- **Where:** `spec.template.spec.containers[*].securityContext.capabilities.add`.
- **Fix:** Drop the added capabilities unless explicitly required. List the required caps in the finding so the reviewer can audit.

### `missing-security-context`
- **Severity:** `WARN`.
- **Catches:** A container has no `securityContext` block at all.
- **Where:** `spec.template.spec.containers[*].securityContext`.
- **Fix:** Add a `securityContext` with at minimum `runAsNonRoot: true` and `allowPrivilegeEscalation: false`.

---

## Rules NOT yet covered

The following are intentionally out of scope at v0.1. They are listed here so contributors do not assume the rulebook is silently incomplete:

- `NetworkPolicy` presence.
- `PodDisruptionBudget` presence (planned for v0.2 when Article 2 ships).
- TLS/cert configuration on `Ingress`.
- ServiceAccount RBAC analysis.
- Per-namespace `ResourceQuota` validation.

To add a rule, append a new section above following the rule template (name, severity, catches, where, fix) and bump the skill's `metadata.version` minor.
