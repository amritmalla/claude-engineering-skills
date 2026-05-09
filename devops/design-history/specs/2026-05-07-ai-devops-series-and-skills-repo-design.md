# AI-Augmented DevOps Series + claude-devops-skills Repo — Design

**Date:** 2026-05-07
**Author:** Amrit Malla
**Status:** Approved (brainstorming complete; implementation plan pending)
**Supersedes:** `devops-for-dev/00_series_plan_updated.md` (moved to `devops-for-dev/archive/`)

---

## 1. Thesis & Positioning

### Core thesis
> AI becomes operationally useful when engineering knowledge is packaged into reusable, contract-bound skills. The series is the build log of one such skill repository, applied to a real system.

### Co-deliverables
The article series and the open-source skill repository are designed and shipped together. A reader arriving at Article 1 receives two `git clone` commands:

1. `futsal-booking` — the persistent demo system (Angular · Spring Boot · PostgreSQL · AWS EKS)
2. `claude-devops-skills` — the operational intelligence layer

The series is *the build log* of the second repo applied to the first.

### Audience & tone (unchanged from prior plan)
- **Primary:** Mid–senior developers operating across the dev → deploy boundary.
- **Secondary:** DevOps and SRE engineers who want operational credibility, not hype.
- **Tone:** Peer-to-peer, architecture-first, operationally honest. Never tutorial.

### Positioning constraints
- Not an AI-tutorial series, not a tool-comparison series.
- Must demonstrate AI as an *operational system layer*, not augmentation alone.
- Maturity arc across the 8 articles: **Augmentation → Collaboration → Human-in-the-loop → Autonomy.**

---

## 2. Repository Architecture

### Repo: `claude-devops-skills/` (Apache-2.0)

Skills follow the [agentskills.io](https://agentskills.io/specification) specification. The repo layers shared context, governance policies, and documentation alongside the spec-compliant skill directories — the spec is a *skill* spec, not a *repository* spec, so this composition is conformant.

```
claude-devops-skills/
├── skills/                       # agentskills.io-compliant skill dirs
│   └── <skill-name>/
│       ├── SKILL.md              # frontmatter + body
│       ├── references/           # progressive-disclosure docs
│       ├── scripts/              # optional executables
│       └── assets/               # optional templates / data
├── shared-context/               # cross-skill operational context
│   ├── system-architecture.md
│   ├── aws-environments.md
│   └── naming-conventions.md
├── policies/                     # named governance policies, referenced by skills
│   ├── production-approval.md
│   ├── destructive-change.md
│   └── escalation-paths.md
├── docs/
│   ├── SKILL_CONTRACT.md         # the contract template
│   ├── CONTRIBUTING.md
│   ├── GOVERNANCE.md
│   └── architecture.md
├── examples/                     # end-to-end usage walkthroughs
├── LICENSE                       # Apache-2.0
└── README.md
```

### Skill contract — required `metadata` fields

Every skill in the repo declares the following 8 metadata fields. They live inside the agentskills.io `metadata` block, which the spec defines as a free-form key-value map. `allowed-tools` (a top-level spec field) is also required.

```yaml
---
name: analyze-tf-plan
description: Analyzes a Terraform plan output to flag destructive changes,
  drift from convention, and missing safety guards. Use before terraform apply.
license: Apache-2.0
metadata:
  mode: read-only            # read-only | advisory | mutating
  blast-radius: none         # none | local | cluster | production
  approval: human-review     # none | human-review | production-gate
  environments: [dev, staging, prod]
  escalation: |
    If plan contains resource deletions affecting RDS, EKS, or VPC peering,
    halt and require explicit human acknowledgment in chat.
  owner: "@amritmalla"
  version: "0.1.0"
  requires-context:
    - shared-context/aws-environments.md
    - shared-context/naming-conventions.md
allowed-tools: Read Bash(terraform:*) Bash(jq:*)
---
```

**Field semantics:**

| Field | Purpose |
|---|---|
| `mode` | Whether the skill reads, advises, or mutates state. Determines review gate. |
| `blast-radius` | Worst-case impact scope if the skill misbehaves. Drives approval requirement. |
| `approval` | Required human-in-the-loop checkpoint before/during execution. |
| `environments` | Allow-list of environments where this skill may run. |
| `escalation` | Free-text rule for what to do when the skill is uncertain or hits a guard. |
| `owner` | Maintainer responsible for the skill. |
| `version` | Semver per-skill, independent of repo version. |
| `requires-context` | Paths to `shared-context/*.md` files this skill depends on. |

**Evolution path.** v0.1 freezes these 8 fields. After v0.5, evaluate adding structured `inputs`/`outputs` schemas and `failure-modes` enumerations once contributor patterns stabilize. Not added at v0.1 to keep the contribution barrier low.

### Shared-context and policies
- **`shared-context/`** holds operational context that multiple skills need (system architecture, environment list, naming conventions). Skills reference these files via `metadata.requires-context`. This is the "operational memory" layer — versioned with the repo, not embedded inside any single skill.
- **`policies/`** holds named governance documents (`production-approval.md`, `destructive-change.md`, `escalation-paths.md`). Skills reference policies inline in their `SKILL.md` body when relevant. Policies are the rules; skills implement behavior bounded by them.

---

## 3. Article Restructuring

The 8-article structure is preserved. Two anchor changes:

- **Article 2** introduces the repo as the answer to "prompts don't scale operationally." This is the framework moment.
- **Article 7** returns to the repo at depth: now that the reader has used 13+ skills across articles 3-6, they learn to *design* them. This is the payoff moment.

Articles 3-6 each contribute a themed bucket of skills as they're written. The maturity arc remains: **Augmentation (1-3) → Collaboration (4-5) → Human-in-the-loop (6-7) → Autonomy (8).**

| # | Title | Repo role | Skills introduced |
|---|---|---|---|
| 1 | **The System We'll Break** | Reader clones both repos. Architecture walkthrough of futsal-booking. **Ends on operational tension** — an intermittent failure, deliberately unresolved. | None (foundationals already in v0.1) |
| 2 | **From Prompts to Operational Skills** *(retitled)* | Repo's coming-out moment. *"A prompt is ephemeral; a skill is operational memory."* Walks one foundational skill end-to-end. Introduces the contract. | Showcases foundationals |
| 3 | **AI-Driven Infrastructure as Code** | Skills audit Terraform plans, detect drift, flag destructive change. tfstate corruption scenario. | IaC bucket (4) |
| 4 | **Kubernetes Deployments: Helm, Kustomize & the Complexity Wall** | Skills audit Helm charts, diagnose rollouts, inspect pod security. | K8s bucket (3) |
| 5 | **GitOps and the AI-Orchestrated Release Loop** | Skills explain ArgoCD drift, score rollback risk, summarize deployment diffs. | GitOps bucket (3) |
| 6 | **AI Observability & Autonomous Incident Response** | **Emotional peak.** Skills diagnose CrashLoopBackOff, correlate signals, propose remediation. **Includes one explicit AI failure** (hallucinated remediation → human override). | Observability/IR bucket (3) |
| 7 | **Designing Operational AI Skills** *(pivoted from "Prompt Engineering")* | Repo's depth moment. Reader learns skill composition, hallucination containment, escalation policy, deterministic outputs. | Skill design meta-bucket (2) |
| 8 | **The Autonomous Pipeline: Closing the Loop** | Full futsal-booking lifecycle running on the skill ecosystem. Governance, approval gates, audit. Honest "what AI still cannot safely automate" closer. | Autonomy/governance bucket (2) |

### Cross-article continuity
Every article references the repo's current state at its moment in the series ("at this point, the repo has 7 skills; we're adding 3 more"). The `git tag` history *is* the series.

---

## 4. Skill Catalog (Named, Not Designed)

22 skills total. Names + one-line descriptions only — each skill gets its own brainstorming session before implementation. Names are working titles; per-skill brainstorms can rename.

### Foundational (5) — ship in v0.1, before Article 1

| Skill | Purpose |
|---|---|
| `analyze-yaml` | Parse, validate, and explain arbitrary YAML configs (K8s, Helm, GH Actions, etc.) |
| `summarize-logs` | Condense multi-thousand-line log output into ranked findings + likely causes |
| `explain-diff` | Translate any unified diff (Terraform plan, kubectl diff, git diff) into operational impact |
| `generate-rca-summary` | Produce structured RCA from incident artifacts (logs, timeline, config snapshots) |
| `kubectl-explain` | Explain raw `kubectl` output in operational terms; surface what's actually wrong |

### IaC bucket (4) — Article 3 → repo v0.3
- `analyze-tf-plan` — flag destructive/drift/security issues before apply
- `detect-tf-drift` — compare live state against Git, classify drift severity
- `flag-destructive-change` — hard-stop skill for resource deletions, references `policies/destructive-change.md`
- `audit-tf-security` — surface IAM/network/encryption misconfigs in HCL

### Kubernetes bucket (3) — Article 4 → repo v0.4
- `audit-helm-chart` — security + maintainability audit of a chart pre-deploy
- `diagnose-rollout` — interpret a stuck/failed rollout, propose next action
- `inspect-pod-security` — surface privileged-container, root-user, capability issues

### GitOps bucket (3) — Article 5 → repo v0.5
- `explain-argocd-drift` — translate ArgoCD drift diff into operational meaning
- `rollback-risk-analysis` — score the risk of rolling back a given revision
- `summarize-deployment-diff` — turn a deploy diff into a release-note-grade summary

### Observability / Incident Response bucket (3) — Article 6 → repo v0.6
- `diagnose-crashloop` — `CrashLoopBackOff` triage from pod logs + events
- `correlate-incident-signals` — fuse logs, metrics, recent deploys into one timeline
- `propose-remediation` — suggest fix options with blast-radius tags **(this is the skill that fails in Article 6)**

### Skill design / meta bucket (2) — Article 7 → repo v0.7
- `validate-skill-contract` — lint a SKILL.md against the contract template
- `lint-skill-metadata` — catch missing/invalid metadata fields, suspicious blast-radius claims

### Autonomy / governance bucket (2) — Article 8 → repo v1.0
- `enforce-approval-gate` — block mutating skills from running without recorded human approval in `prod`
- `audit-skill-usage` — produce an audit trail of which skills ran, where, with what approvals

**Total: 22 skills.** Slight headroom (target was ~25); 2-3 may be added during per-skill brainstorms if real gaps emerge.

---

## 5. Per-Article Recurring Sections

The original 9-section template (Hook → Problem → Solution → Hands-On → AI Integration → Trade-offs → Takeaways → Try This Today → What's Next) is preserved. **Five new sections** are inserted:

| Section | Purpose | Position in article |
|---|---|---|
| **Skill Introduced** | Which skill(s) this article adds to the repo | After Hands-On |
| **Safety Boundary** | What the skill is *not* allowed to do, citing its `metadata` + referenced policy | After Skill Introduced |
| **Human Approval Point** | The exact moment in the workflow where a human stays in the loop | After Safety Boundary |
| **Operational Reality** | What AI missed; what humans still had to do | After AI Integration |
| **Production Notes** | Real-world cautions: token cost, latency, audit, RBAC implications | Before Trade-offs |

These sections enforce the "operationally credible" tone across every article — readers see governance, honesty, and limits in every piece, not just Article 6.

---

## 6. Demonstrative Scoreboard + Operational Reality

Two paired devices, both run every article from Article 3 onward.

### Demonstrative Scoreboard
Scenario-based, not metric-aggregate. Each row is a concrete before/after from the futsal-booking demo, framed explicitly as *"demonstrative scenarios from this system, not production telemetry."*

Example row format:
> **CrashLoopBackOff diagnosis** — *Before:* 12 manual log queries, ~47 minutes. *After:* 1 skill invocation surfacing root cause in ~4 minutes. *Caveat:* synthetic incident on the demo cluster.

The scoreboard accumulates across articles. **Article 8 displays the full table** as the closing artifact.

### Operational Reality (counterweight)
Every article documents at least one thing AI got wrong, missed, or required human override on. Article 6 is where this peaks (the explicit AI failure scenario where `propose-remediation` hallucinates a rollback).

This pairing is the credibility device: positive progression in the scoreboard, honest failures in Operational Reality. Without the counterweight, the scoreboard reads as marketing.

---

## 7. Release Cadence

Repo releases tag with the article they accompany. The git tag history is the visible record of the series.

| Repo version | Ships with | Contents added |
|---|---|---|
| `v0.1` | **Before Article 1** | Skeleton, all governance docs (`SKILL_CONTRACT.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`, `architecture.md`), 3 named policies, shared-context stubs, **5 foundational skills fully built**, 1 example walkthrough |
| `v0.2` | Article 2 | Walkthrough material referenced in the article; no new skills |
| `v0.3` | Article 3 | IaC bucket (4 skills) |
| `v0.4` | Article 4 | K8s bucket (3 skills) |
| `v0.5` | Article 5 | GitOps bucket (3 skills) |
| `v0.6` | Article 6 | Observability/IR bucket (3 skills) |
| `v0.7` | Article 7 | Skill-design meta bucket (2 skills) |
| `v1.0` | Article 8 | Autonomy/governance bucket (2 skills); `CHANGELOG.md` doubles as series index |

Each release tag's notes link to the article it accompanies.

### Article publishing cadence (unchanged from prior plan)
- Weekly, same day/time.
- Write 2 articles ahead before launch.
- Hashnode first → Dev.to (+48h) → Medium (+48h) → LinkedIn summary on publish day.

---

## 8. Governance Model (v0.1)

Lightweight, single-maintainer to start. `GOVERNANCE.md` says so honestly.

- **Maintainer:** Amrit Malla (single maintainer at v0.1)
- **Contribution flow:** PR → `validate-skill-contract` runs in CI → human review → merge
- **Skill review checklist** (in `CONTRIBUTING.md`):
  - Contract complete (all 8 metadata fields, `allowed-tools`)?
  - `blast-radius` claim plausible against skill body?
  - Referenced policies exist?
  - `owner` set?
  - `version` follows semver?
- **Versioning:** semver per skill (in `metadata.version`), separate from repo version (in git tags)
- **Audit:** `audit-skill-usage` (Article 8 skill) consumes a structured log format defined in `docs/architecture.md`. The log format is specified at v0.1; the skill that consumes it ships at v1.0.

---

## 9. Out of Scope (for this design)

These are explicitly deferred to per-skill or per-article work:

- **Per-skill internal design.** Each of the 22 skills gets its own brainstorming session producing its own spec doc.
- **Implementation plan.** Sequencing of "scaffold repo → write contract docs → design 5 foundational skills → publish v0.1 → start Article 1" is the next step (writing-plans skill).
- **Article drafts.** This design specifies *structure*; article writing happens later, after v0.1 ships.
- **Tooling decisions per article** (e.g., whether Article 3's primary AI tool is Amazon Q Developer vs. Claude). Original plan's tool assignments are preserved; per-article writing can refine.
- **CI implementation details.** `validate-skill-contract` running in CI is specified in intent; the GitHub Actions workflow is implementation work.
- **Hosting decisions** for the repo (assumed: GitHub, public, Apache-2.0).

---

## 10. Key Principles to Preserve

These constraints guide all downstream work and should be referenced when per-skill brainstorms or article drafts drift:

1. **The repo is real, not a narrative device.** Every skill in v0.1+ must actually run.
2. **Every skill has all 8 contract fields.** No exceptions until the v0.5 evolution review.
3. **Every article ships a tagged release.** No untagged article publications.
4. **Every article includes Operational Reality.** No article reads as pure AI success.
5. **No skill bypasses its declared `approval` gate.** The contract is binding, not advisory.
6. **Tone: peer-to-peer, architecture-first, operationally honest.** No marketing language, no hype.

---

*End of design document.*
