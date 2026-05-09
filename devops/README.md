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

## What's in v0.1

Five foundational skills, governance contract, lint pipeline, and one example walkthrough.

### Foundational skills
- **`analyze-yaml`** — Kubernetes manifest validator (schema + conventions + security)
- **`summarize-logs`** — log triager (catalog of 17 signals; CRITICAL / NOTABLE / INFO)
- **`explain-diff`** — diff translator (terraform plan + unified; 5 change-type tags)
- **`generate-rca-summary`** — RCA document assembler (auto-fills facts; scaffolds judgment for humans)
- **`kubectl-explain`** — kubectl output triager (get / describe / events; 18 patterns)

### Foundation
- 8-field skill contract (`docs/SKILL_CONTRACT.md`)
- 3 governance policies (`policies/`)
- 3 shared-context stubs — generic, forkers replace (`shared-context/`)
- Contract lint script + GitHub Actions CI (`scripts/`, `.github/workflows/`)
- One end-to-end walkthrough (`examples/01-using-analyze-yaml.md`)

See [CHANGELOG.md](CHANGELOG.md) for the full v0.1 inventory.

## Article series

This repo is being developed publicly alongside an 8-article series. The git tag history *is* the series build log. See [docs/architecture.md](docs/architecture.md) for the design.

## License

Apache-2.0. See [LICENSE](LICENSE).
