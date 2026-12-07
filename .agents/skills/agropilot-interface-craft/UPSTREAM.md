
# Un point d’entrée pour les 18 skills d’Emil Kowalski

## Inspecter
1. Identifier le mode explicite et conserver ses arguments mot pour mot. Sans mode, utiliser la table pour choisir le parcours correspondant à la demande ; si elle reste ambiguë, demander lequel. Un appel sans mode ni tâche affiche les modes et attend.
2. Lire intégralement le fichier INSTRUCTIONS.md du mode choisi avant d’agir ; son frontmatter décrit le mode interne, sans enregistrer un autre skill. Conserver ses règles, recettes, valeurs, exceptions, variantes, réponses initiales, formats de sortie et conditions d’arrêt.
3. Pour un mode nommé sans question spécifique, appliquer sa section Initial Response, si présente. Ne pas déclencher les réponses initiales des autres modes chargés comme références.
4. Les liens de la table partent du dossier de ce skill ; les modes sont conservés sous `references/upstream/skills/`. Lire les fichiers d’appui voisins quand le mode le demande. Résoudre tout lien amont vers `SKILL.md` par `INSTRUCTIONS.md` dans son dossier cible ; les autres noms et voisinages sont inchangés.

| Mode | Fichier à lire | Usage de routage |
| --- | --- | --- |
| emil-design-eng | [INSTRUCTIONS.md](references/upstream/skills/emil-design-eng/INSTRUCTIONS.md) | Design engineering général et revue UI |
| animate | [INSTRUCTIONS.md](references/upstream/skills/animate/INSTRUCTIONS.md) | Construire une animation web |
| animate-expo | [INSTRUCTIONS.md](references/upstream/skills/animate-expo/INSTRUCTIONS.md) | Animations React Native et Expo |
| review-animations | [INSTRUCTIONS.md](references/upstream/skills/review-animations/INSTRUCTIONS.md) | Revoir du mouvement existant |
| improve-animations | [INSTRUCTIONS.md](references/upstream/skills/improve-animations/INSTRUCTIONS.md) | Audit, plans, quick/deep/focus/plan/execute/reconcile |
| find-animation-opportunities | [INSTRUCTIONS.md](references/upstream/skills/find-animation-opportunities/INSTRUCTIONS.md) | Trouver les occasions utiles de mouvement |
| remove-animations | [INSTRUCTIONS.md](references/upstream/skills/remove-animations/INSTRUCTIONS.md) | Retirer ou réduire le mouvement superflu |
| choreograph | [INSTRUCTIONS.md](references/upstream/skills/choreograph/INSTRUCTIONS.md) | Coordonner plusieurs éléments animés |
| animation-performance | [INSTRUCTIONS.md](references/upstream/skills/animation-performance/INSTRUCTIONS.md) | Diagnostiquer les saccades |
| animation-vocabulary | [INSTRUCTIONS.md](references/upstream/skills/animation-vocabulary/INSTRUCTIONS.md) | Nommer un effet selon le glossaire |
| apple-design | [INSTRUCTIONS.md](references/upstream/skills/apple-design/INSTRUCTIONS.md) | Principes et interactions fluides Apple |
| gestures | [INSTRUCTIONS.md](references/upstream/skills/gestures/INSTRUCTIONS.md) | Drag, swipe, sheets et interruption |
| write-swift | [INSTRUCTIONS.md](references/upstream/skills/write-swift/INSTRUCTIONS.md) | Écrire, revoir ou migrer Swift |
| pick-ui-library | [INSTRUCTIONS.md](references/upstream/skills/pick-ui-library/INSTRUCTIONS.md) | Choisir dans le catalogue de bibliothèques d’Emil |
| prototype | [INSTRUCTIONS.md](references/upstream/skills/prototype/INSTRUCTIONS.md) | Variantes, riff, keep, sélecteur original |
| mobile-native | [INSTRUCTIONS.md](references/upstream/skills/mobile-native/INSTRUCTIONS.md) | Corriger le comportement web sur téléphone |
| break-ui | [INSTRUCTIONS.md](references/upstream/skills/break-ui/INSTRUCTIONS.md) | Fixtures, toggle, rapport, data only, +fix ou fix N |
| ask-sonner | [INSTRUCTIONS.md](references/upstream/skills/ask-sonner/INSTRUCTIONS.md) | Installation, API, style et diagnostic Sonner |

## Agir
5. Exécuter le parcours original choisi. Un appel à un autre skill d’Emil devient un appel au mode interne de même nom : lire son original et conserver les arguments, sans demander d’installer les 18 skills. Ne pas fusionner leurs règles en une politique commune ; suivre le mode spécialisé pour la sous-tâche déléguée.
6. Respecter les déclenchements explicites des modes qui l’exigent ; une demande explicite du mode ou un appel prescrit par le parcours actif les autorise. Ne pas lancer spontanément une exploration de variantes ou un changement de bibliothèque.
7. Lire les consignes AgroPilot. Pour le web, suivre le thème existant et les skills UI prévus. Pour Expo, appliquer les consignes mobiles. Exécuter le parcours en solo.
8. Conserver tous les fichiers amont intacts ; ne pas substituer les anciens résumés aux recettes. Lire [references/provenance.md](references/provenance.md) et [upstream-manifest.json](upstream-manifest.json) pour l’origine, les renommages et les empreintes avant toute mise à jour.

## Restituer puis arrêter
9. Produire le livrable et le format exigés par le mode, puis respecter son arrêt, sa sélection utilisateur ou son handoff. Nommer les modes utilisés et les étapes réellement vérifiées ; signaler les limitations d’outils et les conflits non résolus, sans annoncer une équivalence comportementale démontrée par la seule copie des fichiers.
