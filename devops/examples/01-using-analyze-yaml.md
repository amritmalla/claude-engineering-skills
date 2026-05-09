# Example: using `analyze-yaml`

This walkthrough shows how to invoke `analyze-yaml` on a real K8s manifest, read its output, and act on one finding. It uses the sample manifest at `examples/sample-deployment.yaml`, which intentionally contains several violations.

This example assumes you are running the skill in an agentic harness that loads `agentskills.io`-compliant skills (e.g., Claude Code, Copilot CLI, Cowork). The skill is invoked through the harness; there is no standalone CLI in v0.1.

## 1. Clone the repo

```bash
git clone <this-repo-url>
cd claude-devops-skills
```

## 2. Inspect the sample manifest

```bash
cat examples/sample-deployment.yaml
```

The sample is a `Deployment` in the `app-prod` namespace. By inspection, several issues are visible: it uses the `:latest` tag, runs as a single replica in prod, has no resource limits, no probes, and the container is `privileged`. The walkthrough's goal is to surface these the way a reviewer would see them through the skill, not by hand.

## 3. Invoke `analyze-yaml` in your harness

Open the harness, point it at the sample, and ask it to run `analyze-yaml`. Exact phrasing depends on the harness; in Claude Code this looks roughly like:

```
> Use the analyze-yaml skill on examples/sample-deployment.yaml.
```

The harness loads the skill (whose contract is at `docs/SKILL_CONTRACT.md`), reads the manifest, applies the rules in `skills/analyze-yaml/references/dialects/kubernetes.md`, and emits a structured report.

## 4. Read the output

A typical run produces something close to this (exact wording depends on the runtime, but the section structure is fixed):

```markdown
## Errors
- **image-tag-latest** at `spec.template.spec.containers[0].image` — uses the `latest` tag, breaking reproducibility. Fix: pin to an explicit version.
- **security-context-privileged** at `spec.template.spec.containers[0].securityContext.privileged` — container runs privileged. Fix: remove `privileged: true`.
- **replicas-below-two-in-prod** at `spec.replicas` — 1 replica in a prod-targeted manifest. Fix: set `spec.replicas >= 2` in prod, or document the exception.

## Warnings
- **missing-resource-requests-limits** at `spec.template.spec.containers[0].resources` — no requests/limits set. Fix: add cpu and memory requests and limits.
- **missing-liveness-probe** at `spec.template.spec.containers[0]` — no livenessProbe configured. Fix: add a livenessProbe appropriate to the workload.
- **missing-readiness-probe** at `spec.template.spec.containers[0]` — no readinessProbe configured. Fix: add a readinessProbe so the service does not receive traffic prematurely.
- **naming-convention-violation** at `metadata.name` — `sample-app` does not match the `<env>-<service>-<resource>` pattern. Fix: rename to follow the convention or document the exception.
- **missing-required-tags-as-labels** at `metadata.labels` — labels `Environment`, `Service`, `Owner`, `ManagedBy` are missing. Fix: add the required labels.

## Suggestions
None.

## Summary
3 errors, 5 warnings, 0 suggestions.
```

The output's section structure (`## Errors` / `## Warnings` / `## Suggestions` / `## Summary`) is fixed by `skills/analyze-yaml/references/severity-ladder.md`. Downstream skills can rely on it.

## 5. Act on one finding

Pick the most severe one and fix it. The `security-context-privileged` finding is a hard `ERROR`. Edit `examples/sample-deployment.yaml`:

```yaml
# before
          securityContext:
            privileged: true

# after
          securityContext:
            privileged: false
            runAsNonRoot: true
            allowPrivilegeEscalation: false
```

Re-run the skill. The `security-context-privileged` finding should disappear. The `missing-security-context` finding should also stay clear because the new `securityContext` block satisfies the convention rule.

This pattern — invoke the skill, read the structured report, fix one finding, re-run — is the intended workflow for every skill in this repo.

## What's next

The other foundational skills work the same way:

- `summarize-logs` triages application logs (paste log output, get severity-ranked signals).
- `explain-diff` translates a `terraform plan` or unified diff into per-change tagged entries.
- `generate-rca-summary` assembles a structured RCA document from labeled-block inputs.
- `kubectl-explain` triages raw `kubectl` output (`get`, `describe`, `events`).

Each skill's `SKILL.md` documents its triggers and inputs. Read those before invoking — they will tell you what each skill is *not* for, which matters as much as what it is for.
