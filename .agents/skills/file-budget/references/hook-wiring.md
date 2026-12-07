# Hook Wiring

Open when installing, debugging, or changing budget thresholds.

## What the hook does

`.codex/hooks/file-budget-gate.ts` runs on PostToolUse for file edits. It counts lines of the edited file on disk and appends guidance context:

- Under 150 lines → silent, no output.
- 150–200 → warning: approaching budget, map roles now.
- 200–350 → strong warning: over the AGENTS.md design target, split or justify in `tasks/todo.md`.
- Past 350 → ceiling breach: split before any other work.

It never blocks: a PostToolUse block cannot undo an applied edit, so enforcement belongs to the agent review loop (`clean-code-organizer` + this skill).

## Registration (`.codex/config.toml`)

```toml
[[hooks.PostToolUse]]
matcher = "^(Edit|Write|MultiEdit)$"

[[hooks.PostToolUse.hooks]]
type = "command"
command = "node .codex/hooks/file-budget-gate.ts"
timeout = 5
statusMessage = "Checking file budget"
```

If a tool name does not match, the hook silently skips — safe default.

## Exemptions (in the script)

Skipped silently: `node_modules/`, `dist/`, `build/`, `.git/`, lockfiles (`package-lock.json`, `bun.lock`, `*.lockb`), minified files (`*.min.*`), generated files (`*.gen.*`, `routeTree.gen.ts`), binaries and images.

## Changing thresholds

Edit `WARN_LINES`, `TARGET_LINES`, `CEILING_LINES` at the top of the script. Keep `AGENTS.md` and this skill in sync when changing them.
