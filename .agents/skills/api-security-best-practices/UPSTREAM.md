
Secure APIs across auth, input, throttling, data protection, and testing.

## Target

- Five controls, no leaks: authN/Z, validation, rate limiting, data protection, security testing.
- Never expose stack traces, secrets, or internal errors. Never trust user input.

## Execute

1. Inspect the endpoint: auth method, roles, inputs, sensitivity, abuse surface.
2. Auth: JWT/OAuth short-lived access + revocable refresh; RBAC per request. Patterns: [references/auth-jwt.md](references/auth-jwt.md).
3. Input: Zod schema validation, parameterized queries or ORM, output sanitizing. Patterns: [references/input-validation.md](references/input-validation.md).
4. Throttling: per-user/IP limits, strict auth limits, Helmet headers. Patterns: [references/rate-limiting.md](references/rate-limiting.md).
5. Review against [references/checklist.md](references/checklist.md) and fix hits using [references/pitfalls.md](references/pitfalls.md).
6. Return: changed files, control coverage, residual risks.

## Stop

- Do not store passwords in plain text, secrets in code, or sensitive data in JWT.
- Do not concatenate SQL, disable CORS broadly, or log sensitive data.
