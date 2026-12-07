# Testing and Validation

## When this applies

- Any behavior, workflow, configuration, integration, or documentation change.

## Universal gates

- Inspect real scripts first. Run only commands the repository defines, and only when the user asks for tests or verification.
- Never report PASS from inspection alone. Record command, exit result, and relevant output.
- When verification is requested for a user-visible feature, exercise the real surface and capture evidence where available.
- Verify every acceptance criterion. A failed criterion makes the verdict FAIL until fixed and re-tested.

## Minimum matrix

- Web UI: typecheck, lint, affected component tests, build when bundling is affected, browser interaction, responsive checks, and screenshots for visual changes.
- Backend/API: typecheck, lint, affected tests, contract or integration checks when present.
- Full-stack web: frontend build, backend build/tests, API contract checks, auth/permission checks, and a local browser smoke test when behavior crosses the client/server boundary.
- Auth/billing/tenant: security review, permission and isolation edge cases, webhook/payment checks when possible.
- Infra/CI/deploy: syntax/config validation, supported dry run, rollback notes.
- MLOps/data: schema compatibility, migration safety, reproducibility, smoke/eval checks, monitoring and rollback.
- Agent prompts/docs: frontmatter parsing, index/path consistency, required-section checks, targeted script tests if behavior changed.

## Stop rules

- Do not proceed past failing mandatory checks.
- If blocked, state what is missing, what was verified, and the exact next action.
