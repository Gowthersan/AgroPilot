# Security and Secrets

## When this applies

- Credentials, OAuth, user input, shelling, filesystem access, SQLite, network calls, or logs.

## Rules

- NEVER print, persist, commit, or send secrets, tokens, credential files, or raw personal payloads.
- Treat credentials, customer information, organization data, documents, and AI retrieval context as sensitive.
- Validate and quote untrusted command arguments. Avoid shell construction when a direct API exists.
- Confirm authorization boundaries before adding reads or mutations.
- Use least-privilege tools and redact examples.
- Route current security or API behavior to official documentation.
- Preserve tenant isolation in APIs, storage, search, background work, logs, and AI tools.
