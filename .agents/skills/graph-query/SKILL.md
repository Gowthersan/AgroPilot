---
name: graph-query
description: Query the code graph for component relationships, dependencies, and change impact. Use when asked to find callers, check dependencies, or assess impact before modifying code.
disable-model-invocation: true
---

## Application à AgroPilot

Lire AGENTS.md et les règles du dossier concerné. Utiliser ce skill en solo, avec la stack constatée et dans le périmètre demandé. Les commandes, intégrations, modèles, exemples et délégations du guide doivent être adaptés aux règles AgroPilot. Tout workflow visant une autre stack sert de référence sur demande explicite.

## Guide de référence

# AI Maestro Code Graph Query

Query your codebase's dependency graph to understand component relationships, call chains, and the impact of changes before making modifications. Part of the [AI Maestro](https://github.com/23blocks-OS/ai-maestro) suite.

## Prerequisites

Requires [AI Maestro](https://github.com/23blocks-OS/ai-maestro) running locally with codebase indexed.

```bash
# Install graph tools
git clone https://github.com/23blocks-OS/ai-maestro-plugins.git
cd ai-maestro-plugins && ./install-graph-tools.sh
```

## Core Behavior

After reading any code file, query the graph to understand dependencies:

```
Read file -> Query graph -> Then proceed
```

## Commands

Command reference moved to [references/commands.md](references/commands.md): query commands, index command, and component types. Open it when running a graph command.

## Usage Examples

```bash
# After reading a model file
graph-describe.sh User
graph-find-serializers.sh User
graph-find-associations.sh User

# Before modifying a function
graph-find-callers.sh process_payment
graph-find-callees.sh process_payment

# Find call chain between components
graph-find-path.sh handleRequest sendResponse

# Index your codebase
graph-index-delta.sh /path/to/project
```

## Why Query Before Modifying

Without checking the graph, you risk:
- Breaking callers when changing a function signature
- Missing serializers that need updating with a model change
- Overlooking child classes that inherit your modifications

## Full AI Maestro Experience

This skill is part of the [AI Maestro](https://github.com/23blocks-OS/ai-maestro) platform, which provides **6 skills** for AI agent orchestration: messaging, memory, docs, graph, planning, and agent management.
