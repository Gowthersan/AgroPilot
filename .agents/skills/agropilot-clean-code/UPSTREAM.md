
# Organisation du code AgroPilot

Avant toute modification de code, lire ce document et les règles du dépôt. Identifier la fonctionnalité, les fichiers existants qui en portent la responsabilité et leurs dépendances.

- Pour chaque fonctionnalité créée ou modifiée, frontend ou backend, regrouper systématiquement le code par domaine puis par catégorie de responsabilité. Appliquer la même convention au tableau de bord, à l'authentification, aux profils, aux paramètres, au budget et aux futurs domaines, sans attendre que l'utilisateur le redemande.
- Ranger les responsabilités existantes dans des dossiers explicites adaptés : `pages`, `components`, `styles`, `hooks`, `api`, `types`, `models`, `schemas`, `constants`, `actions`, `lib`, `utils`, ou catégories serveur comme contrôleurs, services, repositories, DTO et guards. Créer les catégories nécessaires au code réel, sans dossiers vides ni fichiers placés au hasard à la racine.
- Avant d'écrire, identifier les responsabilités et leurs emplacements ; ne pas réunir par défaut interface, accès API, types, constantes et logique dans un seul fichier. Séparer les responsabilités distinctes dans le périmètre travaillé, mettre à jour les imports et vérifier la structure avant livraison. Documenter précisément toute séparation non réalisée et sa raison.
- Compléter un fichier cohérent existant lorsqu'il accueille naturellement le changement. Créer un fichier seulement si une responsabilité distincte, un besoin de réutilisation ou une limite technique le justifie ; une longueur arbitraire ne suffit pas.
- Garder les fonctions liées proches les unes des autres et les organiser en catégories lisibles. Choisir des noms explicites ; éviter les fichiers fourre-tout et les abstractions spéculatives.
- Respecter les structures et conventions déjà confirmées dans le dépôt. Ne pas anticiper une arborescence ou une stack encore à décider.
- Préserver les contrats, limiter la portée des modifications et considérer les autorisations et l'isolation des organisations. Documenter les compromis utiles pour un audit ultérieur.

Sur le mobile, les catégories racines définies dans `agri-pilot/.agents/PROJECT_STRUCTURE.md` priment sur le classement par domaine proposé ci-dessus. Sur le web et le backend, respecter les conventions observées.
