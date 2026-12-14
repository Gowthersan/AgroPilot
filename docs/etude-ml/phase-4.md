# Phase 4 · Évaluation publique du candidat MobileNet

**Évaluation clôturée le 12 décembre 2026 sur décision du porteur du projet.** Le MVP retient l’aide à l’observation du manioc et du maïs. La promotion de MobileNet V8 est refusée sur les résultats mesurés. Le lot de régression est vérifié localement et son exécution obligatoire en CI reste un prérequis à toute promotion.

Cette évaluation porte sur le checkpoint `MobileNet-42.pt` de l’étude comparative, sélectionné à l’époque 5. Le gel V8 contient **3 287 feuilles dans le test et 15 images hors domaine**. Les manifestes, les empreintes de chaque image, les classes et les groupes du gel ont été vérifiés. Les partitions de développement et de test sont disjointes sur les identifiants, les groupes de fuite et les empreintes des images et de leurs sources.

## Règle fixée sur la validation

Le facteur de température **1,1144** minimise l’entropie croisée sur une grille de 129 valeurs de 0,25 à 4. L’entropie croisée passe de **0,5097 à 0,5065** sur la validation utilisée pour ce réglage. Pour la décision par culture, le score est la plus grande probabilité calibrée parmi les classes de la culture déclarée, sans renormalisation. Une image hors domaine est considérée comme rejetée si le score reste sous le seuil pour chacune des deux cultures.

Le seuil expérimental de **0,902074** est placé juste au-dessus du plus haut score des 13 non-feuilles de validation. Cette taille de lot imposait 13 rejets sur 13 pour atteindre la cible exploratoire de 95 %. Le seuil conserve **1 660 des 3 267 feuilles de validation (50,81 %)**.

Il détecte **1 594 des 2 873 feuilles malades de validation (55,48 %)**. Pour cette règle à seuil unique et ce score, c’est le meilleur rappel binaire compatible avec la cible empirique de rejet. Un seuil plus élevé peut seulement retirer des prédictions, et un seuil inférieur réadmet au moins une non-feuille, ce qui plafonne le rejet à 12/13 (92,31 %). Le contrôle `--validation-only` reproduit le réglage et ce constat en lisant uniquement les artefacts et partitions de développement requis.

## Protocole de comparaison

Les métriques du candidat couvrent les neuf classes annotées. Les variantes dégradées conservent les mêmes photos et annotations. Le flou gaussien de rayon 2 et la recompression JPEG de qualité 25 sont appliqués chacun à la photo préparée avant le tenseur du réseau. Les résultats par classe et les matrices utilisent l’étiquette réelle en ligne.

Le comparateur entre modèles utilise uniquement les feuilles dont la classe annotée a un équivalent explicite pour chaque modèle de la culture. Une prédiction hors correspondance est comptée comme une erreur. Les étiquettes `green_mottle` et `green_mite` restent distinctes. Une brûlure ou une rouille annotée sans espèce ne donne pas de correspondance avec les classes spécifiques de ResNet et ViT. Les F1 des cohortes communes décrivent ces cohortes, avec leurs propres effectifs. Les historiques d’entraînement des modèles servis n’établissent pas leur indépendance vis-à-vis de toutes ces sources publiques.

Les mesures proviennent de l’[évaluateur MobileNet](../../backend/scripts/evaluate_mobilenet.py) et du [comparateur de corpus](../../backend/scripts/compare_corpus.py). Les entrées et les prédictions individuelles restent dans le périmètre privé.

## Résultats sur les 3 287 feuilles

| Entrée | F1 macro global | F1 macro avec la culture déclarée | Exactitude avec la culture déclarée | F1 macro avec rejet | Feuilles conservées |
| --- | ---: | ---: | ---: | ---: | ---: |
| Photo préparée | 67,93 % | 68,60 % | 79,86 % | 43,60 % | 1 651 / 3 287 |
| Flou gaussien | 48,66 % | 56,85 % | 68,73 % | 14,87 % | 263 / 3 287 |
| JPEG qualité 25 | 61,59 % | 62,29 % | 68,57 % | 31,94 % | 966 / 3 287 |

Sur photos préparées, le modèle détecte une maladie sur **2 708 / 2 893 feuilles malades (93,61 %)** quand seule la culture est imposée. Le seuil ramène ce résultat à **1 588 / 2 893 (54,89 %)**. Cette détection binaire compte toute prédiction de maladie comme une détection. L’identification de la maladie exacte est plus difficile, avec un rappel macro de **66,78 %** sur les sept classes malades avant seuil et **29,20 %** avec le seuil. Les feuilles malades déclarées saines passent de 185 à cinq.

### Métriques par classe sur photos préparées, avec la culture déclarée

| Classe | Effectif | Précision sans seuil | Rappel sans seuil | F1 sans seuil | Rappel avec seuil | F1 avec seuil |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Manioc · Bactériose | 163 | 62,62 % | 41,10 % | 49,63 % | 6,13 % | 11,43 % |
| Manioc · Striure brune | 324 | 66,44 % | 59,26 % | 62,64 % | 24,38 % | 38,35 % |
| Manioc · Marbrure verte | 358 | 61,02 % | 60,34 % | 60,67 % | 28,21 % | 42,98 % |
| Manioc · Sain | 386 | 58,98 % | 68,91 % | 63,56 % | 7,77 % | 14,25 % |
| Manioc · Mosaïque | 1 974 | 91,27 % | 92,65 % | 91,96 % | 67,88 % | 80,00 % |
| Maïs · Taches grises | 12 | 37,93 % | 91,67 % | 53,66 % | 25,00 % | 33,33 % |
| Maïs · Sain | 8 | 100,00 % | 100,00 % | 100,00 % | 100,00 % | 100,00 % |
| Maïs · Brûlure foliaire non spécifiée | 36 | 78,95 % | 41,67 % | 54,55 % | 2,78 % | 5,41 % |
| Maïs · Rouille non spécifiée | 26 | 80,77 % | 80,77 % | 80,77 % | 50,00 % | 66,67 % |

<details>
<summary>Matrice de confusion en effectifs, sans seuil de rejet</summary>

| Réel ↓ / Prédit → | Bactériose | Striure | Marbrure | Manioc sain | Mosaïque | Taches grises | Maïs sain | Brûlure | Rouille |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bactériose | 67 | 16 | 7 | 58 | 15 | 0 | 0 | 0 | 0 |
| Striure | 20 | 192 | 32 | 43 | 37 | 0 | 0 | 0 | 0 |
| Marbrure | 3 | 20 | 216 | 43 | 76 | 0 | 0 | 0 | 0 |
| Manioc sain | 16 | 26 | 31 | 266 | 47 | 0 | 0 | 0 | 0 |
| Mosaïque | 1 | 35 | 68 | 41 | 1 829 | 0 | 0 | 0 | 0 |
| Taches grises | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 1 | 0 |
| Maïs sain | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| Brûlure | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 15 | 5 |
| Rouille | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 3 | 21 |

</details>

### Rejet hors domaine

Le seuil expérimental rejette **15 / 15** non-feuilles du test pour les deux cultures déclarées. L’intervalle de Wilson à 95 % va de **79,6 % à 100 %** compte tenu de l’effectif. Le rappel binaire des maladies avec rejet (54,89 %) reste sous l’objectif provisoire de 85 %. Le seuil reste un résultat d’évaluation locale et requiert une validation agronomique avant tout usage dans le service.

### Comparaison sur les classes communes

| Culture | Modèle | Effectif commun | Exactitude | F1 macro |
| --- | --- | ---: | ---: | ---: |
| Manioc | MobileNet V8 | 2 847 | 82,68 % | 68,92 % |
| Manioc | CropNet | 2 847 | 80,12 % | 71,86 % |
| Maïs | MobileNet V8 | 20 | 95,00 % | 97,83 % |
| Maïs | ResNet | 20 | 90,00 % | 92,51 % |
| Maïs | ViT | 20 | 65,00 % | 76,19 % |

Sur le manioc, CropNet obtient **2,93 points** de F1 macro de plus. Son rappel de la bactériose atteint **52,76 %**, contre **41,10 %** pour MobileNet. Les 358 feuilles annotées « marbrure verte » sont exclues de cette comparaison. La mesure manioc a été exécutée par lots de 16 pour réduire le temps de calcul. Les prédictions en tête de chaque modèle concordent avec celles de l’adaptateur de service, vérifiées sur six images du test.

Pour le maïs, la cohorte commune comprend 12 cas de taches grises et huit feuilles saines. Elle exclut 36 brûlures foliaires non spécifiées et 26 rouilles non spécifiées. Les 18 faux positifs « taches grises » issus de ces classes comptent dans la précision du test complet. La rouille commune et la brûlure du Nord restent réservées au pré-entraînement dans V8, sans test indépendant.

## Revue du périmètre MVP

Le manifeste du test compte 3 204 annotations Cassava Kaggle 2020, une annotation Mendeley manioc, 74 annotations PlantDoc et huit annotations TARI Zenodo. Toutes sont des annotations source sans adjudication AgroPilot. Le [suivi des données](../../todo/dataset-unifie-phase-2.md) documente les sources et leurs conditions d’usage. Les effectifs maïs par classe, la nature parfois générique des libellés et le rappel de 41,10 % sur la bactériose limitent l’usage des classes pour décider d’une intervention.

Le [catalogue de recommandations](../../backend/app/data/recommendations_fr.json) contient des actions de surveillance, de reprise de photo et de confirmation. Il contient aussi des interventions comme l’isolement des plants, le retrait de feuilles ou l’exclusion de boutures. Ces interventions et tout conseil de traitement exigent une revue agronomique. Pour un MVP d’aide à l’observation, le périmètre proposé couvre la reprise de photo, l’observation d’autres feuilles, le suivi de l’évolution et l’orientation vers un technicien. Le statut « sain » doit rester une indication sur la photo. Les valeurs actuelles de sévérité et de score de santé proviennent de règles logicielles et ne mesurent ni l’étendue des symptômes ni la santé de la parcelle. Cette revue documentaire n’a pas modifié le catalogue servi.

### Décision pour le MVP

Conserver le manioc et le maïs dans le parcours d’observation assistée par photo. L’utilisateur renseigne la culture et documente ce qu’il voit. Le parcours peut l’aider à reprendre une photo, à observer plusieurs feuilles et à suivre l’évolution. L’orientation vers un technicien reste une option si un interlocuteur est accessible. Les consignes d’isolement, de retrait de feuilles, d’exclusion de boutures et de traitement sont écartées du périmètre utilisateur.

Lancer ce parcours sans étiquette de maladie automatique, statut « sain », score de santé ni sévérité issus du modèle. Aucune classe prédite n’est indispensable à ce parcours. La mosaïque et la bactériose du manioc restent des priorités d’évaluation interne. Au seuil testé, leurs rappels respectifs sont de 67,88 % et 6,13 %. Pour le maïs, le test ne comporte que 82 feuilles et deux classes spécifiques restent sans test indépendant. Les modèles servis restent également hors du périmètre des décisions utilisateur. Leur comparaison porte sur des sous-ensembles de classes et n’établit pas une règle de rejet validée.

Décision de phase 4 sur MobileNet V8 : **promotion refusée sur les preuves actuelles**. Les objectifs exploratoires de 85 % de rappel binaire et de 95 % de rejet restent des références d’évaluation pour une future capacité de diagnostic. Le résultat V8 ne les atteint pas conjointement. Toute nouvelle règle sera définie sur la validation avant mesure indépendante. La revue agronomique et la validation terrain sont reportées à la V2. L’absence de terrain ne bloque pas le périmètre d’observation du MVP. Cette décision fixe le périmètre produit ; son application dans les interfaces et API utilisateur reste à réaliser.

## Qualité des images

FastAPI retourne `422 low_quality_image` pour un côté inférieur à 32 px ou une image RGB uniforme, avant prédiction. L’API NestJS transmet ce code. Le minimum de 32 px sert de garde-fou technique. Le flou est contrôlé par un test de l’indicateur de variance des contours et par les mesures de dégradation du modèle ci-dessus. Aucun seuil de flou agronomique n’a été fixé. Le stockage de travail garde les dimensions du JPEG RGB. Chaque adaptateur conserve son redimensionnement d’inférence.

## Lot de régression et fusion

Le [manifeste de référence](../../backend/scripts/reference_candidate_v8.json) fige 54 images de validation, six par classe, sélectionnées par identifiant. Il contient des références, des empreintes et les sorties attendues du candidat. Les images et les poids restent dans les répertoires privés ignorés par Git. Le [contrôle HTTP](../../backend/scripts/reference_regression.py) vérifie les empreintes puis compare l’étiquette et la confiance en tête de réponse, avec une tolérance absolue de 0,0001. Il mesure la stabilité du parcours candidat sur un lot équilibré de validation. La performance du modèle est mesurée sur le test public figé.

Le workflow API retire la fusion automatique de `agro-api` vers `main` et limite le jeton à la lecture du dépôt. L’ancien job fusionnait après un déploiement simulé et pouvait créer un commit de fusion jamais testé. Le contrôle sur les 54 images reste local. Un contrôle GitHub bloquant exige un environnement autorisé à lire le poids et les images, ainsi que l’activation du contrôle requis sur la branche cible.

## Commandes de reproduction

Depuis `backend/`, avec les dépendances ML de l’API et l’archive privée extraites localement.

```powershell
python scripts/evaluate_mobilenet.py --dataset datasets/agropilot-unified/v8 --checkpoint models/candidates/MobileNet-42.pt --study tmp/kaggle-etude-v8 --validation-only
python scripts/evaluate_mobilenet.py --dataset datasets/agropilot-unified/v8 --checkpoint models/candidates/MobileNet-42.pt --study tmp/kaggle-etude-v8
python scripts/compare_corpus.py --checkpoint models/candidates/MobileNet-42.pt --manifest datasets/agropilot-unified/v8/test.csv --image-root datasets/agropilot-unified/v8 --crop manioc
python scripts/compare_corpus.py --checkpoint models/candidates/MobileNet-42.pt --manifest datasets/agropilot-unified/v8/test.csv --image-root datasets/agropilot-unified/v8 --crop maize
```

Le script local `backend/tmp/phase4-compare-cassava-batch.py` a produit la comparaison manioc par lots. Les relevés complets de cette session sont dans `backend/tmp/phase4-mobilenet.json`, `backend/tmp/phase4-comparison-manioc-batch.json` et `backend/tmp/phase4-comparison-maize.json`.

### Vérifications de clôture technique

| Commande | Résultat local |
| --- | --- |
| `python -m compileall -q app scripts tests` | Compilation passée. |
| `python -m unittest discover -s tests -v` | 51 tests passés. |
| `python -m unittest discover -s tests -p test_internal_inference.py` | 5 tests passés après ajout du contrôle d’image uniforme sur la route candidate. |
| `python scripts/verify_models.py` | CropNet, ResNet et ViT chargés. |
| `python scripts/evaluate_mobilenet.py ... --validation-only` | Checkpoint vérifié et inférence sur les 13 non-feuilles de validation. Seuil et rappel de validation reproduits. |
| `npm run build` depuis `backend/api` | Compilation TypeScript passée. |
| `python scripts/reference_regression.py` | 54 requêtes passées avec chargement normal du vrai candidat au démarrage FastAPI. |
| `python -m unittest tests.test_reference_regression -v` | Une prédiction divergente fait échouer le contrôle. |
| Assertions Node sur `MlService.inference` avec réponses HTTP simulées | Codes `422 low_quality_image` et `503 model_unavailable` transmis. Le parcours NestJS avec Neon et S3 n’a pas été exécuté. |
| Lecture du YAML par PyYAML et `git diff --check` | Graphe des jobs et permissions vérifiés localement. |
