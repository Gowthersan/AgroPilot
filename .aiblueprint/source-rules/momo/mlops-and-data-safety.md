# MLOps and Data Safety

## When this applies

- Datasets, schemas, migrations, prompts, evaluations, model APIs, embeddings, or model serving.

## Rules

- The plan proposes organization-specific retrieval, assistants, automations, and controlled business calculations; the implementation stack is not yet established.
- Version datasets, prompt templates, model identifiers, evaluation inputs, and acceptance thresholds.
- Keep evaluation data free of secrets and production personal data unless explicitly authorized.
- Check backward compatibility and backup/rollback before schema or data migrations.
- When implementation and verification are requested, record relevant inputs, evaluation evidence, monitoring signals, and rollback conditions.
- Never silently change model or prompt behavior without an evaluation note.
