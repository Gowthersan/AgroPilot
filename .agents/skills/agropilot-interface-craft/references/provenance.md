# Provenance et intégrité du corpus

Source : https://github.com/emilkowalski/skills ; commit `715c1807e08c497cfd1dc4feb450a2a3300ef2a9`, récupéré via GitHub le 9 novembre 2026.

Conserver les 31 fichiers textuels complets : 18 instructions de skills, 9 fichiers d’appui, le README amont, deux aide-mémoires et la licence MIT. Le manifeste à la racine donne pour chacun chemin original, chemin local, taille source et SHA Git du blob. La licence originale est conservée dans `upstream/LICENSE` et à la racine du skill.

Seuls les noms locaux changent : `skills/<mode>/SKILL.md` devient `references/upstream/skills/<mode>/INSTRUCTIONS.md` pour présenter un seul SKILL.md à la découverte ; `README.md` devient `references/upstream/UPSTREAM.md`. Le contenu de ces fichiers, y compris frontmatter, reste identique octet par octet. Les liens amont vers SKILL.md sont résolus vers INSTRUCTIONS.md par le point d’entrée ; les liens relatifs des recettes restent voisins. UPSTREAM.md est une copie documentaire, pas un autre workflow à installer.

L’entrée unique assure le routage, sans condenser les originaux ni remplacer leurs catalogues. Garder notamment les parcours Swift/Expo, recettes, sélecteur de prototype, fixtures break-ui, variantes de commandes, règles de revue, glossaire et réponses initiales. Les différences entre modes font partie du corpus ; ne pas les harmoniser silencieusement.

Les instructions du projet et de priorité supérieure restent applicables à chaque exécution. Un conflit ponctuel doit être signalé ; il ne justifie ni de supprimer une règle source ni de prétendre que le résultat suit exactement cette règle.

Pour une mise à jour : choisir une révision, relire les différences, importer les textes complets, actualiser manifeste et routage si nécessaire, puis comparer chaque fichier local avec son SHA Git via `git hash-object --no-filters <fichier>`. Vérifier aussi les 18 destinations, appuis et correspondances de liens. Ne pas exécuter un installateur distant pour actualiser cette copie.

Contrôles de création : 31/31 empreintes identiques à la révision indiquée. Ce contrôle prouve la fidélité des fichiers ; il ne démontre pas que deux exécutions d’un modèle produiront le même résultat.
