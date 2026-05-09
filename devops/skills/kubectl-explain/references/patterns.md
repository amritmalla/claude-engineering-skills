# Pattern Catalog — `kubectl-explain`

The canonical set of patterns `kubectl-explain` recognizes in `kubectl get`, `kubectl describe`, and `kubectl get events` output. When a finding is produced, this file is the source of truth for what the pattern means and what the engineer should look at next.

Each pattern documents:

- **Pattern name** — stable identifier emitted in the finding.
- **Severity** — default level (per `../severity-ladder.md`).
- **Match logic** — regex / column condition / event-text pattern the skill applies to the parsed input.
- **Description** — one-line description that appears in the finding output.
- **Suggested next step** — one-line pointer for the human reading the report.

A pattern is considered to match when at least one resource (or event) in the input satisfies the match logic. For frequency counting, each matching resource counts once; an event repeated for the same pod counts as one match for that pod.

---

## Pod lifecycle (default severity: `CRITICAL`)

These patterns indicate pods are failing or have failed.

### `crashloopbackoff`
- **Severity:** `CRITICAL`
- **Match logic:** `STATUS=CrashLoopBackOff` in `get pods` output, OR an event with `Reason=BackOff` and message containing `Back-off restarting failed container`.
- **Description:** pod has restarted repeatedly and is in CrashLoopBackOff.
- **Suggested next step:** check pod logs for the crash reason.

### `oomkilled`
- **Severity:** `CRITICAL`
- **Match logic:** in `describe pod` output, `Last State: Terminated` with `Reason: OOMKilled`.
- **Description:** container was killed for exceeding its memory limit.
- **Suggested next step:** check container memory limits and recent allocation patterns.

### `failed-pod`
- **Severity:** `CRITICAL`
- **Match logic:** `STATUS=Failed` in `get pods` output (also matches Job pods that exited non-zero).
- **Description:** pod terminated with a failure status.
- **Suggested next step:** run `kubectl describe pod <name>` for the failure reason.

### `evicted-pod`
- **Severity:** `NOTABLE`
- **Match logic:** `STATUS=Evicted` in `get pods` output.
- **Description:** pod was evicted by the kubelet (usually node pressure).
- **Suggested next step:** check node resource pressure and the eviction reason in the pod's status.

---

## Image (default severity: `CRITICAL`)

These patterns indicate the container runtime cannot pull the image.

### `imagepullbackoff`
- **Severity:** `CRITICAL`
- **Match logic:** `STATUS=ImagePullBackOff` in `get pods` output, OR an event with message containing `Failed to pull image`.
- **Description:** kubelet is backing off after repeated image pull failures.
- **Suggested next step:** verify the image tag exists in the registry and that pull credentials are valid.

### `errimagepull`
- **Severity:** `CRITICAL`
- **Match logic:** `STATUS=ErrImagePull` in `get pods` output.
- **Description:** kubelet failed to pull the image (often the first state before ImagePullBackOff).
- **Suggested next step:** check the registry URL, tag, and authentication.

### `image-not-found`
- **Severity:** `CRITICAL`
- **Match logic:** in `describe pod` output, an event with `Reason=Failed` and message containing `not found` together with `manifest unknown` OR `repository does not exist`.
- **Description:** the image reference does not resolve in the configured registry.
- **Suggested next step:** correct the image tag or push the missing image.

---

## Scheduling (default severity: `CRITICAL`)

These patterns indicate pods cannot be scheduled onto nodes.

### `pending-no-node`
- **Severity:** `CRITICAL`
- **Match logic:** `STATUS=Pending` in `get pods` output, AND an event with message matching `0/\d+ nodes are available`.
- **Description:** no node satisfies the pod's scheduling constraints.
- **Suggested next step:** read the full event message for the constraint that failed (taints, resources, affinity).

### `failed-scheduling`
- **Severity:** `CRITICAL`
- **Match logic:** event with `Reason=FailedScheduling`.
- **Description:** the scheduler rejected this pod.
- **Suggested next step:** read the event message for the failed predicate.

### `taints-untolerated`
- **Severity:** `CRITICAL`
- **Match logic:** event message contains `node(s) had untolerated taint` OR `had taints that the pod didn't tolerate`.
- **Description:** the pod lacks tolerations for taints on candidate nodes.
- **Suggested next step:** add the required toleration to the pod spec, or remove the taint from the node.

---

## Probes (default severity: `NOTABLE`)

These patterns indicate kubelet probes are failing on otherwise-running pods.

### `liveness-probe-failed`
- **Severity:** `NOTABLE`
- **Match logic:** event with `Reason=Unhealthy` and message containing `Liveness probe failed`.
- **Description:** kubelet reports liveness probe failure; pod will be restarted if failures continue.
- **Suggested next step:** check the probe definition and the application's `/health` (or equivalent) endpoint.

### `readiness-probe-failed`
- **Severity:** `NOTABLE`
- **Match logic:** event with `Reason=Unhealthy` and message containing `Readiness probe failed`.
- **Description:** kubelet reports readiness probe failure; the service will not route traffic to this pod.
- **Suggested next step:** check the readiness probe definition and the application's startup state.

### `startup-probe-failed`
- **Severity:** `NOTABLE`
- **Match logic:** event with `Reason=Unhealthy` and message containing `Startup probe failed`.
- **Description:** kubelet reports startup probe failure; the pod is not yet considered started.
- **Suggested next step:** check the startup probe `initialDelaySeconds` and the application's startup time.

---

## Resources (default severity: `NOTABLE`)

These patterns indicate cluster resource pressure or quota exhaustion.

### `insufficient-cpu`
- **Severity:** `NOTABLE`
- **Match logic:** event message contains `Insufficient cpu`.
- **Description:** scheduler could not place the pod due to CPU constraints on candidate nodes.
- **Suggested next step:** scale the cluster, lower the pod's CPU request, or remove unused workloads.

### `insufficient-memory`
- **Severity:** `NOTABLE`
- **Match logic:** event message contains `Insufficient memory`.
- **Description:** scheduler could not place the pod due to memory constraints on candidate nodes.
- **Suggested next step:** scale the cluster, lower the pod's memory request, or remove unused workloads.

### `resourcequota-exceeded`
- **Severity:** `NOTABLE`
- **Match logic:** event message contains `exceeded quota` (typically with `Reason=FailedCreate` or similar).
- **Description:** the namespace's `ResourceQuota` denied the request.
- **Suggested next step:** raise the quota or reduce the requested resources.

---

## Workload health (default severity: `NOTABLE`)

These patterns indicate workload-level (Deployment/StatefulSet) health issues visible at the controller level.

### `replica-mismatch`
- **Severity:** `NOTABLE`
- **Match logic:** in `get deploy/sts/ds` output, the `READY` column shows `X/Y` where `X<Y` (or `X/0` for an empty workload). For a `get pods` view, this manifests as fewer Running pods than the deployment expects.
- **Description:** workload has fewer ready replicas than desired.
- **Suggested next step:** check pod-level findings for the cause; this pattern is typically a symptom, not a root signal.

### `rollout-stuck`
- **Severity:** `NOTABLE`
- **Match logic:** in `describe deploy` output, the `Progressing` condition is `False` with `Reason: ProgressDeadlineExceeded`.
- **Description:** rollout has not made progress within its `progressDeadlineSeconds` window.
- **Suggested next step:** see `diagnose-rollout` (Article 4) for rollout-specific diagnosis.

---

## Edge case markers (default severity: `INFO`)

These are not cluster-state patterns — they are status markers the skill emits when it cannot do its job, or when the input is processable but no patterns matched. They appear in the `## Informational` section (or in `## Unsupported` for `unsupported-shape`).

### `unsupported-shape`
- **Severity:** `INFO`
- **Description:** input did not match any of get/describe/events shapes.

### `no-issues-detected`
- **Severity:** `INFO`
- **Description:** input was processable, but no catalog patterns matched.

---

## Adding a pattern

1. Append a new section under the appropriate category, or create a new category section if the pattern does not fit.
2. Document all five fields: name, severity, match logic, description, suggested next step.
3. Bump the skill's `metadata.version` minor.
4. Run the linter to confirm the skill still passes.
