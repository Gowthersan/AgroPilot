---
name: server-code-structure
description: Organisation du backend Python AgroPilot
---

## Application à AgroPilot

Lire AGENTS.md et les règles du dossier concerné. Utiliser ce skill en solo, avec la stack constatée et dans le périmètre demandé. Les commandes, intégrations, modèles, exemples et délégations du guide doivent être adaptés aux règles AgroPilot. Tout workflow visant une autre stack sert de référence sur demande explicite.

Suivre les catégories présentes dans backend/app. Les routes valident et délèguent. Maintenir la séparation entre schémas Pydantic, services, modèles de persistance PostgreSQL et inférence. Appliquer les règles de fiabilité de backend/AGENTS.md et vérifier les tests concernés.

## Guide de référence

Suivre les catégories présentes dans backend/app. Les routes valident et délèguent aux services. Garder les schémas Pydantic, modèles de persistance PostgreSQL et adaptateurs d’inférence distincts.

Intervenir sur le backend uniquement quand la demande le couvre. Suivre les règles de vérification de backend/AGENTS.md.
