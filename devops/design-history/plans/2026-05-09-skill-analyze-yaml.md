# `analyze-yaml` Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the `analyze-yaml` skill (foundational; ships in v0.1) — a Kubernetes YAML validator that returns structured, severity-ranked findings.

**Architecture:** Three markdown files inside `claude-devops-skills/skills/analyze-yaml/`. The slim `SKILL.md` body (≤ 200 lines) handles dialect dispatch and the output contract. The K8s ruleset lives in `references/dialects/kubernetes.md` (loaded on demand). The output contract lives in `references/severity-ladder.md` (also loaded on demand by downstream skills that consume this skill's output).

**Tech Stack:** Markdown, YAML frontmatter. No application code. Validation: `claude-devops-skills/scripts/lint-skill.py` (already exists from Batch 7).

**Reference spec:** [docs/superpowers/specs/2026-05-09-skill-analyze-yaml-design.md](../specs/2026-05-09-skill-analyze-yaml-design.md)

**Working directory:** `D:/projects/amt_portfolio_resources`. Branch: `master` (per ongoing user consent).

---

## File Structure

```
claude-devops-skills/skills/analyze-yaml/
├── SKILL.md                                # Task 1: dispatch + output contract
└── references/
    ├── severity-ladder.md                  # Task 2: output contract details
    └── dialects/
        └── kubernetes.md                   # Task 3: full K8s ruleset
```

Build order: Task 2 (severity ladder) → Task 3 (K8s rulebook) → Task 1 (SKILL.md body that references both) → Task 4 (lint + commit).

Reasoning: SKILL.md references the other two files; they should exist before SKILL.md is finalized so the relative links resolve when humans browse the repo. The lint script doesn't follow internal markdown links, but humans do.

---

## Task 1: Create the skill directory + `severity-ladder.md`

**Files:**
- Create: `claude-devops-skills/skills/analyze-yaml/references/severity-ladder.md`
- Create: `claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep` (parent dir for Task 2)

- [ ] **Step 1: Create the directory tree**

Run from repo root:
```bash
mkdir -p claude-devops-skills/skills/analyze-yaml/references/dialects
touch claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep
```

Verify with:
```bash
find claude-devops-skills/skills/analyze-yaml -type d
```

Expected output:
```
claude-devops-skills/skills/analyze-yaml
claude-devops-skills/skills/analyze-yaml/references
claude-devops-skills/skills/analyze-yaml/references/dialects
```

- [ ] **Step 2: Write `severity-ladder.md`**

Write to `claude-devops-skills/skills/analyze-yaml/references/severity-ladder.md` exactly this content:

```markdown
# Severity Ladder — `analyze-yaml` Output Contract

This file defines the three severity levels emitted by `analyze-yaml`. It is the contract that downstream skills (and humans) rely on when reading the skill's output.

## Levels

### `ERROR`
Schema violation OR definite operational hazard. The manifest will fail to apply, OR will apply but cause production damage.

Findings at this level appear in the `## Errors` section of the output.

### `WARN`
Convention violation or operational smell. The manifest applies cleanly but creates technical debt or hidden risk. A small set of rules promote `WARN` → `ERROR` when the manifest targets `prod` (see the dialect rulebook for which).

Findings at this level appear in the `## Warnings` section of the output.

### `INFO`
Observation only, not actionable. Includes the unsupported-dialect notice (when the skill is asked to validate YAML it does not recognize).

Findings at this level appear in the `## Suggestions` section of the output.

## Worked examples

### `ERROR` example

```
## Errors
- **image-tag-latest** at `spec.template.spec.containers[0].image` — uses the `latest` tag, which breaks reproducibility and rollback. Fix: pin to an explicit version (e.g. `nginx:1.27.2`).
```

### `WARN` example

```
## Warnings
- **missing-liveness-probe** at `spec.template.spec.containers[0]` — no `livenessProbe` configured; failed containers will not be restarted automatically. Fix: add a `livenessProbe` with an HTTP, TCP, or exec check appropriate to the workload.
```

### `INFO` example (unsupported dialect)

```
## Suggestions
- **unsupported-dialect** at `<root>` — this manifest appears to be Helm values, which `analyze-yaml` does not validate at v0.1. Use `audit-helm-chart` instead.
```

## Prod promotion

A finding's severity may be promoted from `WARN` to `ERROR` when the manifest targets `prod`. The skill detects `prod` from one of:

1. `metadata.namespace` contains the literal substring `prod` (e.g. `app-prod`, `payments-prod-1`).
2. The manifest has a top-level label `Environment: prod` per `shared-context/naming-conventions.md`.

If neither signal is present, the manifest is treated as non-prod for promotion purposes.

## Output section order

The output always emits sections in this fixed order, even if a section is empty:

```markdown
## Errors
<bullet list, or "None.">

## Warnings
<bullet list, or "None.">

## Suggestions
<bullet list, or "None.">

## Summary
N errors, M warnings, K suggestions.
```

This fixed shape is what downstream skills rely on.
```

- [ ] **Step 3: Verify**

```bash
wc -l claude-devops-skills/skills/analyze-yaml/references/severity-ladder.md
grep -c "^## " claude-devops-skills/skills/analyze-yaml/references/severity-ladder.md
```

Expected: line count > 50; section count ≥ 5 (Levels, Worked examples, Prod promotion, Output section order, plus any nested headings — the count includes `##` and `###` only if grep is set; the regex above counts only `## ` so result will be ≥ 4 — accept anything ≥ 4).

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/analyze-yaml/references/severity-ladder.md \
        claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep
git commit -m "Add analyze-yaml severity ladder + skill directory tree"
```

---

## Task 2: Write the K8s rulebook (`references/dialects/kubernetes.md`)

**Files:**
- Create: `claude-devops-skills/skills/analyze-yaml/references/dialects/kubernetes.md`
- Delete: `claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep` (no longer needed)

- [ ] **Step 1: Write `kubernetes.md`**

Write to `claude-devops-skills/skills/analyze-yaml/references/dialects/kubernetes.md` exactly this content:

```markdown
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
```

- [ ] **Step 2: Remove the placeholder**

```bash
git rm claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep
```

- [ ] **Step 3: Verify**

```bash
wc -l claude-devops-skills/skills/analyze-yaml/references/dialects/kubernetes.md
grep -c "^### " claude-devops-skills/skills/analyze-yaml/references/dialects/kubernetes.md
```

Expected:
- line count > 100.
- `### ` count ≥ 11 (3 schema + 7 convention + 5 security = 15 rule headings).

(Spec section 11 acceptance criteria require: ≥ 3 schema, ≥ 5 convention, ≥ 3 security. This rulebook ships 3 / 7 / 5 — meets all three minimums.)

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/analyze-yaml/references/dialects/kubernetes.md
git rm --cached claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep 2>/dev/null || true
git commit -m "Add Kubernetes dialect rulebook for analyze-yaml"
```

---

## Task 3: Write the slim `SKILL.md`

**Files:**
- Create: `claude-devops-skills/skills/analyze-yaml/SKILL.md`

- [ ] **Step 1: Write `SKILL.md`**

Write to `claude-devops-skills/skills/analyze-yaml/SKILL.md` exactly this content:

````markdown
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

```markdown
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

```markdown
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
````

- [ ] **Step 2: Verify line count**

```bash
wc -l claude-devops-skills/skills/analyze-yaml/SKILL.md
```

Expected: line count is between 60 and 200 (target ≈ 90; hard cap 500 per agentskills.io spec).

- [ ] **Step 3: Verify section count**

```bash
grep -c "^## " claude-devops-skills/skills/analyze-yaml/SKILL.md
```

Expected: ≥ 6 (When to invoke, Inputs, Workflow, Output format, What this skill is NOT, References).

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/analyze-yaml/SKILL.md
git commit -m "Add analyze-yaml SKILL.md (slim body, references rulebook)"
```

---

## Task 4: Lint pass + final verification

**Files:** none modified.

- [ ] **Step 1: Run the contract linter**

```bash
python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/analyze-yaml
```

Expected output:
```
OK: analyze-yaml
```

Exit code 0.

If the linter reports any `FAIL:` lines, STOP and fix the SKILL.md frontmatter. Common issues:
- `requires-context` path mismatch — verify `shared-context/naming-conventions.md` exists relative to repo root.
- `version` not semver — must be `MAJOR.MINOR.PATCH` like `0.1.0`.
- `allowed-tools` empty — must contain `Read`.

After fixing, re-run the linter until it returns `OK:`.

- [ ] **Step 2: Verify the directory shape one final time**

```bash
find claude-devops-skills/skills/analyze-yaml -type f
```

Expected exactly these files (no `.gitkeep` remaining):
```
claude-devops-skills/skills/analyze-yaml/SKILL.md
claude-devops-skills/skills/analyze-yaml/references/severity-ladder.md
claude-devops-skills/skills/analyze-yaml/references/dialects/kubernetes.md
```

If `.gitkeep` is still present under `references/dialects/`, remove it:
```bash
git rm claude-devops-skills/skills/analyze-yaml/references/dialects/.gitkeep
```

- [ ] **Step 3: Acceptance-criteria check (per spec section 11)**

Verify each criterion. Mark all six before moving on.

- [ ] (a) Linter returns `OK: analyze-yaml`. (Step 1.)
- [ ] (b) `SKILL.md` body ≤ 500 lines. Run: `wc -l claude-devops-skills/skills/analyze-yaml/SKILL.md` — confirm ≤ 500.
- [ ] (c) `references/dialects/kubernetes.md` enumerates ≥ 3 schema, ≥ 5 convention, ≥ 3 security rules. Confirmed by Task 2 verification (ships 3 / 7 / 5).
- [ ] (d) `references/severity-ladder.md` defines ERROR, WARN, INFO with one worked example each. Confirmed by Task 1 verification.
- [ ] (e) `metadata.requires-context` paths all resolve. Run: `ls claude-devops-skills/shared-context/naming-conventions.md` — must exist.
- [ ] (f) Unsupported-dialect escalation path documented in body and mirrors `metadata.escalation`. Visible in SKILL.md "Workflow" step 1 and "What this skill is NOT" section.

- [ ] **Step 4: No commit unless cleanup happened in Step 2.**

If a `.gitkeep` had to be removed in Step 2:
```bash
git commit -m "Remove placeholder gitkeep from analyze-yaml/references/dialects"
```

Otherwise, this task ends without a commit.

---

## Self-Review Checklist (run after the four tasks above)

Run this checklist yourself before declaring the skill complete.

- [ ] **Spec coverage:** every section of `2026-05-09-skill-analyze-yaml-design.md` maps to a task above.
  - §1 Purpose → SKILL.md "When to invoke" + description (Task 3).
  - §2 Job framing → SKILL.md "What this skill is NOT" (Task 3).
  - §3 Dialect strategy → SKILL.md Workflow step 1 + escalation in frontmatter (Task 3).
  - §4 Output shape + severity ladder → severity-ladder.md (Task 1) + SKILL.md Output format (Task 3).
  - §5 File layout → directory tree (Tasks 1-3).
  - §6 Frontmatter → SKILL.md frontmatter (Task 3).
  - §7 Body structure → SKILL.md sections (Task 3).
  - §8 K8s rulebook structure → kubernetes.md (Task 2).
  - §9 Severity ladder → severity-ladder.md (Task 1).
  - §10 Out of scope → SKILL.md "What this skill is NOT" + kubernetes.md "Rules NOT yet covered" (Tasks 2-3).
  - §11 Acceptance criteria → Task 4 step 3.
- [ ] **Placeholder scan:** no `TBD`, `TODO`, or "implement later" anywhere in the three skill files.
- [ ] **Type consistency:** the rule names in `kubernetes.md` match the rule names referenced in `severity-ladder.md` worked examples (`image-tag-latest`, `missing-liveness-probe`, `unsupported-dialect`). The output section names (`Errors`, `Warnings`, `Suggestions`, `Summary`) are identical across `severity-ladder.md` and `SKILL.md`.

---

## Out of Scope (do NOT do in this plan)

- Implementing or testing skills other than `analyze-yaml`.
- Adding the Helm-values or GitHub Actions dialects (deferred per spec §10).
- Auto-fix / patch generation (forbidden by `mode: read-only`).
- Structured JSON output mode (deferred to v0.5 per spec §4).
- Any change to `shared-context/`, `policies/`, or `docs/` files (out of skill scope).
