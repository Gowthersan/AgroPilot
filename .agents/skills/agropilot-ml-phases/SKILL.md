---
name: agropilot-ml-phases
description: "Pilote et vérifie les phases backend et ML AgroPilot avec preuves. Use when implementing, testing, or advancing the production roadmap checklist."
---

# Phases backend et ML AgroPilot

1. Lire `todo/checklist-backend-ml-production.md`, `backend/AGENTS.md` et `.agents/rules/backend-ml-phases.md`.
2. Repérer la première phase 0 à 7 contenant une case ouverte. Vérifier les cases et les preuves déjà fournies avant de reprendre.
3. Sélectionner au moins deux skills pertinents disponibles, lire leurs instructions et les annoncer. Pour du code backend, utiliser `agropilot-clean-code` et choisir notamment `server-backend-architect` ou `audit-test` selon la tâche. Ne pas choisir de skill hors sujet pour atteindre un quota.
4. Réaliser uniquement les tâches de la phase active et leurs dépendances nécessaires. Préserver les modifications existantes et la cible PostgreSQL/Neon.
5. Tester chaque comportement modifié avec les commandes réelles du dépôt et des cas utiles, dont succès et échec. Vérifier les critères de sortie, les données réelles et les validations humaines lorsqu’ils sont requis.
6. Cocher une case seulement après vérification complète. Associer à la livraison les commandes, résultats, preuves et limites. Un test simulé ne prouve pas une validation terrain ou agronomique.
7. Passer à la phase suivante uniquement lorsque toutes les cases et le critère de sortie de la phase active sont validés. En cas de blocage, continuer les tâches indépendantes de cette phase puis signaler le point précis.
8. Pour chaque phase, lancer au moins un sous-agent gpt-6.1-terra pour une tâche adaptée ou une vérification indépendante lorsque les outils et les instructions de la session le permettent. Attendre son résultat, contrôler ses preuves et effectuer la validation finale. Signaler une impossibilité de déléguer ou de choisir le modèle. Les hooks ne constituent pas une preuve de test.

Pour chaque agent délégué à cette roadmap, sélectionner explicitement le modèle gpt-6.1-terra si le client le permet. Signaler toute indisponibilité et conserver les permissions et instructions de délégation de la session.
Le modèle principal est choisi par l’utilisateur dans le client. L’agent principal vérifie lui-même les travaux et les preuves des agents délégués avant de valider une case ou une phase.

