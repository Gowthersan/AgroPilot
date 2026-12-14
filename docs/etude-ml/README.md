# AgroPilot · Étude comparative V8

[Notebook autonome](agropilot-v8.ipynb) · [Mission de l’agent](MISSION-KAGGLE.md) · [Cadrage](../framing.md)

## Préparer la session

Créer un **nouveau brouillon privé** sur [Kaggle](https://www.kaggle.com/code), importer le fichier ipynb entier pour conserver les 44 cellules. Réutiliser les entrées du [benchmark V8](https://www.kaggle.com/code/morelmintsa/agropilot-phase-3-v8). Repérer les entrées par leur contenu sous /kaggle/input, quelle que soit leur appellation.

| Entrée | Contenu attendu |
| --- | --- |
| agropilot-v8-manifests | run-config-v8.json, release.json, train.csv, validation.csv dans un même dossier |
| agropilot-v7-open-images | images/maize et autres photos ouvertes, chemins conservés dans V8 |
| [Compétition Cassava](https://www.kaggle.com/competitions/cassava-leaf-disease-classification/data) | train_images/*.jpg depuis la source officielle |
| Poids ImageNet du runner | mobilenet_v3_small-047dcff4.pth en un seul exemplaire |

Les archives locales de référence sont dans backend/tmp. Les entrées doivent être décompressées. Le runner fournit uniquement les poids. Ne pas joindre en plus le bundle complet V7. Ne jamais monter le test AgroPilot. Internet inutile. Choisir un GPU et vérifier le quota.

## Lancer

Dans une session vierge, garder **SMOKE = False** puis lancer toutes les cellules. Le calcul complet utilise 15 247 photos de train et 3 267 de validation, trois graines et six familles. Pour un essai séparé, True limite chaque classe à trois photos par partition et les réseaux à une époque. Redémarrer dans une session vierge avant le lancement complet pour éviter tout mélange de sorties.

## Récupérer et interpréter

Conserver le notebook exécuté et tout le dossier privé /kaggle/working/etude-v8. Les tableaux de probabilités .npy suivent validation-index.csv en lignes et metadata.json → classes en colonnes. Les .pt contiennent les poids et l’époque retenue. Les .joblib nécessitent les descripteurs de la cellule 07 dans le même ordre. Ne charger que des fichiers de confiance.

| Question | Preuve à examiner |
| --- | --- |
| Les données sont-elles comparables ? | audit.json, index, empreintes et figures 03 et 07 |
| Quelle méthode gagne et de combien ? | runs.csv, comparaison.csv et figure 17, écart en points et dispersion |
| Quand le réseau commence-t-il à surapprendre ? | history.csv, figure 16 et époque du checkpoint |
| Quelles erreurs importent aux agriculteurs ? | classes.csv, segments.csv, predictions.csv, figures 18 et 20 |

## Résultats du notebook exécuté sur Kaggle

Le notebook a produit **18 essais sur six familles et trois graines** (42, 73 et 101). L’exécution a utilisé une Tesla T4 (14 Gio déclarés), quatre CPU, Python 3.13.16, PyTorch 2.11.0 et torchvision 0.26.0 avec CUDA 13.0. La version privée 1, enregistrée avec les sorties existantes, porte l’identifiant `381830899`. Les résultats ci-dessous proviennent des 3 267 images de validation de cette étude. Le test public figé a été réservé à la phase 4. [Sorties Kaggle de la version privée](https://www.kaggle.com/code/morelmintsa/fork-of-agropilot-phase-3-v8/output?scriptVersionId=381830899)

L’archive contient 74 fichiers référencés dans `integrite.json`. Leurs SHA‑256 concordent, comme ceux de la release, des deux manifestes et des poids initiaux. Les 18 F1 macro ont été recalculés à partir des probabilités et des étiquettes de l’index, avec concordance des scores enregistrés. Les neuf supports par classe, les maxima d’époque des six entraînements de réseaux et les 3 267 prédictions de MobileNet 42 ont été contrôlés sur ces mêmes sorties.

![Schéma du parcours de l'étude, de la lecture des manifestes à l'analyse des erreurs](figures/01-parcours.png)

### Données, nettoyage et prétraitement

L’audit a conservé les 15 247 images de train et les 3 267 images de validation. Le notebook a relevé zéro doublon exact par partition et zéro intersection entre partitions pour les identifiants, les empreintes d’images préparées, les empreintes des sources et les groupes de fuite. Les identifiants de parcelle, plante, feuille et session sont absents. Ces contrôles couvrent les liens connus.

![Effectifs des neuf classes du train en échelle logarithmique](figures/03-classes.png)

La mosaïque du manioc représente 1 974 / 3 267 = **60,42 %** de la validation. Le maïs représente 59 / 3 267 = **1,81 %**. L’exactitude du témoin majoritaire découle directement de ce déséquilibre.

Les modèles classiques utilisent onze descripteurs calculés sur des images de 96 × 96 pixels. Ils résument les canaux RGB, la lumière, le contraste, l’entropie, les contours et la proportion de vert. La régression logistique apprend sa standardisation sur le train. La carte montre notamment une corrélation de Pearson de **0,94** entre la moyenne du vert et la lumière, **0,89** entre la moyenne du rouge et la lumière, et **0,86** entre l’écart-type du vert et le contraste. Ces relations reflètent en partie la définition commune des variables. L’étude ne mesure pas leur contribution individuelle à la prédiction.

![Corrélations de Pearson des onze descripteurs d'image sur l'entraînement](figures/07-correlation.png)

Le CNN et MobileNetV3 Small prennent un tenseur RGB de dimensions 3 × 224 × 224, normalisé par les moyennes et écarts-types ImageNet. Le train applique retournement horizontal, transformation affine et variation de couleurs. Les deux réseaux utilisent AdamW à 0,0003, une entropie croisée pondérée par l’inverse de la racine des effectifs de classe, des lots de 64 et un maximum de six époques. Le CNN empile trois blocs convolutifs à 16, 32 et 64 canaux avant un pooling global et une tête à neuf sorties. MobileNet démarre avec des poids ImageNet. Le checkpoint de chaque graine correspond au maximum de F1 macro de validation.

### Comparaison des six familles

Le F1 d’une classe vaut 2 × TP / (2 × TP + FP + FN). Le F1 macro est la moyenne des neuf F1 de classe à poids égal. Le tableau donne les moyennes des trois graines et leur écart-type empirique en points. Les durées sont celles enregistrées pour les essais et les tailles sont celles des artefacts sérialisés.

| Famille | F1 macro 42 | F1 macro 73 | F1 macro 101 | Moyenne ± é.-t. | Écart au témoin | Exactitude moyenne | Durée moy. | Taille moy. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dummy majoritaire | 8,37 % | 8,37 % | 8,37 % | 8,37 ± 0,00 | 0,00 pt | 60,42 % | 0,02 s | < 0,01 Mio |
| Régression logistique | 18,97 % | 18,97 % | 18,97 % | 18,97 ± 0,00 | +10,60 pts | 61,83 % | 3,17 s | < 0,01 Mio |
| Forêt aléatoire | 22,50 % | 22,82 % | 23,13 % | 22,81 ± 0,31 | +14,44 pts | 63,03 % | 7,80 s | 17,44 Mio |
| XGBoost | 26,97 % | 26,97 % | 26,97 % | 26,97 ± 0,00 | +18,60 pts | 63,30 % | 1,97 s | 0,85 Mio |
| CNN | 45,97 % | 42,60 % | 41,48 % | 43,35 ± 2,33 | +34,98 pts | 66,29 % | 270,28 s | 0,10 Mio |
| **MobileNetV3 Small** | **76,36 %** | **75,04 %** | **72,92 %** | **74,77 ± 1,74** | **+66,40 pts** | **80,94 %** | **282,60 s** | **5,95 Mio** |

![F1 macro moyen et dispersion sur trois graines, par famille](figures/17-comparaison.png)

MobileNet devance le CNN de **31,42 points** de F1 macro moyen. Cette comparaison porte sur les systèmes entraînés tels quels et combine architecture, pré-entraînement et procédure d’optimisation. Les mesures de durée et de taille ne donnent pas la latence de l’API.

![Pertes de train et validation et F1 macro de validation des deux réseaux par graine](figures/16-apprentissage.png)

Pour MobileNet, les maxima se trouvent aux époques **5, 5 et 4** pour les graines 42, 73 et 101. Pour la graine 42, la perte de train baisse de 0,563 à 0,517 entre les époques 5 et 6 pendant que la perte de validation monte de 0,678 à 0,695. Le F1 macro passe de 76,36 % à 76,12 %. Cette divergence sur la dernière époque est compatible avec un début de surapprentissage sur cette graine. Pour le CNN 42, le F1 baisse de 45,97 % à 41,95 % sur le même intervalle alors que la perte de validation baisse légèrement. Les deux mesures éclairent des propriétés différentes.

### Erreurs du candidat MobileNet, graine 42

| Culture et classe | Train | Validation | Précision | Rappel | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Manioc · Bactériose | 762 | 163 | 62,81 % | 46,63 % | 53,52 % |
| Manioc · Striure brune | 1 529 | 327 | 73,63 % | 65,75 % | 69,47 % |
| Manioc · Marbrure verte | 1 670 | 358 | 67,36 % | 63,41 % | 65,32 % |
| Manioc · Sain | 1 802 | 386 | 60,70 % | 72,02 % | 65,88 % |
| Manioc · Mosaïque | 9 213 | 1 974 | 92,64 % | 93,77 % | 93,20 % |
| Maïs · Taches grises | 43 | 9 | 66,67 % | 88,89 % | 76,19 % |
| Maïs · Sain | 36 | 8 | 100,00 % | 100,00 % | 100,00 % |
| Maïs · Brûlure foliaire non spécifiée | 120 | 26 | 95,00 % | 73,08 % | 82,61 % |
| Maïs · Rouille non spécifiée | 72 | 16 | 71,43 % | 93,75 % | 81,08 % |

![Matrice de confusion sur la validation pour le checkpoint choisi, normalisée par classe réelle](figures/18-confusions.png)

Le checkpoint atteint **82,55 % d’exactitude** et **77,48 % de rappel macro**. La bactériose est reconnue sur **76 feuilles sur 163**. Parmi les **2 873 feuilles malades**, **180** sont prédites saines, soit **6,27 %**. Le total se décompose en 56 bactérioses, 44 mosaïques, 42 striures brunes et 38 marbrures vertes. Ces erreurs proviennent du lot manioc Kaggle, où le taux est de 180 / 2 821 = **6,38 %**. La confusion la plus fréquente entre maladies est la marbrure verte prédite comme mosaïque sur 65 images.

Les 51 feuilles malades de maïs viennent de PlantDoc et les huit feuilles saines de maïs viennent de TARI. Cette association est compatible avec un effet de source. La vérifier demande de comparer des classes et états représentés dans plusieurs sources. Le rappel de 100 % sur huit feuilles saines a un support limité.

### Portée des mesures

L’étude classe des systèmes sur la validation publique déjà utilisée pour choisir les époques et le candidat. Les graines n’estiment pas l’incertitude liée au choix des images, et les probabilités sont brutes. La phase 4 couvre le test public figé, les dégradations, le hors domaine et la calibration sur validation. Deux classes de maïs réservées au pré-entraînement restent sans évaluation indépendante. L’évaluation terrain relève de la V2 du produit.

Les six figures reproduites ici sont agrégées. Les planches 06, 11 et 20, le notebook exécuté contenant ces planches, les prédictions individuelles et les poids sont conservés localement dans le périmètre privé de l’étude.

### Checkpoint d’inférence

Le candidat `MobileNet-42.pt` est issu de l’époque 5. Son SHA‑256 est `33e13aee3c8d5ab6b86158a0017b7ddd73efaf28122e862d27e3792bce778d94`. Il est placé dans `backend/models/candidates/`, ignoré par Git. FastAPI le charge avec `ENABLE_MOBILENET_CANDIDATE=true` et affiche son état dans `GET /health`. La route d’évaluation locale `POST /internal/inference/candidate` reçoit les champs multipart `file` et `crop` avec l’en-tête interne `X-Internal-Token`. Elle renvoie le classement global et le classement par culture, avec les neuf probabilités brutes.

Sur 27 photos de validation authentifiées par empreinte, à raison de trois par classe, les tenseurs du service sont identiques à ceux du prétraitement du notebook. Les 27 classes gagnantes globales concordent avec les sorties Kaggle. L’écart absolu maximal sur les probabilités exposées par le service est de **0,00000277**. L’orientation, le rembourrage et l’aller-retour JPEG du chemin d’entrée brute ont également été vérifiés sur 15 originaux de manioc.

Les résultats sur le test figé, les dégradations et le rejet des non-feuilles figurent dans le [rapport d’évaluation de phase 4](phase-4.md).
