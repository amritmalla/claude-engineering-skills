---
name: analyze-yaml
description: Validates Kubernetes YAML manifests against schema, operational
  conventions, and security checks. Returns structured findings ranked by severity.
  Use when reviewing a manifest before apply, during code review, or when
  triaging an unknown manifest before applying it.
license: Apache-2.0
metadata:
  mode: read-only
  blast-radius: none
  approval: none
  environments: [dev, staging, prod]
  escalation: |
    If the manifest's apiVersion/kind is not in the supported set, return a
    single INFO finding stating the dialect is unsupported and recommend the
    relevant per-domain skill (e.g. audit-helm-chart for Helm values).
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context:
    - shared-context/naming-conventions.md
allowed-tools: Read
---

# `analyze-yaml`

A Kubernetes YAML validator. Given a manifest (raw YAML text, or a path to a `.yaml`/`.yml` file), produce a structured report of schema violations, convention violations, and security smells.

## When to invoke

- **Pre-apply review** — before `kubectl apply` or `helm install` against any cluster.
- **Code review** — when a teammate asks for a second look on a new or changed manifest.
- **Triage** — when an unfamiliar YAML file appears in the repo and the reviewer needs to understand whether it is dangerous.

Do NOT invoke this skill for:

- Helm `values.yaml` (use `audit-helm-chart` once it ships).
- GitHub Actions workflow YAML (no skill yet — note this and stop).
- Generic, dialect-free YAML well-formedness questions (the agent can answer those without a skill).

## Inputs

- A YAML document (string), OR a file path to a YAML document.
- If multiple documents are concatenated with `---`, treat each as an independent manifest and emit one report per document, separated by `---` between reports.

## Workflow

1. **Detect dialect.** Read the top-level `apiVersion` and `kind`.
   - If `apiVersion` matches a recognized Kubernetes API group (`v1`, `apps/v1`, `batch/v1`, `networking.k8s.io/v1`, `rbac.authorization.k8s.io/v1`, `policy/v1`, `autoscaling/v2`), the dialect is `kubernetes`. Continue.
   - Otherwise, emit a single INFO finding using the `unsupported-dialect` rule and stop. Do not attempt to validate.
2. **Detect prod target.** The manifest targets `prod` if EITHER:
   - `metadata.namespace` contains the literal substring `prod`, OR
   - `metadata.labels.Environment` equals `prod`.
   See `references/severity-ladder.md` for full prod-promotion semantics.
3. **Apply rules.** Load `references/dialects/kubernetes.md` and apply each rule in order. For each violation, record: `rule name`, severity (with prod promotion applied), JSONPath of the offending location, one-line problem, one-line fix.
4. **Apply naming convention check.** Load `shared-context/naming-conventions.md` and check `metadata.name` and `metadata.labels` against the rules there. Emit `naming-convention-violation` and/or `missing-required-tags-as-labels` findings as appropriate.
5. **Render output.** Use the exact format below.

## Output format

Always emit exactly four sections, in this order, even when a section has no entries.

```
## Errors
- **<rule-name>** at `<jsonpath>` — <one-line problem>. Fix: <one-line fix>.

## Warnings
- **<rule-name>** at `<jsonpath>` — <one-line problem>. Fix: <one-line fix>.

## Suggestions
- **<rule-name>** at `<jsonpath>` — <observation>.

## Summary
N errors, M warnings, K suggestions.
```

When a section has no findings, emit:

```
## Errors
None.
```

The `## Suggestions` section omits the `Fix:` clause (suggestions are observations, not actions).

For multi-document YAML, emit one block per document with `---` between them and prefix each block with the document index, e.g. `# Document 1: Deployment/api-server`.

## What this skill is NOT

- An auto-fixer. It suggests fixes, never applies them. `mode: read-only` is binding.
- A Helm chart auditor. See `audit-helm-chart` (Article 4).
- A pod-level diagnoser for already-running workloads. See `diagnose-rollout` and `inspect-pod-security` (Article 4).
- A generic YAML linter. Unsupported dialects produce a single INFO and stop.

## References

- Output contract and severity definitions: `references/severity-ladder.md`.
- The full Kubernetes rulebook: `references/dialects/kubernetes.md`.
- Naming and tagging rules used by this skill: `shared-context/naming-conventions.md`.
