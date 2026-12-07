---
name: server-devops-deployment
description: Exploitabilité du backend AgroPilot
---

## Application à AgroPilot

Lire AGENTS.md et les règles du dossier concerné. Utiliser ce skill en solo, avec la stack constatée et dans le périmètre demandé. Les commandes, intégrations, modèles, exemples et délégations du guide doivent être adaptés aux règles AgroPilot. Tout workflow visant une autre stack sert de référence sur demande explicite.

Sur demande couvrant le backend, inspecter backend/Dockerfile et backend/docker-compose.yml. Vérifier Uvicorn, le port 8000, les volumes de modèles, la santé et la confidentialité des journaux. Valider la configuration avant toute mise en production demandée. Les artefacts ML sont préparés manuellement.

## Guide de référence

Inspecter backend/Dockerfile et backend/docker-compose.yml. L’image utilise Python 3.11, Uvicorn et le port 8000. Vérifier la configuration Compose, la santé de l’API, les volumes d’artefacts et la confidentialité des journaux. Aucun téléchargement de modèle au démarrage.

Intervenir sur le backend uniquement quand la demande le couvre. Suivre les règles de vérification de backend/AGENTS.md.
