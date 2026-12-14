# AgroPilot — Cadrage de la phase 0

## Revue agronomique documentaire

Le porteur du projet a choisi le manioc et le maïs comme cultures cibles. La FAO décrit le manioc et le plantain comme principales cultures vivrières du Gabon et le maïs comme une culture produite en plus petite quantité. Une enquête de terrain nationale menée au Gabon en 2021–2022 a observé mosaïque, anthracnose, nécrose foliaire, bactériose et pourriture des racines. Cela soutient le choix du manioc et confirme la pertinence locale de la mosaïque. [FAO GIEWS](https://www.fao.org/giews/countrybrief/country.jsp?code=GAB&lang=fr) · [Enquête sur les maladies du manioc au Gabon](https://doi.org/10.9734/arja/2023/v16i4402).

Pour la maïsiculture, l’IPPC documente la présence de la chenille légionnaire dans les neuf provinces du Gabon. L’IITA décrit en Afrique subsaharienne les maladies importantes du maïs, dont la rouille, les brûlures foliaires, les taches grises et le streak. Cela conforte l’intérêt d’inclure le maïs, mais le modèle actuel ne détecte pas les dégâts d’insectes ni le streak. [IPPC](https://gd.eppo.int/reporting/article-6609) · [IITA](https://iita.org/maize/).

Le diagnostic doit aider à décider s’il faut reprendre une photo, continuer l’observation ou solliciter une revue technique. Les symptômes et les classes candidates sont accompagnés d’un niveau de confiance. Un résultat incertain ou hors domaine conduit à « inconnu », sans conclusion d’état sain. Les références soutiennent cette stratégie prudente; elles ne constituent pas une validation expérimentale de son utilité auprès des producteurs.

| Culture cible | Classes présentes dans les poids locaux | Limites constatées |
| --- | --- | --- |
| Manioc | Bactériose, striure brune, acarien vert, mosaïque, sain et inconnu (CropNet). Les classes sont pertinentes pour une reconnaissance exploratoire, mais incomplètes pour le contexte gabonais. | CropNet n’a pas de classes séparées pour anthracnose, nécrose foliaire ou pourriture des racines. Un essai sur illustration légendée bactériose a prédit mosaïque à 92,08 %. L’image illustrative ne valide pas les performances terrain. |
| Maïs | Cercosporiose, rouille commune, helminthosporiose et sain (ResNet); rouille commune, tache grise, sain et `Invalid` (ViT). | Pas de classe chenille légionnaire ni streak. Dix illustrations publiques au total ne suffisent pas à confirmer l’adéquation ou les performances au Gabon. |
| Plantain, taro et igname | Aucune classe dans les trois artefacts. Le service répond `422 unsupported_crop`. | Ces cultures ne sont pas incluses dans le pilote initial. |

Sources de la couverture. [CropNet](https://www.tensorflow.org/hub/tutorials/cropnet_cassava), [ResNet](https://huggingface.co/mesabo/agri-plant-disease-resnet50/blob/main/config.json), [ViT](https://huggingface.co/wambugu71/crop_leaf_diseases_vit/blob/main/config.json).

Pour l’évaluation de phase 4, mesurer le rappel de chaque classe maladie, puis le F1 par classe, la matrice de confusion et le taux de rejet hors domaine. Les valeurs de rappel de 85 % et de rejet de 95 % restent des objectifs hypothétiques issus de l’audit initial. Aucune source consultée ne les établit comme seuils valides pour le Gabon. Le seuil logiciel de 0,45 n’est pas calibré par des observations terrain. La calibration et le choix de seuils de confiance exigent un jeu de validation représentatif, distinct du test final. La littérature sur le décalage entre images contrôlées et images de terrain met en garde contre la transposition de performances et de confiances sans cette mesure. [Étude de calibration et décalage de domaine en diagnostic foliaire](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2026.1826962/full).

**Conclusion documentaire :** le choix du manioc et du maïs est cohérent avec les sources disponibles sur le Gabon. Les sources justifient de couvrir le manioc et des problèmes du maïs, mais révèlent également des classes importantes que les modèles actuels n’ont pas. Elles ne permettent pas de valider les seuils de 85 % et 95 %, la calibration de confiance ni l’exactitude clinique/agronomique des prédictions sur photos. L’essai a identifié une confusion préoccupante entre bactériose et mosaïque. Ne pas traiter les prédictions actuelles comme des diagnostics confirmés.

Le 2 décembre 2026, le porteur du projet a accepté ce cadrage provisoire et autorisé la clôture de la phase 0. La revue documentaire établit le contexte et le choix des cultures. La pertinence complète des classes, les seuils numériques et les performances restent à confirmer en phase 4 sur des données terrain représentatives et annotées. Aucune validation par un agronome n’a été obtenue.

## Revalidation de l’architecture

- NestJS reçoit les requêtes publiques, contrôle les sessions opaques PostgreSQL/Neon et signe les URL des photos. Le code actif utilise des jetons aléatoires hachés avec SHA-256. La configuration active ne contient plus de clé JWT. Le service FastAPI expose `/internal/inference` et `/internal/chat` protégés par jeton de service.
- Les artefacts étaient déjà présents sur cette machine. Le téléchargement manuel est documenté dans `backend/README.md`. Le script `verify_models.py` charge les trois modèles sans argument et accepte `--image` et `--crop` pour un essai.
- Le SavedModel CropNet installé expose `__call__` avec `training=False`. L’inspection avec `saved_model_cli show --dir app/models/models-ml/01-cropnet-cassava --all` confirme un tenseur RGB `float32` de forme `(None, 224, 224, 3)`. La normalisation dans `[0, 1]` et l’ordre des six classes concordent avec la documentation TensorFlow.
- Les modèles de secours doivent couvrir la culture déclarée. Le manioc utilise CropNet et le riz utilise ViT. La pomme de terre accepte `potato` et les termes ambigus `patate` et `patate douce` sont rejetés.
- Le limiteur NestJS compte cinq tentatives par compte et par fenêtre de 60 secondes, dans la mémoire du processus. Le service renvoie `Retry-After` avec l’erreur `429`.

## Essai technique sur dix photos de terrain publiques

Les dix photos sont les premiers panneaux des cinq colonnes manioc et des cinq colonnes maïs de la figure 4 de Mensah et al. (2023), recadrés sans les légendes. Le service FastAPI a reçu chaque photo avec sa culture déclarée et a désactivé l’appel au service LLM pendant l’essai. Chaque réponse est issue d’un modèle réel. L’échantillon provient du Ghana et sert à vérifier le parcours technique. La qualité sur le terrain gabonais et les métriques par classe restent à mesurer. [Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10285554/figure/fig0004/) · [Données CCMT, CC BY 4.0](https://data.mendeley.com/datasets/bwh3zbpkpv/1).

| Légende de la source | Modèle | Première classe dans la culture déclarée | Confiance | Statut |
| --- | --- | --- | ---: | --- |
| Manioc, bactériose | CropNet | Mosaïque du manioc | 92,08 % | `warning` |
| Manioc, tache brune | CropNet | Inconnu | 97,14 % | `unknown` |
| Manioc, acarien vert | CropNet | Acarien vert | 89,59 % | `warning` |
| Manioc, mosaïque | CropNet | Mosaïque du manioc | 94,89 % | `warning` |
| Manioc, sain | CropNet | Inconnu | 84,70 % | `unknown` |
| Maïs, chenille légionnaire | ResNet | Cercosporiose | 0,22 % | `unknown` |
| Maïs, sauterelle | ResNet | Helminthosporiose | 43,05 % | `unknown` |
| Maïs, chrysomèle | ResNet | Sain | 4,86 % | `unknown` |
| Maïs, brûlure foliaire | ResNet | Helminthosporiose | 60,87 % | `warning` |
| Maïs, tache foliaire | ResNet | Cercosporiose | 78,78 % | `warning` |

Sur l’image bleue de test, le manioc, le maïs et le riz ont obtenu `unknown` avec un score de santé nul. Même résultat pour un maïs déclaré comme manioc et un manioc déclaré comme riz. Pour la photo de maïs avec chenille, la première classe globale de ResNet concernait la tomate. La classe est conservée dans le classement brut. Le statut de diagnostic est resté `unknown`. Une culture déclarée « patate douce » a reçu `422 unsupported_crop`.

La bactériose classée comme mosaïque à 92,08 % et le manioc sain classé `unknown` sont deux écarts à examiner avec l’agronome. Le statut de l’essai est provisoire jusqu’à validation du cadrage.

## Vérifications exécutées

| Contrôle | Résultat |
| --- | --- |
| `python -m compileall -q app scripts tests` et `python -m unittest discover -s tests -v` | Compilation réussie et 25 tests passés. Poids CropNet corrompus et poids ViT absents donnent `503 model_unavailable`. Le mock est désactivé hors tests. |
| `python scripts/verify_models.py --image api/test/blue.png --crop manioc` | Trois modèles chargés. Sur l’image bleue, CropNet renvoie `unknown` et un score de santé nul. |
| `npm run build` puis `npm run test:integration` depuis `backend/api/` | Réussis sur les services locaux raccordés au PostgreSQL/Neon et au bucket configurés. Le test vérifie la lecture signée par le propriétaire, le refus de lecture sans signature ou avec un autre compte, la réponse `404` sur `/uploads`, et la limite par compte avec `Retry-After`. |
| Contrôle ciblé du client NestJS vers FastAPI et du limiteur | Transmission vérifiée de `503 model_unavailable` sur erreur amont, et nouvelles tentatives autorisées après expiration de la fenêtre. |
| `docker compose config --quiet` et `docker compose build ml` | Configuration validée et image locale `backend-ml:latest` construite, identifiant `sha256:40e39f4b7ade21eccea0f95f57d8a89b47177f0e90677573706996ea4aa56573`. |
| `docker compose run --rm --no-deps --pull never ml sh -ec 'command -v saved_model_cli && python -m pip show torch && python scripts/verify_models.py'` | `saved_model_cli` présent, PyTorch `2.12.0+cpu` installé et trois modèles chargés à partir des volumes montés. |
