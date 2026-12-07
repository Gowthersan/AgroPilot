# AI Blueprint pour AgroPilot

La configuration Codex commune vit à la racine du monorepo. Les instructions spécifiques au web Vite, au mobile Expo et au backend FastAPI vivent dans les AGENTS.md de leurs dossiers. Le web reste prioritaire.

Les skills utilisent une source commune dans .agents/skills. Les profils importés servent de référence dans reference-profiles. Le manifeste garde la provenance de l’import initial depuis Momo et portfolio-mintsa. La bibliothèque commune conserve les skills importés et leurs ressources. Les points d’entrée expliquent leur application à AgroPilot et préservent le guide d’origine.

Le défaut Codex est gpt-6.2-sol avec effort low. AGENTS.md contient la grille de choix pour les autres tâches. La session fonctionne en solo. Les permissions relèvent du client Codex. Le hook UserPromptSubmit rappelle le contexte AgroPilot.

Ouvrir la session depuis la racine du monorepo pour appliquer cette configuration.

Les skills Expo vivent dans agri-pilot/.agents/skills. Chaque point d’entrée fixe le contexte du SDK 54 avant les références techniques. Le backend utilise les fiches FastAPI de la bibliothèque commune.
