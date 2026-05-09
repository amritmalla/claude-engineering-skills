# claude-devops-skills v0.1 + Article Authoring Guideline — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship `claude-devops-skills` v0.1 (skeleton + governance + 5 foundational skills + lint) and produce a per-article authoring guideline. **Does NOT include writing Article 1 in full** — only the reusable guideline + a skeleton outline.

**Architecture:** Repo lives at `claude-devops-skills/` inside `amt_portfolio_resources` during development; split to its own GitHub repo at v0.1 release. Skills follow [agentskills.io spec](https://agentskills.io/specification) with 8 required `metadata` fields + `allowed-tools`. CI lint runs a minimal Node/Python script at v0.1; the proper `validate-skill-contract` skill ships with v0.7. Article guideline lives at `devops-for-dev/AUTHORING_GUIDELINE.md` and is referenced by every article draft.

**Tech Stack:** Markdown, YAML frontmatter, Bash, Python 3 (for lint script), Git. No application runtime needed.

**Reference spec:** [docs/superpowers/specs/2026-05-07-ai-devops-series-and-skills-repo-design.md](../specs/2026-05-07-ai-devops-series-and-skills-repo-design.md)

---

## Phase 1 — Repo Skeleton

### Task 1: Rename the working folder to plural

**Files:**
- Rename: `claude-devops-skill/` → `claude-devops-skills/`

- [ ] **Step 1: Rename via git**

```bash
git mv claude-devops-skill claude-devops-skills
```

- [ ] **Step 2: Verify rename**

```bash
ls claude-devops-skills
git status
```

Expected: `claude-devops-skills` directory exists; `git status` shows the rename.

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "Rename claude-devops-skill -> claude-devops-skills (plural per spec)"
```

---

### Task 2: Create the repo directory tree

**Files:**
- Create: `claude-devops-skills/skills/.gitkeep`
- Create: `claude-devops-skills/shared-context/.gitkeep`
- Create: `claude-devops-skills/policies/.gitkeep`
- Create: `claude-devops-skills/docs/.gitkeep`
- Create: `claude-devops-skills/examples/.gitkeep`
- Create: `claude-devops-skills/scripts/.gitkeep` (for the lint script later)

- [ ] **Step 1: Create empty directories**

```bash
cd claude-devops-skills
mkdir -p skills shared-context policies docs examples scripts
touch skills/.gitkeep shared-context/.gitkeep policies/.gitkeep docs/.gitkeep examples/.gitkeep scripts/.gitkeep
cd ..
```

- [ ] **Step 2: Verify**

```bash
find claude-devops-skills -type d
```

Expected output (order may vary):
```
claude-devops-skills
claude-devops-skills/skills
claude-devops-skills/shared-context
claude-devops-skills/policies
claude-devops-skills/docs
claude-devops-skills/examples
claude-devops-skills/scripts
```

- [ ] **Step 3: Commit**

```bash
git add claude-devops-skills/
git commit -m "Scaffold claude-devops-skills directory tree"
```

---

### Task 3: Add LICENSE (Apache-2.0)

**Files:**
- Create: `claude-devops-skills/LICENSE`

- [ ] **Step 1: Fetch the canonical Apache-2.0 license text**

Download from `https://www.apache.org/licenses/LICENSE-2.0.txt` and save as `claude-devops-skills/LICENSE`. The file should start with:

```
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/
```

and end with the boilerplate "APPENDIX: How to apply the Apache License to your work" section.

- [ ] **Step 2: Verify**

```bash
head -3 claude-devops-skills/LICENSE
```

Expected: shows "Apache License / Version 2.0, January 2004 / http://www.apache.org/licenses/"

- [ ] **Step 3: Commit**

```bash
git add claude-devops-skills/LICENSE
git commit -m "Add Apache-2.0 LICENSE"
```

---

### Task 4: Initial README.md

**Files:**
- Create: `claude-devops-skills/README.md`

- [ ] **Step 1: Write README.md**

```markdown
# claude-devops-skills

An open-source library of operational AI skills for DevOps, built around the [agentskills.io](https://agentskills.io/specification) specification. Designed to be used with Claude Code and similar agentic harnesses.

This repo is the *operational intelligence layer* for the [AI-Augmented DevOps article series](#article-series). Each release tag accompanies an article in the series.

## What's a skill?

A skill is a directory with a `SKILL.md` (YAML frontmatter + instructions) plus optional `references/`, `scripts/`, and `assets/`. See [docs/SKILL_CONTRACT.md](docs/SKILL_CONTRACT.md) for the contract every skill in this repo must follow.

## Repo layout

- `skills/` — agentskills.io-compliant skill directories
- `shared-context/` — cross-skill operational context (system architecture, environments, conventions)
- `policies/` — named governance policies referenced by skills
- `docs/` — repo-level documentation (contract, contributing, governance, architecture)
- `examples/` — end-to-end usage walkthroughs
- `scripts/` — repo tooling (e.g., contract lint)

## Quick start

```bash
git clone <this repo>
cd claude-devops-skills
ls skills/
```

Each skill's `SKILL.md` includes its purpose, required context, safety boundary, and approval requirements.

## Article series

This repo is being developed publicly alongside an 8-article series. The git tag history *is* the series build log. See [docs/architecture.md](docs/architecture.md) for the design.

## License

Apache-2.0. See [LICENSE](LICENSE).
```

- [ ] **Step 2: Verify file exists**

```bash
cat claude-devops-skills/README.md | head -5
```

Expected: shows the title and first paragraph.

- [ ] **Step 3: Commit**

```bash
git add claude-devops-skills/README.md
git commit -m "Add initial README"
```

---

## Phase 2 — Governance Documents

### Task 5: SKILL_CONTRACT.md (the contract template)

**Files:**
- Create: `claude-devops-skills/docs/SKILL_CONTRACT.md`

- [ ] **Step 1: Write the contract document**

Content must include:
1. Reference to agentskills.io spec.
2. The 8 required `metadata` fields with semantics (copy from the spec doc, section 2 "Skill contract").
3. A complete copy-paste template SKILL.md block with all fields populated as comments.
4. Field-by-field allowed values:
   - `mode`: `read-only` | `advisory` | `mutating`
   - `blast-radius`: `none` | `local` | `cluster` | `production`
   - `approval`: `none` | `human-review` | `production-gate`
   - `environments`: subset of `[dev, staging, prod]`
   - `escalation`: free text, must be non-empty if `mode != read-only`
   - `owner`: GitHub handle starting with `@`
   - `version`: semver
   - `requires-context`: list of relative paths to `shared-context/*.md`
5. The `allowed-tools` field is required (not just optional per spec) at this repo's contract level.
6. Worked example (use `analyze-tf-plan` from the spec doc).

Reference the design spec at `../../docs/superpowers/specs/2026-05-07-ai-devops-series-and-skills-repo-design.md` section 2 for canonical wording. Do not paraphrase the field semantics — copy them verbatim to keep the spec and contract aligned.

- [ ] **Step 2: Verify**

```bash
grep -c "^| \`" claude-devops-skills/docs/SKILL_CONTRACT.md
```

Expected: at least 8 (one row per required field in the table).

- [ ] **Step 3: Commit**

```bash
git add claude-devops-skills/docs/SKILL_CONTRACT.md
git commit -m "Add SKILL_CONTRACT with 8 required metadata fields"
```

---

### Task 6: GOVERNANCE.md

**Files:**
- Create: `claude-devops-skills/docs/GOVERNANCE.md`

- [ ] **Step 1: Write GOVERNANCE.md**

Must cover:
1. **Maintainer model:** Single maintainer at v0.1 (Amrit Malla, `@amritmalla`). State this honestly — do not fabricate a "core team."
2. **Decision-making:** Maintainer decides at v0.1; explicit milestone (post-v1.0) for opening up.
3. **Versioning:** Semver per skill (`metadata.version`); repo version (git tags) tracks the article series.
4. **Skill lifecycle:** `proposed` → `experimental` → `stable` → `deprecated`. State that v0.1 skills ship as `stable`.
5. **Breaking changes:** Bump skill major version; record in `CHANGELOG.md`.
6. **Audit:** Reference future `audit-skill-usage` skill (ships v1.0); structured log format defined in `docs/architecture.md`.
7. **Security:** Where to report a security concern (private email).

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/docs/GOVERNANCE.md
git commit -m "Add GOVERNANCE document"
```

---

### Task 7: CONTRIBUTING.md

**Files:**
- Create: `claude-devops-skills/docs/CONTRIBUTING.md`

- [ ] **Step 1: Write CONTRIBUTING.md**

Must cover:
1. **Skill review checklist** (verbatim from design spec section 8):
   - Contract complete (all 8 metadata fields, `allowed-tools`)?
   - `blast-radius` claim plausible against skill body?
   - Referenced policies exist?
   - `owner` set?
   - `version` follows semver?
2. **PR flow:** PR → CI lint runs `scripts/lint-skill.py` → human review → merge.
3. **Skill directory layout:** point at SKILL_CONTRACT.md.
4. **Local lint command:**
   ```bash
   python scripts/lint-skill.py skills/<skill-name>
   ```
5. **Commit message convention:** Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
6. **Code of conduct:** Reference Contributor Covenant 2.1 (link only, no copy at v0.1).

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/docs/CONTRIBUTING.md
git commit -m "Add CONTRIBUTING with review checklist and lint command"
```

---

### Task 8: architecture.md

**Files:**
- Create: `claude-devops-skills/docs/architecture.md`

- [ ] **Step 1: Write architecture.md**

Must cover:
1. **Why this repo exists:** 1-paragraph thesis from the design spec section 1.
2. **agentskills.io conformance:** how this repo composes skills, shared-context, policies on top of the spec.
3. **The 4 layers:** skills, shared-context, policies, examples. Diagram (ASCII or mermaid).
4. **Progressive disclosure:** how the spec's load model (metadata → SKILL.md body → references) interacts with our `requires-context` field.
5. **Audit log format** (referenced by `GOVERNANCE.md` and the future `audit-skill-usage` skill):
   ```yaml
   timestamp: 2026-05-07T11:51:00Z
   skill: analyze-tf-plan
   version: 0.1.0
   environment: prod
   approval-recorded-by: "@amritmalla"
   blast-radius-claimed: none
   outcome: success | escalation | error
   ```
6. **Out of scope at v0.1:** structured input/output schemas, failure-mode enumerations (deferred to v0.5 review per spec section 2 "Evolution path").

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/docs/architecture.md
git commit -m "Add architecture.md with 4-layer model and audit log format"
```

---

### Task 9: Three policy documents

**Files:**
- Create: `claude-devops-skills/policies/production-approval.md`
- Create: `claude-devops-skills/policies/destructive-change.md`
- Create: `claude-devops-skills/policies/escalation-paths.md`

- [ ] **Step 1: Write production-approval.md**

Content:
1. **Scope:** any skill with `metadata.environments` containing `prod` AND `metadata.mode != read-only`.
2. **Rule:** human approval recorded in chat or PR comment before execution. Approval must reference the skill name + version.
3. **What counts as approval:** explicit "approved" / "go" / "ship" from a project maintainer. Not implied.
4. **Audit:** approval is logged via the audit log format in `docs/architecture.md`.

- [ ] **Step 2: Write destructive-change.md**

Content:
1. **Scope:** any skill that may delete, replace-in-place, or recreate stateful resources (databases, persistent volumes, IAM roles, VPC components).
2. **Rule:** halt and require explicit human acknowledgment naming the resource(s).
3. **No-go list:** RDS instance deletion, EKS cluster deletion, VPC peering teardown, S3 bucket deletion with non-empty contents.
4. **Override:** only via direct human override referencing this policy by name in a PR or chat.

- [ ] **Step 3: Write escalation-paths.md**

Content:
1. **When skills escalate:** uncertainty above a threshold, policy violation imminent, missing required context.
2. **Escalation channels:** chat with maintainer (immediate), PR comment with `escalation:` label (async).
3. **Skill responsibility:** every skill with `mode != read-only` must declare its escalation rule in `metadata.escalation`.

- [ ] **Step 4: Verify all three exist**

```bash
ls claude-devops-skills/policies/
```

Expected: `destructive-change.md  escalation-paths.md  production-approval.md`

- [ ] **Step 5: Commit**

```bash
git add claude-devops-skills/policies/
git commit -m "Add production-approval, destructive-change, escalation-paths policies"
```

---

## Phase 3 — Shared Context Stubs

### Task 10: shared-context stub files

**Files:**
- Create: `claude-devops-skills/shared-context/system-architecture.md`
- Create: `claude-devops-skills/shared-context/aws-environments.md`
- Create: `claude-devops-skills/shared-context/naming-conventions.md`

- [ ] **Step 1: Write system-architecture.md**

Content:
1. System overview (Angular frontend, Spring Boot backend, PostgreSQL, AWS EKS).
2. Component diagram (ASCII or mermaid).
3. Deployment topology: namespaces, services, ingress, RDS instance.
4. Mark explicitly: `Status: stub. Will be expanded as Article 1 defines the system in detail.`

- [ ] **Step 2: Write aws-environments.md**

Content:
1. Environment list: `dev`, `staging`, `prod`.
2. Account / region per environment (placeholders OK; mark as such).
3. Naming conventions for resources per environment.
4. Mark explicitly: `Status: stub.`

- [ ] **Step 3: Write naming-conventions.md**

Content:
1. Resource naming: `<env>-<service>-<resource>` pattern.
2. Tag conventions: `Environment`, `Service`, `Owner`, `ManagedBy`.
3. Skill name conventions: lowercase + hyphens, verb-first (`analyze-tf-plan`, not `tf-plan-analyzer`).
4. Mark explicitly: `Status: stub.`

- [ ] **Step 4: Verify**

```bash
ls claude-devops-skills/shared-context/
```

Expected: `aws-environments.md  system-architecture.md  naming-conventions.md`

- [ ] **Step 5: Commit**

```bash
git add claude-devops-skills/shared-context/
git commit -m "Add shared-context stubs (architecture, environments, naming)"
```

---

## Phase 4 — Lint Script (CI Contract Validator)

### Task 11: Implement lint-skill.py

**Files:**
- Create: `claude-devops-skills/scripts/lint-skill.py`

- [ ] **Step 1: Write the lint script**

The script takes one argument (path to a skill directory) and validates:

1. Directory contains `SKILL.md`.
2. `SKILL.md` has YAML frontmatter delimited by `---`.
3. Required top-level fields present: `name`, `description`, `license`, `metadata`, `allowed-tools`.
4. `name` matches parent directory name; matches regex `^[a-z0-9](?:[a-z0-9]|-(?!-))*[a-z0-9]$`; ≤ 64 chars.
5. `description` is non-empty, ≤ 1024 chars.
6. `metadata` contains all 8 required fields: `mode`, `blast-radius`, `approval`, `environments`, `escalation`, `owner`, `version`, `requires-context`.
7. Field values match allowed enums (mode, blast-radius, approval, environments).
8. `version` matches semver regex `^\d+\.\d+\.\d+$`.
9. `owner` starts with `@`.
10. Each path in `requires-context` exists (resolved relative to repo root).
11. If `mode != read-only`, `escalation` must be non-empty.
12. `allowed-tools` is non-empty.

Use `pyyaml` (declare in script docstring; install via `pip install pyyaml`). Exit 0 on pass, 1 on any failure with a clear error message per failure.

```python
#!/usr/bin/env python3
"""Lint a skill directory against the claude-devops-skills contract.

Requires: pip install pyyaml

Usage: python scripts/lint-skill.py skills/<skill-name>
"""
import sys
import re
import yaml
from pathlib import Path

REQUIRED_TOP = ["name", "description", "license", "metadata", "allowed-tools"]
REQUIRED_META = ["mode", "blast-radius", "approval", "environments",
                 "escalation", "owner", "version", "requires-context"]
ALLOWED_MODE = {"read-only", "advisory", "mutating"}
ALLOWED_BLAST = {"none", "local", "cluster", "production"}
ALLOWED_APPROVAL = {"none", "human-review", "production-gate"}
ALLOWED_ENVS = {"dev", "staging", "prod"}
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9]|-(?!-))*[a-z0-9]$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")


def fail(msg, errors):
    errors.append(msg)


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    return yaml.safe_load(text[4:end])


def lint(skill_dir: Path, repo_root: Path):
    errors = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        fail(f"missing {skill_md}", errors)
        return errors

    text = skill_md.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        fail("SKILL.md missing or malformed YAML frontmatter", errors)
        return errors

    for f in REQUIRED_TOP:
        if f not in fm:
            fail(f"missing top-level field: {f}", errors)

    name = fm.get("name", "")
    if name != skill_dir.name:
        fail(f"name '{name}' must match dir '{skill_dir.name}'", errors)
    if not NAME_RE.match(name) or len(name) > 64:
        fail(f"name '{name}' violates naming rules", errors)

    desc = fm.get("description", "")
    if not desc or len(desc) > 1024:
        fail("description must be non-empty and <= 1024 chars", errors)

    meta = fm.get("metadata", {}) or {}
    for f in REQUIRED_META:
        if f not in meta:
            fail(f"missing metadata field: {f}", errors)

    if meta.get("mode") not in ALLOWED_MODE:
        fail(f"metadata.mode must be one of {ALLOWED_MODE}", errors)
    if meta.get("blast-radius") not in ALLOWED_BLAST:
        fail(f"metadata.blast-radius must be one of {ALLOWED_BLAST}", errors)
    if meta.get("approval") not in ALLOWED_APPROVAL:
        fail(f"metadata.approval must be one of {ALLOWED_APPROVAL}", errors)

    envs = meta.get("environments") or []
    if not isinstance(envs, list) or not set(envs).issubset(ALLOWED_ENVS):
        fail(f"metadata.environments must be subset of {ALLOWED_ENVS}", errors)

    if meta.get("mode") and meta["mode"] != "read-only":
        if not (meta.get("escalation") or "").strip():
            fail("metadata.escalation required when mode != read-only", errors)

    owner = meta.get("owner", "")
    if not isinstance(owner, str) or not owner.startswith("@"):
        fail("metadata.owner must start with '@'", errors)

    version = meta.get("version", "")
    if not SEMVER_RE.match(str(version)):
        fail(f"metadata.version '{version}' must be semver", errors)

    ctx = meta.get("requires-context") or []
    if not isinstance(ctx, list):
        fail("metadata.requires-context must be a list", errors)
    else:
        for p in ctx:
            if not (repo_root / p).exists():
                fail(f"requires-context path not found: {p}", errors)

    if not (fm.get("allowed-tools") or "").strip():
        fail("allowed-tools must be non-empty", errors)

    return errors


def main():
    if len(sys.argv) != 2:
        print("usage: lint-skill.py <skill-dir>", file=sys.stderr)
        sys.exit(2)
    skill_dir = Path(sys.argv[1]).resolve()
    repo_root = skill_dir.parent.parent  # skills/<name> -> repo root
    errors = lint(skill_dir, repo_root)
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: {skill_dir.name}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Make executable and verify it runs**

```bash
chmod +x claude-devops-skills/scripts/lint-skill.py
python claude-devops-skills/scripts/lint-skill.py --help 2>&1 || true
```

The script exits 2 on bad usage. Quick smoke test:

```bash
python claude-devops-skills/scripts/lint-skill.py /nonexistent 2>&1
```

Expected: `FAIL: missing /nonexistent/SKILL.md` then exit 1.

- [ ] **Step 3: Install dependency note**

Add a `claude-devops-skills/scripts/requirements.txt` with:
```
pyyaml>=6.0
```

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/scripts/lint-skill.py claude-devops-skills/scripts/requirements.txt
git commit -m "Add lint-skill.py contract validator and requirements"
```

---

### Task 12: Self-test the lint script with a deliberately bad skill

**Files:**
- Create temp: `/tmp/bad-skill/SKILL.md` (cleaned up after)

- [ ] **Step 1: Create a malformed skill**

```bash
mkdir -p /tmp/bad-skill
cat > /tmp/bad-skill/SKILL.md <<'EOF'
---
name: bad-skill
description: nope
license: Apache-2.0
metadata:
  mode: invalid-mode
  blast-radius: cluster
  approval: human-review
  environments: [dev]
  owner: amritmalla
  version: 1.0
  requires-context: []
allowed-tools: ""
---

body
EOF
```

- [ ] **Step 2: Run the linter and confirm it fails on the right things**

```bash
python claude-devops-skills/scripts/lint-skill.py /tmp/bad-skill
```

Expected output (order may vary, exit code 1):
- `FAIL: name 'bad-skill' must match dir '/tmp/bad-skill'` *(name vs dir)* — actually matches, ignore if absent
- `FAIL: metadata.mode must be one of {...}`
- `FAIL: missing metadata field: escalation`
- `FAIL: metadata.owner must start with '@'`
- `FAIL: metadata.version '1.0' must be semver`
- `FAIL: allowed-tools must be non-empty`

- [ ] **Step 3: Cleanup**

```bash
rm -rf /tmp/bad-skill
```

- [ ] **Step 4: No commit needed for this task** (it's a smoke test).

---

### Task 13: GitHub Actions workflow stub for lint CI

**Files:**
- Create: `claude-devops-skills/.github/workflows/lint.yml`

- [ ] **Step 1: Write the workflow**

```yaml
name: lint-skills

on:
  pull_request:
    paths:
      - "skills/**"
      - "scripts/lint-skill.py"
  push:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r scripts/requirements.txt
      - name: Lint all skills
        run: |
          set -e
          for d in skills/*/; do
            if [ -f "$d/SKILL.md" ]; then
              python scripts/lint-skill.py "$d"
            fi
          done
```

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/.github/workflows/lint.yml
git commit -m "Add CI workflow to lint all skills on PR"
```

---

## Phase 5 — Article Authoring Guideline

### Task 14: Write AUTHORING_GUIDELINE.md

**Files:**
- Create: `devops-for-dev/AUTHORING_GUIDELINE.md`

- [ ] **Step 1: Write the guideline**

The document is the per-article writing template used by all 8 articles. It MUST include:

1. **Tone rules** (verbatim from design spec section 1):
   - Peer-to-peer, architecture-first, operationally honest.
   - Forbidden: marketing tone, AI hype, beginner explanations.

2. **Required article structure** (14 sections in this order):
   1. **Hook (Story)** — real failure or relatable pain from futsal-booking
   2. **Problem** — why traditional approach fails
   3. **Solution Concept** — introduce the tool/idea
   4. **Hands-On Example** — runnable code/CLI/YAML
   5. **Skill Introduced** — which skill(s) this article adds
   6. **Safety Boundary** — what the skill is NOT allowed to do; cites metadata + policy
   7. **Human Approval Point** — exact moment human stays in the loop
   8. **AI Integration** — three-beat: Generate → Validate → Decide
   9. **Operational Reality** — what AI missed, what humans did
   10. **Production Notes** — token cost, latency, audit, RBAC
   11. **Trade-offs** — honest comparison
   12. **Demonstrative Scoreboard row** — scenario-based, not metric aggregate
   13. **Key Takeaways** — 3-5 bullets
   14. **Try This Today** — one immediate action
   15. **What's Next** — bridge to next article

3. **The three-beat AI integration pattern:**
   - Beat 1: Generation (AI writes something)
   - Beat 2: Validation (AI catches something wrong)
   - Beat 3: Decision support (AI proposes options, human chooses)
   - Every article must hit all three beats.

4. **Required artifacts per article:**
   - At least one architecture or flow diagram.
   - At least one before/after comparison.
   - At least one reusable prompt (structured per the 5-layer model: Persona, Task, Context, Constraints, Output format).
   - At least one runnable command or snippet readers can execute.
   - Reference to repo state at this article's tag (e.g., "at this point the repo is at v0.3").

5. **Operational Reality requirement:** every article must document at least one AI failure / miss / human override. Not optional.

6. **Demonstrative Scoreboard format:**
   ```
   | Scenario | Before | After | Caveat |
   |---|---|---|---|
   | <name>   | <X>    | <Y>   | demo, not prod telemetry |
   ```

7. **Cross-article continuity rules:**
   - Reference previous article's setup explicitly.
   - Reuse futsal-booking system; never switch to generic example.
   - State the repo's current tag.

8. **Publishing checklist** (per article, in order):
   - [ ] Article passes all 14 structural sections
   - [ ] Three AI integration beats present
   - [ ] Operational Reality section non-trivial
   - [ ] Repo tag for this article cut and pushed
   - [ ] Hashnode draft ready
   - [ ] Dev.to + Medium scheduled +48h
   - [ ] LinkedIn summary ready

9. **Article 1 skeleton** (sub-section): a level-2 heading with the 14 section names as level-3 subheadings, each containing one sentence describing what to write but NO prose. This becomes the starting point when the user is ready to draft Article 1.

- [ ] **Step 2: Verify section count**

```bash
grep -c "^### " devops-for-dev/AUTHORING_GUIDELINE.md
```

Expected: at least 15 (14 sections + Article 1 skeleton subsections).

- [ ] **Step 3: Commit**

```bash
git add devops-for-dev/AUTHORING_GUIDELINE.md
git commit -m "Add per-article authoring guideline + Article 1 skeleton"
```

---

## Phase 6 — Foundational Skills (5 skills)

> **Important:** Per the brainstorming agreement, each skill gets its own brainstorming session. This plan does NOT pre-design the skills. Each task below is a placeholder for that session and the implementation that follows it.

### Task 15: Skill — `analyze-yaml`

**Files:**
- Create: `claude-devops-skills/skills/analyze-yaml/SKILL.md`
- Create (as needed during brainstorm): `claude-devops-skills/skills/analyze-yaml/references/*.md`
- Create: `docs/superpowers/specs/<date>-skill-analyze-yaml-design.md`

- [ ] **Step 1: Run a fresh brainstorming session**

Invoke `superpowers:brainstorming` for skill `analyze-yaml`. Goal: produce a design spec at `docs/superpowers/specs/<YYYY-MM-DD>-skill-analyze-yaml-design.md`. The brainstorm must cover:
- Input shape (raw YAML, optional schema hint, optional context).
- Output shape (ranked findings, severity levels, suggested fixes).
- Which YAML dialects (Kubernetes manifests, Helm values, GitHub Actions, generic).
- Safety boundary (read-only, no execution of embedded code).
- All 8 contract metadata field values for this specific skill.

- [ ] **Step 2: Implement SKILL.md per the spec**

Write `claude-devops-skills/skills/analyze-yaml/SKILL.md` with frontmatter matching the brainstormed values and a body ≤ 500 lines. Move detail into `references/` if the body grows beyond that.

- [ ] **Step 3: Lint**

```bash
python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/analyze-yaml
```

Expected: `OK: analyze-yaml`

- [ ] **Step 4: Commit**

```bash
git add claude-devops-skills/skills/analyze-yaml/ docs/superpowers/specs/*-skill-analyze-yaml-design.md
git commit -m "Add analyze-yaml skill (foundational)"
```

---

### Task 16: Skill — `summarize-logs`

Same structure as Task 15 with these substitutions:
- Skill name: `summarize-logs`
- Brainstorm focus: condensing multi-thousand-line logs into ranked findings; handling structured (JSON) vs. unstructured logs; the "ranked findings + likely causes" output shape.

- [ ] **Step 1: Brainstorm session** → spec at `docs/superpowers/specs/<date>-skill-summarize-logs-design.md`
- [ ] **Step 2: Implement** at `claude-devops-skills/skills/summarize-logs/SKILL.md`
- [ ] **Step 3: Lint** — `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/summarize-logs` → `OK: summarize-logs`
- [ ] **Step 4: Commit** — `git commit -m "Add summarize-logs skill (foundational)"`

---

### Task 17: Skill — `explain-diff`

Same structure as Task 15 with:
- Skill name: `explain-diff`
- Brainstorm focus: handling unified-diff inputs from terraform plan, kubectl diff, git diff; translating syntactic diff into operational impact ("this change deletes the prod RDS").

- [ ] **Step 1: Brainstorm session** → spec at `docs/superpowers/specs/<date>-skill-explain-diff-design.md`
- [ ] **Step 2: Implement** at `claude-devops-skills/skills/explain-diff/SKILL.md`
- [ ] **Step 3: Lint** — `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/explain-diff` → `OK: explain-diff`
- [ ] **Step 4: Commit** — `git commit -m "Add explain-diff skill (foundational)"`

---

### Task 18: Skill — `generate-rca-summary`

Same structure as Task 15 with:
- Skill name: `generate-rca-summary`
- Brainstorm focus: structured RCA output (timeline, root cause, contributing factors, remediation, prevention); inputs (logs, timeline events, config snapshots).

- [ ] **Step 1: Brainstorm session** → spec at `docs/superpowers/specs/<date>-skill-generate-rca-summary-design.md`
- [ ] **Step 2: Implement** at `claude-devops-skills/skills/generate-rca-summary/SKILL.md`
- [ ] **Step 3: Lint** — `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/generate-rca-summary` → `OK: generate-rca-summary`
- [ ] **Step 4: Commit** — `git commit -m "Add generate-rca-summary skill (foundational)"`

---

### Task 19: Skill — `kubectl-explain`

Same structure as Task 15 with:
- Skill name: `kubectl-explain`
- Brainstorm focus: parsing raw `kubectl get/describe` output; surfacing what's actually wrong (not just what's there); cross-referencing common K8s failure modes.

- [ ] **Step 1: Brainstorm session** → spec at `docs/superpowers/specs/<date>-skill-kubectl-explain-design.md`
- [ ] **Step 2: Implement** at `claude-devops-skills/skills/kubectl-explain/SKILL.md`
- [ ] **Step 3: Lint** — `python claude-devops-skills/scripts/lint-skill.py claude-devops-skills/skills/kubectl-explain` → `OK: kubectl-explain`
- [ ] **Step 4: Commit** — `git commit -m "Add kubectl-explain skill (foundational)"`

---

### Task 20: Run lint across all skills end-to-end

- [ ] **Step 1: Lint every skill**

```bash
for d in claude-devops-skills/skills/*/; do
  python claude-devops-skills/scripts/lint-skill.py "$d"
done
```

Expected: 5 lines, all `OK:`. Exit code 0 for the loop.

- [ ] **Step 2: No commit if all pass.** If any skill fails, return to its task and fix.

---

## Phase 7 — Example Walkthrough

### Task 21: Write the v0.1 example

**Files:**
- Create: `claude-devops-skills/examples/01-using-analyze-yaml.md`

- [ ] **Step 1: Write a single end-to-end walkthrough**

The example shows a reader: cloning the repo, picking a sample YAML file (commit a sample at `examples/sample-deployment.yaml`), invoking `analyze-yaml`, reading the output, and reacting to one finding. Keep ≤ 200 lines.

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/examples/
git commit -m "Add v0.1 example: using analyze-yaml end-to-end"
```

---

## Phase 8 — v0.1 Release Prep

### Task 22: CHANGELOG.md

**Files:**
- Create: `claude-devops-skills/CHANGELOG.md`

- [ ] **Step 1: Write CHANGELOG.md**

```markdown
# Changelog

This changelog doubles as the index for the AI-Augmented DevOps article series.
Each release tag accompanies an article (or, for v0.1 and v0.2, frames the series).

## [v0.1] — Unreleased

**Series:** Pre-Article 1.

### Added
- Repo skeleton and Apache-2.0 LICENSE
- `docs/SKILL_CONTRACT.md` — 8 required metadata fields + `allowed-tools`
- `docs/GOVERNANCE.md`, `docs/CONTRIBUTING.md`, `docs/architecture.md`
- 3 named policies (production-approval, destructive-change, escalation-paths)
- 3 shared-context stubs (system-architecture, aws-environments, naming-conventions)
- `scripts/lint-skill.py` — minimal contract validator
- GitHub Actions workflow for PR lint
- 5 foundational skills: analyze-yaml, summarize-logs, explain-diff, generate-rca-summary, kubectl-explain
- 1 end-to-end example walkthrough
```

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/CHANGELOG.md
git commit -m "Add CHANGELOG and v0.1 entry"
```

---

### Task 23: Final README polish + repo-state snapshot

**Files:**
- Modify: `claude-devops-skills/README.md`

- [ ] **Step 1: Add a "v0.1 contents" section to README.md**

Append after the "Repo layout" section:

```markdown
## What's in v0.1

- 5 foundational skills (`analyze-yaml`, `summarize-logs`, `explain-diff`, `generate-rca-summary`, `kubectl-explain`)
- Skill contract + 3 governance policies
- CI lint enforcing the contract on every PR
- 1 example walkthrough

See [CHANGELOG.md](CHANGELOG.md) for the full inventory.
```

- [ ] **Step 2: Commit**

```bash
git add claude-devops-skills/README.md
git commit -m "Document v0.1 contents in README"
```

---

### Task 24: Tag v0.1 (DEFERRED until split-out decision)

> **Decision point:** at this stage the repo lives under `amt_portfolio_resources/claude-devops-skills`. Tagging v0.1 inside this parent repo is meaningless for OSS publication. The user must decide whether to:
>
> **(a)** Split `claude-devops-skills/` into its own GitHub repo now (using `git filter-repo` or a fresh `git init` from the current state), tag `v0.1` there, push, then continue series work.
> **(b)** Keep developing inside the parent repo and split out later.

- [ ] **Step 1: Surface the decision to the user.**

Output:
> "Phase 8 complete inside the parent repo. Before tagging v0.1, decide: split `claude-devops-skills/` to its own GitHub repo now, or defer the split? If split now, I'll prepare the steps."

- [ ] **Step 2: Conditional — if user chooses split-now**

Run:
```bash
cd /tmp
git clone --no-local D:/projects/amt_portfolio_resources cds-export
cd cds-export
git filter-repo --subdirectory-filter claude-devops-skills
git remote add origin <new-repo-url>
git tag v0.1
git push origin main --tags
```

- [ ] **Step 3: Conditional — if user chooses defer**

Tag inside the parent repo for record-keeping:
```bash
git tag claude-devops-skills/v0.1
git push origin claude-devops-skills/v0.1
```

---

## Self-Review Checklist (run after the plan above is complete)

This is a checklist for you (the engineer/agent executing this plan), not a separate task to track.

- [ ] All 5 foundational skill `SKILL.md` files lint clean.
- [ ] All 8 docs exist: SKILL_CONTRACT, GOVERNANCE, CONTRIBUTING, architecture, 3 policies, AUTHORING_GUIDELINE.
- [ ] All 3 shared-context stubs exist.
- [ ] CI workflow file exists at `.github/workflows/lint.yml`.
- [ ] CHANGELOG and README accurately list v0.1 contents.
- [ ] No skill has placeholder values in metadata (e.g., `version: 0.0.0` or `owner: @TBD`).
- [ ] `examples/01-using-analyze-yaml.md` references a real, working sample YAML.

---

## Out of Scope (do NOT do in this plan)

- Writing Article 1 in full prose. *(User explicitly deferred — only the guideline + skeleton.)*
- Designing skills outside the 5 foundational set.
- The proper `validate-skill-contract` skill (ships v0.7 per spec; the lint script in Task 11 is its v0.1 placeholder).
- Splitting the repo to its own GitHub remote unconditionally — surfaced as a decision point in Task 24.
- Article 2-8 drafts.
- Code of conduct full text (link only).
