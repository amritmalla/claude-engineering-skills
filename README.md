# claude-engineering-skills

A multi-category library of operational AI skills for engineering work, built around the [agentskills.io](https://agentskills.io/specification) specification. Designed to be used with Claude Code and similar agentic harnesses.

Each top-level directory holds one category of skills. Categories share this repository's license but are otherwise self-contained — each ships its own contract, governance, lint, examples, and changelog.

## Categories

| Directory | Category | Status |
|---|---|---|
| [`devops/`](./devops) | DevOps skills (manifest validation, log triage, diff translation, RCA assembly, kubectl triage) | v0.1 |

More categories (system design, etc.) will be added in the future under sibling directories.

## Quick start

```bash
git clone https://github.com/amritmalla/claude-engineering-skills.git
cd claude-engineering-skills
ls devops/skills/
```

Each category's `README.md` documents its contract, what's shipped, and how to invoke its skills. Start with [`devops/README.md`](./devops/README.md).

## Repository layout

```
claude-engineering-skills/
├── devops/                   # DevOps skill category
│   ├── skills/               # agentskills.io-compliant skill directories
│   ├── shared-context/       # cross-skill operational context
│   ├── policies/             # named governance policies
│   ├── docs/                 # category-level governance + contract
│   ├── examples/             # end-to-end usage walkthroughs
│   ├── scripts/              # category-level tooling (lint, etc.)
│   ├── design-history/       # spec + plan documents (engineering record)
│   └── CHANGELOG.md
├── .github/workflows/        # CI lint per category
├── LICENSE                   # Apache-2.0 (whole repository)
└── README.md
```

## Contributing

Contribution rules live inside each category (see `<category>/docs/CONTRIBUTING.md`). At a high level: add or modify a skill under `<category>/skills/`, run that category's lint script locally (`python <category>/scripts/lint-skill.py <category>/skills/<skill-name>`), open a PR. The CI workflow for that category will run the same lint on every PR.

## License

Apache-2.0. See [LICENSE](LICENSE).
