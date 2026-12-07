# AgroPilot web
Appliquer le `AGENTS.md` du monorepo et les règles de `../.agents/rules/`. Priorité actuelle au site vitrine autonome. Travailler en solo.

Lire les skills partagés `agropilot-clean-code`, `design-system`, `frontend-design` et `frontend-dev-guidelines` selon la tâche. Préserver le style observé dans `src/`, Tailwind, les composants existants et les animations accessibles. Confirmer toute refonte visuelle dans la demande utilisateur.

Utiliser `pnpm dev --host 127.0.0.1` pour démarrer. Vérifier les scripts réels dans `package.json`. Après modification applicative, lancer `pnpm lint` et `pnpm build`. Conserver `package-lock.json` existant, éviter une migration de gestionnaire de paquets incidente. Fournir l’URL réellement affichée par Vite et vérifier sa réponse HTTP.
