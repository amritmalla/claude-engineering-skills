# Contributing

## How to contribute a skill

1. Read `docs/SKILL_CONTRACT.md` in full. Every field rule and linting constraint applies. Skipping this step wastes reviewer time.
2. Open a draft PR early — before the skill is complete. This surfaces design questions before significant work is done.
3. CI runs `scripts/lint-skill.py` automatically on every changed skill directory. Failed lint blocks merge.
4. Human review by the maintainer. The checklist below governs what review covers.
5. Merge once lint and human review both pass.

## Skill review checklist

The maintainer uses this checklist on every skill PR. Address each item before marking your PR ready for review.

- [ ] Contract complete (all 8 metadata fields, `allowed-tools`)?
- [ ] `blast-radius` claim plausible against skill body?
- [ ] Referenced policies exist?
- [ ] `owner` set?
- [ ] `version` follows semver?

## Local validation

Run the linter against your skill directory before pushing:

```bash
python scripts/lint-skill.py skills/<skill-name>
```

Failed lint = no review. The linter validates frontmatter schema, enforces all field constraints, and checks that `name` matches the directory name. Fix all errors locally before opening or updating a PR.

## Skill directory layout

See `docs/SKILL_CONTRACT.md` for the full contract.

In brief: each skill is a directory under `skills/` containing at minimum `SKILL.md`. Optional subdirectories per the agentskills.io spec:

- `references/` — extended documentation and runbooks the agent reads at runtime
- `scripts/` — helper scripts invoked by the skill body (must appear in `allowed-tools`)
- `assets/` — static files (schemas, templates, sample data)

Include a subdirectory only if the skill needs it.

## Commit messages

This repo uses [Conventional Commits](https://www.conventionalcommits.org/). Commits that do not follow this format will be squashed or reworded at merge.

Examples:

```
feat(analyze-yaml): add deployment manifest validation
fix(summarize-logs): handle empty log input
docs: clarify approval policy
```

The scope (the part in parentheses) should be the skill directory name when the commit is skill-scoped, or omitted for repo-wide changes.

## Code of conduct

This project follows the [Contributor Covenant 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/). Report violations to the maintainer (see `GOVERNANCE.md`).
