# Code Style and Diffs

## When this applies

- Any code, configuration, prompt, or workflow edit.

## Rules

- Read the target and its callers before editing.
- Read `.agents/skills/momo-clean-code/SKILL.md` before changing code. Group by feature and coherent function category; extend an existing suitable file before creating a new one. Never split solely to satisfy a line count.
- Make the smallest cohesive diff; do not perform adjacent refactors without approval.
- Preserve unrelated tracked and untracked user changes.
- Follow conventions that are actually present in the target files; do not assume a language, framework, or formatter before implementation begins.
- Use `apply_patch` for manual edits. Never rewrite a file merely to reformat it.
- Report generated or pre-existing files separately from files changed in the current task.
