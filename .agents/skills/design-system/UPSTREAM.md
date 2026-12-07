
# Design system — variante technique de use-style

## Inspecter
1. Lire `AGENTS.md`, les règles UI applicables, le cadrage produit et les décisions techniques confirmées ; repérer les styles et composants existants.
2. Lire `design/system.md`, `design/tokens.css` et `design/components.md` s’ils existent. Ouvrir [references/contract.md](references/contract.md) avant de créer ou modifier ces artefacts et le laboratoire HTML.
3. Choisir le parcours demandé : initialiser en l’absence de contrat validé ; appliquer le contrat existant ; proposer une évolution si une nouvelle source ou un changement global est demandé.
   - Lire `../use-style/SKILL.md` depuis ce dossier ; reprendre ses alias et son catalogue sans importer ses choix par défaut liés à un autre produit. Pour `list`, lister les guides réellement disponibles et s’arrêter ; pour un nom inconnu, demander lequel retenir sans substituer un style.
   - Pour un style nommé, lire intégralement `../use-style/styles/<nom>.md`, puis les surcharges existantes `.agents/styles/<nom>.md`, `<nom>-theme.md` et `<nom>-theme-migration.md` ; inspecter `../use-style/examples/<nom>.html` s’il existe. Appliquer le contrat validé, puis les surcharges approuvées, puis le guide source ; signaler les conflits et ne pas appliquer une migration non approuvée.
   - Extraire les principes de développement des références avec la matrice du contrat : structure du shell, primitives, composition, tokens, responsive, états, interactions, motion et anti-patterns. Préserver les principes compatibles, sans importer les chemins, API ou stack d’un autre projet.

## Initialiser
4. Mener un entretien progressif, une question à la fois, sur les points manquants : usages et écrans représentatifs, appareils, identité et contre-exemples, liens/captures, polices, densité/espacements, palette, thèmes, composants, icônes, motion, accessibilité, performances, stack et sources autorisées. Réutiliser les réponses acquises.
5. Ouvrir les liens avec les outils disponibles et inspecter visuellement les références ; consulter les documentations et sources officielles actuelles pour les API et installations. Distinguer inspiration visuelle, source de code et dépendance technique ; ne pas prétendre avoir inspecté un élément inaccessible.
6. Relever pour chaque source URL exacte, éléments retenus, licence et attribution, code disponible, dépendances, compatibilité et coût de chargement. « Gratuit » ne suffit pas à autoriser sa réutilisation ; ne pas exécuter un installateur distant sans inspection.
7. Clarifier les noms ambigus (« ChatCN » peut désigner shadcn/ui) avant de retenir une source ; ne pas transformer un exemple en choix de bibliothèque ou de framework.
8. Proposer deux ou trois directions cohérentes si aucune référence unique n’est imposée ; sinon décliner cette référence en conservant les éléments explicitement demandés.
9. Construire `design/lab.html` avec sélection des variantes, contrôles de thème/densité/typographie/motion, états des composants et vues téléphone/ordinateur ; exporter la sélection pour la transmettre à l’agent. Préserver la version validée pendant les essais.
10. Utiliser uniquement des données fictives. Si la stack reste ouverte, utiliser HTML/CSS/JS pour explorer l’identité ; signaler les représentations de composants et ne pas les présenter comme des imports réels de la bibliothèque.
11. Ouvrir le laboratoire dans le navigateur si possible, fournir son chemin et recueillir les retours. Une sélection ou un export n’est pas une validation ; demander l’approbation explicite de la sélection et des sources avant de figer le contrat.
12. Après approbation, renseigner le contrat, les tokens et le catalogue avec version, preuve de validation et chemins réels ; intégrer les tokens au point d’entrée de styles seulement si la stack est confirmée et l’implémentation demandée.

## Appliquer ou faire évoluer
13. Pour chaque UI, réutiliser d’abord le composant UIArc local ; sinon consulter l’inventaire officiel UIArc, source obligatoire, et intégrer sa variante existante adaptée après vérification du code, de la licence et des dépendances. Ne pas développer un équivalent disponible.
14. Documenter la provenance par composant. Si aucun composant UIArc adapté n’existe ou n’est utilisable, exposer le manque et proposer une décision ciblée ; ne pas créer un équivalent maison ni substituer une bibliothèque sans accord explicite. Vérifier les licences et les dépendances avant intégration ; les composants Pro ne sont pas automatiquement autorisés.
15. Adapter le composant aux tokens sémantiques, à la typographie, aux états, à l’accessibilité et à la motion validés ; conserver son comportement utile et tracer les adaptations. Assembler les écrans avec les composants approuvés.
   - Construire d’abord le shell pour une landing page, puis les sections avec les primitives réelles du projet ; conserver la composition et les anti-patterns retenus de la référence. Faire la finition visuelle après application du style ; utiliser `impeccable` seulement s’il est disponible et approprié, sans en faire une dépendance.
16. Appliquer les valeurs via les tokens partagés, sans couleurs, espacements ou durées arbitraires ; consigner les exceptions validées. Respecter `prefers-reduced-motion`, clavier, focus visible et lisibilité mobile.
17. Pour une nouvelle référence, préparer un aperçu et un différentiel du contrat sans remplacer la version active ; faire approuver les changements d’identité, de source ou de dépendances, puis migrer tous les usages concernés si le changement est global.
18. Faire respecter `.agents/rules/design-system.md` même avec `use-style`, `frontend-design` ou un autre skill UI ; un style nommé reste une proposition jusqu’à validation explicite.

## Restituer puis arrêter
19. Indiquer version du contrat, sources consultées, composants réutilisés, fichiers modifiés, aperçu disponible et décisions encore ouvertes ; distinguer contrôle visuel effectué et comportement non vérifié. Respecter la règle du projet sur les tests.
20. Arrêter après le livrable demandé ; si l’approbation du thème ou une source indispensable manque, livrer le brouillon exploitable et préciser le seul choix qui empêche la suite.
