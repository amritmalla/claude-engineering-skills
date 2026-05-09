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
