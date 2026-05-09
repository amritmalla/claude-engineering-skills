# Format: unified diff

Parsing rules for unified-diff input. This format covers `git diff`, `kubectl diff`, `helm diff` plugin output, and any standard unified patch.

`explain-diff` selects this format as the fallback when terraform-plan signatures are absent.

## File headers

Each file in a multi-file diff is introduced by:

```
--- a/<path>
+++ b/<path>
```

`<path>` is the file path used in entries.

## Hunk headers

Within a file, each hunk starts with:

```
@@ -L1,N1 +L2,N2 @@ <optional-context>
```

- `L2` is the starting line number on the new side.
- `N2` is the line count of the hunk on the new side.

The entry's `<file>:<line-range>` uses `<path>:L2-(L2+N2-1)`.

## Line markers

Inside a hunk, the leading character on each line:

| Marker | Meaning |
|---|---|
| `+` | Line added |
| `-` | Line removed |
| ` ` (space) | Context line, unchanged |

## Git diff extensions

Git emits additional headers between `diff --git` and the first hunk:

| Header | Meaning |
|---|---|
| `new file mode <octal>` | Whole file is new |
| `deleted file mode <octal>` | Whole file is deleted |
| `rename from <path>` / `rename to <path>` | File renamed (with optional content changes) |
| `similarity index <pct>` | Used in conjunction with rename headers |

## Hunk classification logic

For each hunk in a file, apply these rules in order:

1. If the file has `new file mode` AND the hunk contains only `+` lines → tag `additive` (the whole file is new).
2. If the file has `deleted file mode` → tag `removal` (the whole file is deleted).
3. If the file has `rename from` / `rename to` AND the diff contains no `+`/`-` content lines → tag `rename` only.
4. If the file has `rename from` / `rename to` AND the diff contains `+`/`-` content lines → emit two entries: one `rename`, one `in-place-modify`.
5. Otherwise:
   - Hunk has only `+` lines (and context, no `-` lines) → tag `additive`.
   - Hunk has only `-` lines (and context, no `+` lines) → tag `removal`.
   - Hunk has both `+` and `-` lines → tag `in-place-modify`.

The `replace` tag is emitted only when a file is wholly replaced — i.e., the diff shows the entire file removed AND a new file at the same path added in the same diff. This is rare in unified format.

## Description format

The entry's description is a one-line summary of what the hunk changes. For YAML/JSON files, list up to three changed top-level keys. For code files, list up to three changed function/class names if detectable; otherwise, describe the hunk by line count: e.g., "12 lines added, 4 lines removed."

## Worked example

### Input snippet

```diff
diff --git a/config/api.yaml b/config/api.yaml
index abc123..def456 100644
--- a/config/api.yaml
+++ b/config/api.yaml
@@ -20,7 +20,8 @@ spec:
   replicas: 3
   template:
     spec:
       containers:
-      - image: api:1.2.0
+      - image: api:1.3.0
+        imagePullPolicy: IfNotPresent
diff --git a/config/old-name.yaml b/config/new-name.yaml
similarity index 100%
rename from config/old-name.yaml
rename to config/new-name.yaml
```

### Expected output entries

```
## Additive
None.

## Removed
None.

## In-Place Modified
- **config/api.yaml:20-27** — `image` changed from `api:1.2.0` to `api:1.3.0`; `imagePullPolicy` added.

## Replaced
None.

## Renamed
- **config/old-name.yaml → config/new-name.yaml** — file renamed; content unchanged.

## Summary
0 additions, 0 removals, 1 modifications, 0 replacements, 1 renames. Format detected: unified.
```

When humans disagree about a tagging decision, this file is the source of truth.
