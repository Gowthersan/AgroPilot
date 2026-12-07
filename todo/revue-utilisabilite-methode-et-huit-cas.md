# Revue des huit scènes et protocole proposé

Le 6 décembre 2026, examen visuel par un agent des huit originaux JPEG 800 × 600 extraits en mémoire de `backend/datasets/cassava-leaf-disease-classification.zip`, aux indices zéro-basés du fichier `backend/datasets/phase2-review/usability-sample-100.json`. La visualisation réunissait quatre originaux à leur résolution native par planche. L'appréciation concerne la lisibilité, pas la validité agronomique. Aucune modification du corpus ou de ses étiquettes.

| Indice | Original `train_images/` | Observation | Décision provisoire |
|---|---|---|---|
| 16 | 2964894832.jpg | Plusieurs feuilles visibles mais assez petites, plante entière, sol et pied dans le cadre. | À arbitrer pour un modèle à entrée 256 : détails fins et contexte important. |
| 28 | 4284428305.jpg | Feuille centrale colorée visible ; nombreuses feuilles et tiges se superposent. | À arbitrer : sujet identifiable, confusion de sujet possible. |
| 35 | 452327589.jpg | Plante entière, plusieurs feuilles colorées lisibles, sol et ombres. | Conserver provisoirement ; vérifier l'entrée transformée et le cadrage cible. |
| 36 | 1809652943.jpg | Vue large sur plante, branches et végétation ; feuilles petites. | À arbitrer : faible taille du sujet et détails peu lisibles après réduction. |
| 57 | 1378549599.jpg | Plante et feuilles visibles mais scène large avec végétation environnante. Étiquette source healthy. | À arbitrer : vérifier la lisibilité de l'état des feuilles ; pas de conclusion sur la santé. |
| 66 | 3029350493.jpg | Plante centrale et feuilles colorées visibles, sol et chaussures en bordure. | Conserver provisoirement ; contrôler les détails à 256 et les indices de contexte. |
| 89 | 795110663.jpg | Feuilles colorées au premier plan mais partiellement coupées ; terre et branches visibles. | À arbitrer : cadrage partiel et sujet potentiellement ambigu. |
| 91 | 1396847821.jpg | Feuilles au centre avec zones desséchées ; arrière-plan chargé et branches. | À arbitrer : détails visibles mais attribution et diagnostic incertains. |

Ces décisions ne sont ni des exclusions ni une validation des étiquettes. Les IDs complets et classes sont dans le JSON de l'échantillon ; l'original correspondant est identifié ci-dessus. Les vignettes transformées 256 × 256 doivent être comparées avant toute décision d'utilisation : la netteté de l'original ne prouve pas celle de l'entrée du modèle. Un spécialiste est nécessaire pour arbitrer les étiquettes ou symptômes incertains.

## Revue exhaustive proposée

1. Figer le manifeste exact de la population, sa version et son empreinte ; vérifier les 25 655 identifiants uniques et leur couverture, et traiter explicitement les images hors domaine séparément. Ne pas assimiler ce nombre aux 25 677 images v1 ou aux 28 hors domaine v3.
2. Définir avant revue le cadrage attendu, les motifs opérationnels et exemples de référence : sujet identifiable et suffisamment visible à 256, occultation, flou, exposition, cadrage, contexte ; distinguer `utilisable`, `à arbitrer` et `inutilisable`. Ne pas inférer une maladie à partir de la qualité visuelle.
3. Mettre en place une interface locale à reprise par lots, affichant l'entrée 256 et l'original à la demande, avec navigation, zoom et décisions persistées par ID, version de manifeste, date, réviseur et motif. Les planches existantes et Pillow permettent l'inspection ponctuelle ; aucun outil de revue exhaustive avec sauvegarde et contrôle de couverture n'a été vérifié ici. Ne jamais déduire une décision des images simplement affichées.
4. Piloter sur un lot stratifié par culture, classe et source ; chronométrer réellement les décisions et mesurer les désaccords d'une seconde revue indépendante. Ajuster critères et cadence avant estimation de charge. À titre illustratif, 5–15 secondes par image représentent environ 36–107 heures nettes pour 25 655 images, hors arbitrage, pauses, contrôles et mise en place ; ce n'est pas une mesure du projet.
5. Parcourir chaque ID une fois au minimum, reprendre les cas incertains en double aveugle puis arbitrer, conserver un journal append-only et vérifier qu'aucun ID ne manque ou ne possède plusieurs décisions finales contradictoires. Suivre couverture, motifs et incertitudes par classe/source/split ; auditer un échantillon de décisions simples indépendamment.
6. Recalculer les effectifs et risques de déséquilibre avant tout changement de sélection ; préserver splits, traçabilité, sources et version immuable. Une revue d'image ne valide ni les droits ni la performance terrain, et le test final ne doit pas servir à ajuster le modèle.

## Paire à conflit possible du premier lot

La planche `backend/datasets/phase2-review/visual-batches/possible-conflict.jpg` montre deux vues très proches de feuilles jaunes pendantes et de végétation similaire. Elles pourraient montrer la même plante ou scène, mais cette planche ne suffit pas à l'établir. L'indice 4 (`8415e147f3d5c32d53303fb292c6bb82e5162a877a20c06e565af9bf51b855df`, original `1542749471.jpg`) porte l'étiquette source `cassava:bacterial_blight` ; l'indice 36 (`06e8fb340b43bf781fa41eee9e99652299ea04f3c0589223372949ac7f9e15e4`, original `2984109922.jpg`) porte `cassava:healthy`. Les deux sont dans train ; les empreintes des originaux diffèrent. Leurs étiquettes sont divergentes, mais une contradiction sur la même plante reste à confirmer. Recommandation : signaler les deux pour quarantaine provisoire dans une prochaine sélection, examiner les originaux et les voisins de similarité inter-splits, puis solliciter un arbitrage indépendant ; ne pas réétiqueter automatiquement ni modifier le corpus actuel.
