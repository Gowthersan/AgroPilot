# Deployment and Environments

## When this applies

- CI/CD, worktrees, environment setup, runtime configuration, releases, or infrastructure.

## Rules

- Deployment, hosting, and CI choices are not yet settled in the Momo plan; never invent them.
- Discover environment files, commands, and services before proposing automation.
- Keep worktree setup idempotent and isolate ports, databases, caches, and generated state.
- Never copy secrets into committed files or logs.
- Validate config syntax and use dry-run behavior where supported.
- Define rollout, rollback, ownership, and post-change verification before production mutation.
