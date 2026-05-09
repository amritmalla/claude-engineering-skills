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
