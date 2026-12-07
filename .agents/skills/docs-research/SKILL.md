---
name: docs-research
description: Research current official technical documentation. Use for version-sensitive libraries, SDKs, APIs, CLIs, cloud configuration, exact syntax, compatibility, and authoritative links.
disable-model-invocation: true
---

## Application à AgroPilot

Lire AGENTS.md et les règles du dossier concerné. Utiliser ce skill en solo, avec la stack constatée et dans le périmètre demandé. Les commandes, intégrations, modèles, exemples et délégations du guide doivent être adaptés aux règles AgroPilot. Tout workflow visant une autre stack sert de référence sur demande explicite.

## Guide de référence

# Documentation Research

## Use cases

- Resolve behavior that local code and installed help cannot establish safely.

## Entry conditions

- Exact technical question and local version evidence are available where possible.

## Execution

1. Inspect manifests, lockfiles, config, and local CLI help.
2. Search primary sources: official docs, specifications, changelogs, or source repositories.
3. Match guidance to the observed version and platform.
4. Cross-check security-sensitive or ambiguous behavior.
5. Separate documented facts, inference, and recommendation; cite exact pages.

## Stop rules

- Never send secrets, credentials, personal data, or proprietary code to external search.
- Stop and report uncertainty when no authoritative source supports the answer.

## Final response

Return question, local evidence, official guidance, exact links, compatibility/gotchas, recommendation, and unknowns.
