# Contrat des artefacts de design

Ouvrir ce fichier pour produire ou modifier le contrat, les tokens, le catalogue ou le laboratoire. Réutiliser les fichiers équivalents déjà présents et consigner leurs chemins dans `design/system.md` plutôt que dupliquer la source de vérité.

## `design/system.md` — décisions et statut

Renseigner ces champs ; conserver « à décider » pour les inconnues :

| Champ | Contenu attendu |
| --- | --- |
| Statut | brouillon ou validé ; seule une approbation explicite autorise « validé » |
| Version | identifiant stable ; incrémenter après chaque évolution approuvée |
| Validation | date, sélection exacte, message ou référence de l’approbation utilisateur |
| Portée | application, écrans, thèmes et appareils couverts |
| Identité | attributs visuels retenus, références, éléments à conserver, contre-exemples |
| Typographie | familles, sources/licences, fallbacks, graisses, tailles, interlignes, approche des nombres financiers |
| Couleurs | rôles sémantiques, variantes par thème et états ; distinguer les statuts autrement que par la couleur |
| Géométrie | échelles d’espace, rayons, bordures, ombres, tailles, grilles, densité, seuils responsifs, couches |
| Motion | déclencheurs, propriétés animées, durées, courbes, limites, équivalents sans mouvement |
| Accessibilité | contrastes visés, focus, clavier, zones tactiles, zoom et erreurs de formulaire |
| Technique | framework, styles, icônes, composants, animations, versions ; séparer confirmé et proposé |
| Sources | liste explicite autorisée pour le code, les icônes, les fontes et la motion ; dépendances transitives examinées |
| Exceptions | justification, périmètre et validation de chaque écart au contrat |
| Intégration | chemins des tokens, point d’entrée CSS, composants locaux et usages à migrer |
| Historique | évolution approuvée, ancien/nouveau, impacts et approbation associée |

Une référence esthétique n’autorise pas automatiquement sa bibliothèque. Une dépendance technique autorisée ne rend pas tous ses composants visuels approuvés. Distinguer les primitives indispensables au fonctionnement du framework des sources de composants UI.

## Héritage technique de `use-style`

Conserver dans `design/system.md` le nom du style de base, le chemin du guide, sa révision si connue, les exemples effectivement consultés et l’ordre des surcharges approuvées. Lier ces fichiers plutôt que copier le catalogue de `use-style` ; relire les sources avant une évolution et ne pas répercuter automatiquement leurs changements sur le contrat validé.

Avant intégration, remplir cette matrice pour les principes pertinents du guide et des nouvelles références :

| Principe source | Preuve | Traduction dans AgroPilot | Décision |
| --- | --- | --- | --- |
| Shell et hiérarchie | section du guide ou fichier source | structure, panneaux, navigation, ordre de construction | conservé / adapté / écart à valider |
| Primitives et composition | composant et usage réels | primitive locale, variantes, responsabilités, points d’extension | conservé / adapté / écart à valider |
| Tokens et chargement | CSS, thème, chargement des fontes | correspondance vers les tokens locaux, portée et fallback | conservé / adapté / écart à valider |
| Responsive et états | breakpoints, débordement, clavier, focus | comportements mobile/bureau et états accessibles | conservé / adapté / écart à valider |
| Motion et rendu | déclencheurs, timings, dépendances | mécanisme compatible, réduction du mouvement, coût | conservé / adapté / écart à valider |
| Anti-patterns | interdiction explicite du guide | contrainte applicable et portée, ou conflit à résoudre | conservé / adapté / écart à valider |

Rattacher chaque décision à un chemin, une section ou une URL inspectée ; indiquer « non observable » si seule une capture est disponible. Ne pas déduire une architecture ou une bibliothèque d’une apparence visuelle. Vérifier l’existence des primitives citées avant de les réutiliser : `GridTheme*`, les chemins Codelynx et les composants NowStack sont des exemples de leurs projets sources, pas des fichiers présumés d’AgroPilot.

Préserver l’intention technique lors d’une adaptation de stack : traduire les tokens et mécanismes dans la stack confirmée, documenter les écarts et demander une décision si l’équivalence modifie un comportement ou un principe retenu. Le shell, les primitives et les interactions font partie du design au même titre que la palette.

## `design/tokens.css` — valeurs communes

- Définir des propriétés CSS personnalisées pour les valeurs validées : palette de base, rôles sémantiques, typographie, espaces, dimensions, rayons, bordures, ombres, couches, durées et courbes.
- Définir les variantes de thème approuvées par des sélecteurs explicites ; prévoir la réduction des animations selon le contrat.
- Nommer les rôles (`--color-surface`, `--color-text`, `--color-action`, `--space-control-gap` par exemple), puis y rattacher les composants.
- Ne pas remplir un contrat final avec des valeurs arbitraires ; conserver les propositions dans les artefacts de brouillon tant qu’elles ne sont pas approuvées.
- Raccorder les tokens au système de styles retenu ; si un format généré est nécessaire, désigner une seule source de vérité et documenter la génération.

## `design/components.md` — catalogue et provenance

Pour chaque composant ou recette approuvée, consigner :

| Champ | Contenu attendu |
| --- | --- |
| Identifiant | nom, rôle, variantes et états approuvés |
| Provenance | URL exacte du composant et de son code, version/révision si disponible, date de consultation |
| Droits | licence et chemin/URL du texte, attribution et conditions de redistribution |
| Intégration | fichier local réel ou import réel, dépendances directes et transitives examinées |
| Adaptations | tokens consommés, différences avec la source, comportements préservés |
| Usage | exemples d’emploi et restrictions, liens vers écrans concernés |
| Statut | proposé, approuvé ou intégré ; preuve d’approbation et version du thème |

Ne jamais inventer un import, une API ou une référence de composant. Si les sources autorisées ne couvrent pas le besoin, proposer leur extension ou une création explicitement approuvée avant implémentation.

## `design/lab.html` — sélection visuelle

- Construire un laboratoire utilisable sans build lorsque la stack est indécise ; avec une stack confirmée, réutiliser les composants réels lorsque possible et conserver ce HTML comme point d’accès si nécessaire.
- Séparer panneau de configuration et aperçu produit ; rendre les choix opérables au clavier et indiquer clairement la sélection courante.
- Prévoir sélection des directions, palette, fontes, densité, rayons et motion selon les choix proposés ; proposer uniquement les thèmes pertinents pour l’entretien.
- Montrer boutons, champs, navigation, cartes, liste/table, formulaire, dialogue et notifications selon les sources envisagées ; inclure focus, disabled, erreur, chargement et vide.
- Montrer un écran représentatif du périmètre confirmé avec données fictives, en vue mobile et bureau ; simuler les comportements non branchés en les signalant.
- Exporter une sélection JSON téléchargeable contenant version du brouillon, identifiants de variantes, valeurs sélectionnées et sources ; permettre son import pour reprendre la session. Ne pas prendre `localStorage` pour un contrat durable.
- Afficher « brouillon » et préciser que l’export doit être transmis à l’agent puis approuvé dans la conversation ; ne pas écrire « validé » sur simple clic de sélection.
- Identifier les limites de fidélité, les fontes distantes, les représentations sans code source et les états encore non inspectés ; ne pas masquer ces limites avec des captures statiques.
