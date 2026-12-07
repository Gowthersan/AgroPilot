
Keep files small so audits land on one file and agents read less context.

## Target

- Budgets: warn at 150 lines, design target 200, hard ceiling 350 (source files). Components 120, functions 20.
- One file = one role. A role is a single responsibility (route composition, data fetching, formatting), not every function.
- Generated files, lockfiles, and `*.gen.*` are exempt; everything else justifies its size in `tasks/todo.md` past 200.

## Execute

1. Measure: count lines of the touched file. Under 150 → proceed, no action.
2. Between 150 and 350 → map roles in the file (headers, exported functions, sections). If two or more roles, split; if one role, keep and note why in `tasks/todo.md`. Patterns: [references/split-patterns.md](references/split-patterns.md).
3. Past 350 → split before any other work, unless exempt. Never grow a file past the ceiling to "finish faster".
4. After splitting: fix imports, run the narrowest checks (typecheck, lint, affected tests).
5. Return: files created/edited, budget before/after, verification output.

## Stop

- Do not atomize every function into its own file; group by role.
- Do not create single-caller generic `utils.ts` catch-alls; colocate or name by domain.
- Do not change behavior while splitting; split first, refactor second.
- The PostToolUse hook ([references/hook-wiring.md](references/hook-wiring.md)) signals, it never blocks: the agent enforces.
