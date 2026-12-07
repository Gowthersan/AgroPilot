# AgroPilot — Audit backend et roadmap ML jusqu'à la production

Dec 2, 2026 · @Gauthier MINTSA

## Résumé

L'inférence ne produit aucun diagnostic réel : avec la configuration livrée, chaque photo passe par le modèle simulé (mock) et reçoit « Image non reconnue ». J'ai reproduit le comportement sur le code cloné, dans deux cas (configuration par défaut, puis `ENABLE_REAL_MODELS=true` sans fichiers modèles) : les deux donnent `selected_model = mock_plant_disease` et `status = unknown`.

**Trois causes racines**

1. `ENABLE_REAL_MODELS` vaut `false` par défaut, dans `config.py`, `.env.example`, le README et la CI. Les modèles réels ne sont donc jamais chargés.
2. Les poids ne sont ni dans le dépôt ni dans l'image : `.gitignore` et `.dockerignore` les excluent, et `app/models/models-ml/` ne contient qu'un `.gitkeep`. Le Dockerfile ne copie pas non plus `scripts/`, donc `verify_models.py` est inutilisable dans le conteneur.
3. Le repli mock est silencieux. Avec `ENABLE_MOCK_FALLBACK=true`, l'API répond 200 même quand aucun modèle n'a tourné, et le client ne voit qu'un diagnostic « inconnu ».

**Trois correctifs immédiats (moins d'une heure)**

1. Télécharger les poids : `pip install -r requirements-download.txt`, puis `python scripts/download_models_once.py`, puis `python scripts/verify_models.py --image feuille.jpg --crop manioc`.
2. Mettre `ENABLE_REAL_MODELS=true` et `ENABLE_MOCK_FALLBACK=false` hors tests. Le mock ne doit exister que dans la suite de tests.
3. Faire échouer le démarrage, ou répondre 503 sur `/health/ready`, si un modèle requis ne charge pas, au lieu de répondre 200 avec un diagnostic vide.

Limite de cet audit : les poids ne sont pas dans le dépôt, donc je n'ai pas pu exécuter les trois modèles réels. Le chargement et la justesse des prédictions restent à vérifier chez toi après le correctif 1 (points de risque listés en section 2).

## Audit du backend

Le découpage `routes → services → models/inference` est sain et l'observabilité est soignée. Les problèmes viennent du pipeline ML (rien n'est versionné, évalué ni déployé proprement) et de plusieurs choix de routage qui produisent des diagnostics faux.

| Gravité | Constat | Où | Correctif |
| --- | --- | --- | --- |
| Critique | Mock par défaut et silencieux : l'API répond 200 sans qu'aucun modèle ait tourné | `config.py`, `model_router.py` (`_mock_fallback`) | Mock réservé aux tests ; sinon 503 |
| Critique | Poids absents du build ; `scripts/` non copié dans l'image | `Dockerfile`, `.dockerignore`, `.gitignore` | Registre de modèles versionné (phase 5) |
| Critique | Repli hors domaine : `hf_resnet_plant_disease` est ajouté à tous les candidats. Manioc et riz tombent sur un ResNet PlantVillage sans classes pour eux, et le routeur garde un classement global d'autres cultures | `model_router.py` (`_supported_candidates`), `crop_conditioning.py` | Aucun repli hors domaine ; erreur `unsupported_crop` |
| Critique | Premier modèle sans erreur gagné, quelle que soit sa confiance ; pour le maïs le ResNet passe avant le ViT | `model_router.py` (`predict`) | Cascade pilotée par la confiance et un filtre « est-ce une feuille ? » |
| Critique | Photos des utilisateurs servies sans authentification sur `/uploads/{user_id}/{diagnosis_id}/image.jpg` | `main.py` (`StaticFiles`) | URLs signées ou route authentifiée |
| Élevée | Données d'entraînement inutilisables : le feedback écrase `top_prediction.display_name_fr` par du texte libre, l'export l'utilise comme étiquette, `image_path` est une URL, tout est chargé en mémoire | `feedback_service.py`, `diagnosis_service.py` (`export_training_data`) | Étiquette choisie dans une liste fermée ; prédiction d'origine conservée à part |
| Élevée | Aucune traçabilité : ni version, ni hash du modèle, ni seuils enregistrés avec le diagnostic | `models/diagnosis.py` | Champs `model_version`, `model_sha`, `preprocess_version` |
| Élevée | LLM sur le chemin critique : timeout 90 s, `max_tokens` 16384, température 1.0 | `llm_advisor_service.py`, `.env.example` | Conseils issus d'une base locale ; LLM optionnel, timeout 10 s, température ≤ 0,3 |
| Élevée | `torch` depuis PyPI sur Linux est livré en version CUDA par défaut, plus `tensorflow-cpu` dans la même image ; la CI installe tout pour des tests qui n'en ont pas besoin | `requirements.txt`, `api.yml` | Index CPU de PyTorch, fichiers de dépendances séparés |
| Élevée | Mongo facultatif : l'app démarre « dégradée » et échoue à la première requête ; un seul `/health` qui répond toujours 200 | `main.py`, `routes/health.py` | `MONGODB_REQUIRED=true`, routes `/health/live` et `/health/ready` |
| Élevée | Stockage S3 factice : `_upload_to_s3` renvoie l'URL locale sans rien envoyer | `storage_service.py` | Implémenter ou retirer l'option ; stockage objet (MinIO ou S3) |
| Élevée | Aucun test de bout en bout, aucune image de référence ; la CI force `ENABLE_REAL_MODELS=false`, le déploiement est un `echo`, un job fusionne automatiquement dans `main` | `tests/`, `.github/workflows/api.yml` | Jeu de test figé et seuils bloquants en CI (phase 4) |
| Moyenne | Alias trop larges : « patate douce » est routée comme « pomme de terre » (vérifié) | `crop_signal_catalog.py` (`_partial_signal`) | Correspondance exacte, sinon `unsupported_crop` |
| Moyenne | Artefacts ML rangés dans le package des documents Beanie (`app/models/models-ml`) ; chemins relatifs au dossier courant | `config.py` | Dossier `ml/` séparé, chemins absolus |
| Moyenne | Clé JWT par défaut acceptée partout, conteneur lancé en root, aucune limite de débit sur `/diagnosis/analyze` (CPU et LLM facturé) | `config.py`, `Dockerfile`, `routes/diagnosis.py` | Refuser la clé par défaut hors dev, utilisateur non-root, limite par utilisateur |
| Moyenne | Couverture produit : seuls le manioc et le maïs sont dans le périmètre local ; banane plantain, taro, igname ne sont couverts par aucun modèle | `supported_models.json` | Choisir 2 cultures cibles et collecter leurs données (phase 1) |

**À vérifier après le téléchargement des poids** (je n'ai pas pu les exécuter) :

- L'appel `self.model(tensor, training=False)` sur le SavedModel CropNet dépend de sa signature ; contrôle avec `saved_model_cli show --dir <dossier> --all`, sinon passer par `signatures['serving_default']`.
- Les 6 étiquettes CropNet sont codées en dur dans `cropnet_cassava.py` ; compare leur ordre au labelmap fourni avec le modèle.
- Plage d'entrée attendue par CropNet (code actuel : 224×224, valeurs entre 0 et 1).
- `transformers` détecte TensorFlow s'il est installé et l'importe ; fixer `USE_TF=0` dans le conteneur pour les modèles Hugging Face.

## Roadmap ML : de la collecte à la production

Huit phases, chacune fermée par un critère de sortie. On ne passe à la suivante que si le critère est tenu. Les seuils chiffrés sont des propositions de départ, à fixer avec un agronome.

| Phase | Ce qu'on fait | Critère de sortie |
| --- | --- | --- |
| 0. Cadrage | Choisir 2 cultures cibles (par exemple manioc et banane plantain) et la décision que le diagnostic doit éclairer. Lister les classes (maladie, sain, « autre / pas une feuille »). Fixer la métrique : un faux « sain » coûte plus cher qu'une fausse alerte, donc le rappel des maladies prime sur la précision globale. | Une page : cultures, classes, métrique, seuils d'acceptation signés |
| 1. Collecte | Partir de données publiques (jeu Cassava Leaf Disease de Kaggle, PlantDoc, PlantVillage pour le pré-entraînement seulement). Collecter sur le terrain via l'app, avec consentement, un protocole photo (feuille au centre, lumière naturelle, 3 angles) et des métadonnées : culture, date, lieu, appareil, parcelle. Faire étiqueter par un technicien agricole, jamais par le modèle. | Chaque image a une étiquette validée, un identifiant de parcelle et une licence ou un consentement |
| 2. Qualité et découpage | Dédoublonner (hash perceptuel), retirer les images floues ou hors sujet, ajouter la classe « hors domaine ». Découper train, validation et test par parcelle ou par session, jamais image par image, sinon le test est contaminé. Versionner le jeu de données. | Test terrain figé et jamais utilisé pour entraîner ; rapport de répartition par classe |
| 3. Entraînement | Baseline = fine-tuning d'un modèle léger pré-entraîné (EfficientNet, MobileNetV3 ou ConvNeXt-Tiny). Augmentations réalistes (lumière, fond, flou, rotation). Configuration en fichier, graines fixées, chaque essai tracé. GPU gratuit sur Kaggle ou Colab suffit pour un MVP. | Essai reproductible : mêmes données, même code, même résultat |
| 4. Évaluation | Rappel et F1 par classe, matrice de confusion, calibration de la confiance (température), seuil de rejet « inconnu » réglé sur le jeu hors domaine, test sur photos de terrain dégradées. Comparer au modèle actuellement en production. | Proposition : rappel des maladies ≥ 85 % et rejet des non-feuilles ≥ 95 % sur le test terrain, sinon pas de promotion |
| 5. Packaging et registre | Exporter en ONNX (un seul runtime CPU au lieu de torch + TensorFlow). Stocker chaque modèle avec un manifeste : version, sha256, étiquettes, prétraitement, seuils, métriques, jeu de données d'origine, fiche modèle. | Le backend charge un modèle uniquement par version et vérifie le sha256 au démarrage |
| 6. Déploiement | Image Docker multi-étapes non-root, `docker compose` sur un VPS derrière un reverse proxy (Nginx ou Caddy) avec HTTPS. CI GitHub Actions : tests, évaluation sur le jeu figé, construction, publication, déploiement en préproduction puis en production, retour arrière en une commande. | Une fusion sur `main` déploie en préproduction sans action manuelle ; la production se promeut d'un clic |
| 7. Exploitation et boucle de retour | Métriques (latence, taux de « inconnu », distribution des confiances, erreurs par modèle), alertes, revue humaine d'un échantillon de diagnostics, détection de dérive. Les corrections validées par les techniciens alimentent la phase 1. | Un tableau de bord lu chaque semaine ; un réentraînement planifié tous les 1 à 3 mois selon le volume de corrections |

## Stack minimale pour un MVP solide

Tout est open source et tient sur un seul VPS. Chaque outil a une raison dans la roadmap ; ne rien ajouter avant d'en avoir le besoin.

| Besoin | Outil du MVP | Quand passer à plus gros |
| --- | --- | --- |
| Versionner les données | DVC avec stockage objet (MinIO sur le VPS, ou un bucket S3 / R2) | Quand plusieurs personnes étiquettent en parallèle |
| Étiqueter | Label Studio auto-hébergé | CVAT si vous passez à la segmentation |
| Entraîner | PyTorch + `timm`, GPU gratuit Kaggle ou Colab, configuration en YAML | GPU loué à l'heure au-delà de quelques heures d'entraînement par semaine |
| Suivre les essais | MLflow auto-hébergé (paramètres, métriques, artefacts) | Weights & Biases si l'équipe grandit |
| Évaluer | Script `evaluate.py` (scikit-learn) lancé par `pytest` sur le jeu de test figé | Evidently pour les rapports de dérive |
| Exporter et stocker les modèles | ONNX + `onnxruntime` (CPU) ; `manifest.json` par version ; registre = MLflow Model Registry ou dossier versionné avec sha256 | BentoML ou KServe quand il y a plusieurs modèles en concurrence |
| Servir | FastAPI actuel + `onnxruntime`, modèles chargés une fois au démarrage | Worker séparé avec file (Redis + RQ ou Celery) si l'inférence bloque l'API |
| Intégration et déploiement continus | GitHub Actions, `ruff`, `mypy`, `pytest`, images publiées sur GHCR | Environnements avec approbation manuelle avant production |
| Hébergement | Docker Compose sur un VPS, Nginx ou Caddy, HTTPS automatique | Kubernetes seulement si plusieurs services et plusieurs machines |
| Observabilité | Logs JSON déjà en place, `prometheus-fastapi-instrumentator`, Grafana, Sentry | Alertes Alertmanager, tableaux de bord par culture |
| Données applicatives | MongoDB actuel avec sauvegarde `mongodump` quotidienne et index sur `user_id`, `created_at` | Réplication quand le service devient critique |
| Zones sans réseau | Hors périmètre du MVP | ONNX Runtime Mobile ou TFLite dans l'app, si le terrain l'exige |

## Architecture cible et améliorations

Garder FastAPI et MongoDB, mais séparer trois choses aujourd'hui mélangées : l'application, le runtime d'inférence, et le cycle de vie des modèles. Un modèle devient un artefact versionné, chargé uniquement à partir de son manifeste.

&#91;embedded content: architecture cible · production et chaîne ML\]

Le registre est la seule porte d'entrée des modèles : la chaîne ML publie une version après l'évaluation bloquante, et le pipeline d'inférence la charge en vérifiant son sha256. Les avis validés des producteurs repartent dans les données.

**Arborescence proposée**

```text
agropilot/
├─ backend/app/            # API : auth, crops, diagnosis, feedback
│  ├─ api/  services/  schemas/  core/
│  └─ inference/           # runtime ONNX uniquement
│     ├─ registry.py       # lit manifest.json, vérifie le sha256
│     ├─ preprocess.py     # prétraitement partagé avec ml/
│     ├─ gate.py           # « feuille ou non ? » + seuil inconnu
│     └─ predictor.py
├─ ml/                     # tout ce qui précède la production
│  ├─ configs/  train.py  evaluate.py  export_onnx.py
│  └─ reports/
├─ models/                 # artefacts versionnés, hors Git (DVC / bucket)
│  └─ cassava/1.2.0/  model.onnx  manifest.json
└─ deploy/                 # compose staging et prod, nginx, grafana
```

**Dix améliorations, par ordre de priorité**

1. **Un seul runtime d'inférence.** Convertir les trois modèles en ONNX une fois et retirer `torch`, `tensorflow-cpu` et `transformers` de l'image : démarrage plus rapide, moins de conflits de versions, image plus légère.
2. **Un prétraitement unique.** La même fonction, avec un numéro de version, sert à l'entraînement, à l'évaluation et au service ; c'est la première cause d'écart entre les scores de laboratoire et la production.
3. **Un pipeline de décision explicite** : contrôle de qualité de l'image (flou, taille) → filtre « feuille ? » → modèle de la culture → calibration → seuil → diagnostic ou `unknown`. Chaque étape renvoie un statut typé ; le mock disparaît du code applicatif.
4. **Erreurs et santé typées.** `/health/live` et `/health/ready`, codes `unsupported_crop`, `low_quality_image`, `model_unavailable`, et une route `/models` qui donne la version active.
5. **Traçabilité complète.** Chaque diagnostic enregistre `model_version`, `model_sha`, `preprocess_version`, seuils et probabilités brutes.
6. **Boucle de retour exploitable.** Le feedback fixe `label_final` dans une liste fermée de classes et un champ `consent_training` ; une collection `dataset_candidates` alimente la phase 1. L'export lit ces champs, pas du texte libre.
7. **Conseils sans dépendance au LLM.** Les décisions viennent de `recommendations_fr.json` (validé par un agronome) ; le LLM ne fait que reformuler, hors chemin critique, avec un timeout court et un cache par couple (culture, classe).
8. **Images privées.** Bucket objet non public et URL signées à durée limitée ; suppression du montage public `/uploads`.
9. **Protection de la capacité.** Sémaphore sur l'inférence (au plus un appel par cœur), limitation de débit par utilisateur, taille d'image redimensionnée avant le modèle.
10. **Configuration qui refuse les états dangereux.** Au démarrage : clé JWT par défaut interdite hors développement, mock interdit hors test, modèle requis absent = arrêt.

## Plan d'exécution sur 90 jours

L'ordre compte : réparer l'inférence en une semaine, fiabiliser le backend, puis construire les données et le modèle propres. Entraîner avant d'avoir un jeu de test figé et une CI qui l'utilise ne produit que des chiffres non vérifiables.

| Période | Objectifs | Preuve que c'est fait |  |
| --- | --- | --- | --- |
| Jours 1 à 7 : réparer | Télécharger les poids et lancer `verify_models.py` ; `ENABLE_REAL_MODELS=true`, mock désactivé ; 503 si un modèle manque ; supprimer le repli ResNet hors domaine et renvoyer `unsupported_crop` ; fermer `/uploads` public | 10 photos réelles de manioc et de maïs diagnostiquées sans passer par le mock, visibles dans les logs `model.inference.completed` |  |
| Jours 8 à 30 : fiabiliser | Dépendances séparées API et ML, index CPU de PyTorch ; manifeste de modèle et champs de traçabilité dans `Diagnosis` ; `/health/live` et `/health/ready` ; tests de bout en bout et 50 à 100 images de référence figées ; CI avec évaluation ; préproduction sur le VPS ; feedback à liste fermée et consentement | Pull request bloquée si l'évaluation baisse sous le seuil ; déploiement automatique en préproduction |  |
| Jours 31 à 60 : données et modèle | Cadrage des 2 cultures cibles ; protocole photo ; Label Studio ; collecte terrain avec un technicien ; dédoublonnage et découpage par parcelle ; DVC ; fine-tuning de référence suivi dans MLflow ; comparaison au modèle actuel | Rapport d'évaluation sur le test terrain figé, une ligne par classe |  |
| Jours 61 à 90 : production | Export ONNX et runtime unique ; filtre « feuille ? », calibration, seuil « inconnu » ; Prometheus, Grafana, Sentry, sauvegardes ; version 1.0 en production avec retour arrière testé ; premier cycle feedback → réentraînement planifié | Tableau de bord avec taux de « inconnu » et latence p95 ; retour arrière chronométré |  |

**Un MVP est solide quand ces huit cases sont cochées**

- [ ] Aucune réponse de production ne vient d'un mock
- [ ] Chaque diagnostic est rattaché à une version de modèle et à son sha256
- [ ] Le rappel des maladies atteint le seuil fixé sur le test terrain figé
- [ ] Les images hors domaine sont rejetées au-dessus du seuil fixé
- [ ] Le déploiement et le retour arrière se font en une commande, testés
- [ ] Les images sont privées, la clé JWT n'est pas celle par défaut, le débit est limité
- [ ] Un tableau de bord montre le taux de « inconnu » et la latence p95
- [ ] Le feedback utilise une liste fermée de classes et un consentement explicite
