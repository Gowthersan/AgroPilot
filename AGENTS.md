# AgroPilot — configuration agent

## Priorité produit
La phase actuelle porte sur le site vitrine `agro-pilot-web/`, utilisable indépendamment de l’API. Le backend est en attente de reprise explicite. Le mobile conserve son architecture et ses instructions Expo. Préserver la présentation web existante jusqu’à une demande de modification. Ne pas présenter les fonctionnalités prévues comme disponibles sans preuve.

## Fonctionnement solo
L’agent principal réalise lui-même exploration, planification, implémentation, revue et vérification. Les profils importés sont une bibliothèque de référence. Pour la roadmap backend et ML, déléguer des tâches et tests aux agents conformément à la règle de suivi des phases. Pour les autres travaux, une délégation nécessite une demande explicite de l’utilisateur. Les instructions du client et de la session prévalent.

## Modèles Codex

| Travail | Modèle | Effort |
| --- | --- | --- |
| Travail courant, implémentation et code | `gpt-6.2-sol` | `low` |
| Retouche très minime et bien délimitée | `gpt-6-luna` | Réglage du client |
| Tâche complexe | `gpt-6.2-sol` | `high` |
| Analyse, revue, vérification, planification, debug, traitement des erreurs, tests et orchestration | `gpt-6.2-sol` | `high` |
| Tâche très complexe ou susceptible de casser la production | `gpt-6.2-astra` | `medium` |

Choisir le niveau le plus exigeant qui s’applique à l’objectif de la session. Les contrôles de fin d’une implémentation courante restent inclus dans cette session. Une mission principalement consacrée à la revue ou aux tests suit la ligne dédiée. Les paramètres du dépôt définissent le défaut. Le modèle principal est choisi dans le client. Pour la roadmap backend et ML, les agents délégués utilisent gpt-6.1-terra.

## Workflow
Pour un travail non trivial, établir un plan court comprenant réalisation et vérification. Lire les instructions du dossier concerné, les versions et scripts réels avant de choisir une API. Lire `.agents/skills/agropilot-clean-code/SKILL.md` avant toute modification de code. Lire seulement les règles et skills pertinents. Respecter les structures existantes, séparer les responsabilités et justifier les nouveaux fichiers. Corriger la cause du problème avec un changement ciblé.

Pour une interface web, lire les skills `design-system`, `frontend-design` et `frontend-dev-guidelines` dans `.agents/skills/`. Ces skills décrivent la stack et les conventions du site AgroPilot.

## Périmètres
- Web — React, TypeScript, Vite, Tailwind et composants existants. pnpm pour le développement demandé par l’utilisateur.
- Mobile — Expo et React Native. Lire `agri-pilot/AGENTS.md` et `.agents/PROJECT_STRUCTURE.md` dans ce dossier. Conserver les catégories racines existantes et npm avec son verrouillage. Consulter la documentation officielle Expo SDK 54 avant le code.
- Backend — FastAPI, PostgreSQL et modèles locaux. Lire `backend/AGENTS.md` lors d’une reprise autorisée. Préserver les règles de fiabilité ML et la confidentialité.

## Vérification et livraison
Valider les configurations et scripts modifiés. Pour le web, exécuter lint et build après un changement applicatif. Pour le mobile, exécuter au minimum lint et typecheck, puis Expo Doctor après configuration ou dépendances. Choisir les tests pertinents selon le comportement changé. Rapporter les commandes réellement exécutées et leurs résultats, les limites et le travail restant. Donner l’URL locale du web après une intervention web. Ne pas déployer ni publier implicitement.

## Sécurité et Git
Préserver le travail existant. Garder les secrets hors du code, des logs et des bundles. Vérifier le diff avant livraison. Chaque commit d’agent inclut `Co-Authored-By: Codex <noreply@openai.com>`.

La provenance et les limites de la configuration sont décrites dans `.aiblueprint/README.md`.

## Roadmap backend et ML
Pour les travaux sur la checklist backend et ML, appliquer [la règle de suivi des phases](.agents/rules/backend-ml-phases.md) et le skill agropilot-ml-phases.

