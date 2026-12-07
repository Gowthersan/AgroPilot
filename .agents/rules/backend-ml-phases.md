# Suivi de la roadmap backend et ML

Cette règle s’applique aux travaux demandés sur `todo/checklist-backend-ml-production.md` et sa mise en œuvre. Lire le skill `.agents/skills/agropilot-ml-phases/SKILL.md`.

Traiter la première phase ouverte et ses dépendances nécessaires. Valider chaque case par des preuves adaptées avant de la cocher. Ne pas commencer une phase suivante tant que la phase actuelle et son critère de sortie restent ouverts. Une demande explicite ultérieure de l’utilisateur peut modifier la priorité ou le périmètre. Les demandes indépendantes de la roadmap restent possibles.

Respecter les instructions de sécurité, les autorisations et les contraintes de la session. PostgreSQL/Neon est la cible et MongoDB doit être retiré après migration vérifiée.

Les agents délégués aux travaux de cette roadmap utilisent gpt-6.1-terra lorsque ce modèle est disponible dans le client. Signaler toute impossibilité de le sélectionner.
L’utilisateur choisit le modèle principal dans le client. L’agent principal vérifie les travaux et les preuves des agents délégués avant de valider une case ou une phase.

Pour chaque phase, l’agent principal délègue au moins une tâche adaptée ou une vérification indépendante à un sous-agent gpt-6.1-terra, si les outils et les instructions de la session le permettent. Il répartit les tâches indépendantes selon les capacités disponibles, attend les résultats, contrôle les preuves et effectue lui-même la validation finale. Si la délégation ou le modèle est indisponible, il le signale et poursuit les vérifications accessibles.

