# AgroPilot — Checklist backend et ML jusqu’à la production

Source : [audit du 2 décembre 2026](<../backend/AgroPilot — Audit backend et roadmap ML jusqu'à la production.md>). L’audit comporte huit phases, numérotées de 0 à 7. Les correctifs urgents figurent en phase 0 et les autres sont répartis selon leurs dépendances. Le calendrier indicatif de 90 jours commence à la reprise du backend. Les constats sont à vérifier sur le code actuel. Les outils et seuils proposés restent à valider.

**Cadrage actualisé le 3 décembre 2026 par le porteur du projet :** la collecte de données terrain et leur évaluation indépendante sont reportées à la **V2 du produit**. Le MVP utilise les sources publiques, leur découpage vérifié et un test public figé. L'absence de collecte terrain ne bloque plus les phases du MVP. Ce report n'apporte aucune preuve de fiabilité sur le terrain et ne clôture pas les travaux techniques encore ouverts. La V2 du produit est distincte de la version de dataset déjà nommée `agropilot-unified/v2`. Les mentions terrain des preuves historiques des phases 0 et 1 décrivent le cadrage antérieur ; les critères actuels ci-dessous prévalent.

## Phase 0 — Cadrage et correctifs urgents

- [x] Revalider les constats sur la branche actuelle, les routes, les poids, le stockage et les arguments de `verify_models.py`.
- [x] Cadrage provisoire accepté par le porteur du projet après revue documentaire. Le manioc et le maïs sont retenus. La couverture des classes et les objectifs de rappel et de rejet restent à confirmer sur les données terrain aux phases 1 à 4.
- [x] Vérifier le script de téléchargement, réutiliser les poids déjà présents et tester les trois modèles réels. Vérifier leur disponibilité et celle des outils de diagnostic dans le conteneur.
- [x] Contrôler signature SavedModel CropNet, labelmap, ordre des classes et plage d’entrée, notamment 224 × 224 et normalisation. Utiliser `serving_default` si nécessaire.
- [x] Activer les modèles réels, réserver le mock aux tests et retourner 503 si un modèle requis manque. Tester poids absents ou corrompus.
- [x] Supprimer le routage hors domaine, rejeter les cultures non prises en charge avec `unsupported_crop` et corriger les alias ambigus, notamment patate douce et pomme de terre. Tester le riz, le manioc et les classements d’autres cultures.
- [x] Protéger les photos, supprimer l’exposition publique `/uploads` et tester l’isolation entre utilisateurs et les accès authentifiés ou signés.
- [x] Refuser la clé JWT par défaut hors développement et limiter le débit des analyses. L’API active a remplacé les JWT par des sessions opaques.
- [x] **Sortie** — Cadrage provisoire accepté par le porteur du projet et premiers contrôles sur 10 photos publiques de manioc et maïs. Les modèles, les rejets hors domaine et l’indisponibilité ont été vérifiés. Les résultats et leurs limites figurent dans le cadrage. La justesse et les seuils exigent l’évaluation de la phase 4.

[Cadrage et preuves de la phase 0](cadrage-phase-0-backend-ml.md)

## Phase 1 — Collecte et données applicatives

[Protocole terrain, revue des sources et état du backend](collecte-phase-1-backend-ml.md)

- [x] Définir le protocole terrain. Pour l’amorçage MVP demandé, utiliser les images publiques sous licence et conserver les annotations des auteurs, la provenance et les métadonnées disponibles. Les parcelles inconnues et la revue AgroPilot restent explicitement absentes des manifestes.
- [x] Examiner licences et adéquation de Cassava Leaf Disease, PlantDoc et PlantVillage. Réserver PlantVillage au pré-entraînement. Évaluer Label Studio sur sa documentation et retenir les routes existantes de revue pour les photos applicatives. Importer un lot Mendeley/TARI avec licences explicites et manifestes contrôlés.
- [x] Conserver la prédiction et les probabilités originales. Enregistrer séparément `label_final` issu d’une liste fermée et `consent_training`. Préparer les candidats au jeu de données. Vérifié sur Neon avec une inférence réelle et un retrait de consentement.
- [x] Corriger les références aux images exportées et exporter par lots. Vérifier l’envoi S3, la lecture autorisée et la suppression. Vérifié avec le bucket privé configuré, une URL signée et une lecture refusée après suppression.
- [x] Remplacer MongoDB et Beanie dans l’API active par PostgreSQL/Neon. Schéma Prisma, migrations versionnées, contraintes, relations et parcours transactionnels vérifiés. La reprise éventuelle des données historiques est suivie ci-dessous.
- [x] Inventorier les données existantes et vérifier les relations. Aucun enregistrement historique à transférer ni MongoDB configuré ou local identifié dans le périmètre accessible. Les usages, variables et dépendances actifs MongoDB ont été retirés. Le retrait de ressources distantes non identifiées ne fait pas partie des opérations réalisées.
- [x] Adapter santé, tests, CI, documentation et sauvegardes à PostgreSQL/Neon. Restauration réelle du schéma applicatif courant et volumes vérifiés sur PostgreSQL isolé. Parcours neuf, objets privés et retrait du consentement vérifiés par l’intégration réelle. CI adaptée localement, exécution GitHub à effectuer lors du prochain push autorisé.
- [x] **Sortie MVP** — Lot public d’amorçage sous licence, annotations source et empreintes conservées. Pipeline applicatif de consentement, revue, export et PostgreSQL/Neon vérifié avec restauration. Le porteur du projet a demandé ce périmètre public avant collecte terrain. Les parcelles inconnues et les étiquettes non revues par AgroPilot sont consignées. Le test terrain et la couverture des maladies restent à établir aux phases 2 à 4.

## Phase 2 — Qualité et découpage

**Clôturée le 7 décembre 2026 sur décision explicite du porteur**, pour passer à l’entraînement avec `backend/datasets/agropilot-unified/v8`. La décision accepte les limites documentées ci-dessous ; elle ne constitue pas une revue visuelle exhaustive ni une validation terrain. Le fichier `report.json` du corpus demeure historique et indique `phase_2_complete: false`.

Avancement du 6 décembre 2026 : release locale `v3` vérifiée avec 18 images hors domaine Commons supplémentaires, droits documentés et test public v2 conservé. Le corpus hors domaine comporte 13 images de validation et 15 de test. La revue exploratoire de 100 images sélectionnées a signalé huit cas à approfondir. La revue visuelle exhaustive d'utilisabilité reste ouverte, ainsi que la sortie de phase ; voir [le suivi détaillé](dataset-unifie-phase-2.md).

[Corpus unifié maïs/manioc v1, vérifications et limites](dataset-unifie-phase-2.md)

Avancement du 3 décembre 2026 : découpage **public de développement** disponible en version de dataset `v2`, avec graine fixe, groupes conservés et test public figé. Le porteur du projet confirme ne pas avoir de photos terrain regroupées et reporte leur collecte à la V2 du produit. Le critère de sortie MVP porte désormais sur le corpus public ; la revue d'utilisabilité et le complément hors domaine restent ouverts.

- [x] Scanner intégralement les 25 677 images principales v1 et recalculer les mesures sur les 25 687 images v2 concernées, hors domaine inclus. Intégrité, décodage, dimensions, contraste et seuil conservateur de netteté vérifiés ; aucune exclusion technique automatique déclenchée. La revue visuelle exhaustive de l'utilisabilité reste à compléter.
- [x] Examiner les 44 paires dHash/DCT avec revue indépendante, exclure 18 doublons visuels et quatre nouvelles images en conflit, conserver les cas incertains dans un même groupe, et importer dix photos réelles non-feuilles avec provenance et droits documentés. Lot hors domaine d'amorçage à compléter.
- [x] Produire et vérifier les partitions publiques : 15 255 entraînement, 3 268 validation, 3 291 test, 3 841 pré-entraînement, 5 validation hors domaine et 5 test hors domaine. Reproductibilité contrôlée sur les données réelles après mélange de l'ordre d'entrée. Deux classes maïs restent seulement en pré-entraînement, sans validation/test indépendants.

- [x] Nettoyage et dédoublonnage réalisés sur les cas détectés, avec 28 images hors domaine. Clôture acceptée par le porteur le 7 décembre 2026 malgré une revue visuelle partielle ; les cas restants ne sont pas déclarés validés.
- [x] Séparer entraînement, validation et test publics selon les groupes connus et les liens de duplication. Figer le test public à l'écart de l'entraînement et du réglage des seuils. Parcelles et sessions inconnues non inventées ; leur collecte et le test terrain sont reportés à la V2 du produit.
- [x] Versionner les données et publier leur répartition par classe. Évaluer DVC et un stockage objet privé. Releases locales v1/v2, empreintes, distribution CSV et test public figé disponibles ; [évaluation documentaire et décision locale](phase-2-versionnement-stockage.md). DVC n'est pas installé et aucun dépôt ML distant n'est provisionné ou testé.
- [x] **Sortie MVP acceptée par décision du porteur** — Dataset local `backend/datasets/agropilot-unified/v8` retenu pour préparer l’entraînement. Nettoyage documenté et test public versionné ; revue visuelle partielle, droits de redistribution Cassava non confirmés, deux classes maïs sans évaluation indépendante et validation terrain reportée à la V2 du produit. Ces limites restent ouvertes et ne sont pas validées par la clôture.

## Phase 3 — Entraînement

- [x] Entraîner une baseline légère parmi EfficientNet, MobileNetV3 ou ConvNeXt-Tiny avec des augmentations réalistes. Premier essai V7 sur Tesla T4 avec MobileNetV3 Small initialisé sur ImageNet, 15 249 images d’entraînement et 3 267 de validation. F1 macro moyen de 74,91 % contre 8,37 % pour la classe majoritaire.
- [x] Fixer les graines, configurer les essais en fichier et tracer paramètres, données, code et métriques dans MLflow ou l’outil retenu. Graines 42, 73 et 101 pour les deux essais, configurations [V7](../backend/scripts/training/run-config.json) et [V8](../backend/scripts/training/run-config-v8.json), empreintes des releases et du code, métriques par classe et versions logicielles dans les archives privées. L’intégrité des deux archives locales a été vérifiée et les six poids ont été rechargés.
- [x] Partager et versionner le prétraitement entre entraînement, évaluation et service. L’adaptateur FastAPI et l’entraînement local utilisent [`classifier.py`](../backend/scripts/training/classifier.py). Les tenseurs concordent exactement avec le notebook sur 27 images de validation et 15 originaux de manioc pour le chemin brut. Les 27 meilleurs scores globaux pointent vers les mêmes classes que Kaggle, avec un écart absolu maximal de 0,00000277 sur les probabilités du service. Le vrai checkpoint est chargé par FastAPI en mode candidat explicite et vérifié par SHA‑256.
- [x] **Sortie** — Étude reproductible et comparaison préparée. Le [comparateur de corpus](../backend/scripts/compare_corpus.py) et les [correspondances de classes](../backend/scripts/comparison_classes.json) ont été vérifiés sur quatre cas de validation manioc avec CropNet et deux cas maïs avec ResNet et ViT. Chaque comparaison utilise le même sous-ensemble d’images. Les classes réelles sans équivalent sont dénombrées et les prédictions hors correspondance comptent comme erreurs. La mesure sur le test public figé relève de la phase 4.

L’essai V8 a repris le protocole V7 sur 15 247 images d’entraînement et les mêmes 3 267 images de validation. Le F1 macro moyen atteint 76,42 %, soit +1,51 point, et la meilleure graine V8 (42) atteint 78,82 %. Les trois poids ont été téléchargés et rechargés localement depuis la [sortie Kaggle privée V8](https://www.kaggle.com/code/morelmintsa/agropilot-phase-3-v8/output?scriptVersionId=381777398). Le rappel moyen de la bactériose du manioc atteint 56,24 % en validation V8. Deux classes maïs restent réservées au pré-entraînement.

L’[étude comparative V8](../docs/etude-ml/README.md) évalue six familles sur les trois mêmes graines avec son propre protocole. Les 18 F1 macro ont été recalculés et concordent avec Kaggle. Le candidat de cette étude est `MobileNet-42.pt`, époque 5, à 76,36 % de F1 macro de validation. Les deux résultats V8 sont rattachés à leurs protocoles et artefacts respectifs.

## Phase 4 — Évaluation

**Clôturée le 12 décembre 2026 sur décision du porteur du projet.** Le MVP retient l’aide à l’observation du manioc et du maïs. MobileNet V8 reste un candidat interne.

[Rapport d’évaluation publique V8](../docs/etude-ml/phase-4.md)

- [x] Mesurer rappel et F1 par classe couverte, matrice de confusion et rejet hors domaine sur le corpus public. Évaluation sur 3 287 feuilles authentifiées par empreinte et 15 non-feuilles, avec flou et compression JPEG sur les mêmes feuilles. Comparaison sur les classes communes avec CropNet (2 847 feuilles), ResNet et ViT (20 feuilles). Les classes sans test indépendant sont signalées dans le rapport.
- [x] Calibrer les scores et régler les seuils sur la validation publique, puis mesurer sur le test public figé. La règle à seuil unique compatible avec 13/13 rejets en validation détecte au mieux 55,48 % des feuilles malades de validation. Sur le test, elle rejette 15/15 non-feuilles et détecte 1 588/2 893 feuilles malades (54,89 %). L’acceptation agronomique et l’atteinte des objectifs relèvent du critère de sortie.
- [x] Figer et vérifier un lot de référence de 54 images de validation. Les 54 requêtes HTTP ont réussi en local avec le vrai candidat. La fusion automatique vers `main` a été retirée du workflow. Le contrôle bloquant distant est reporté au prérequis de promotion ci-dessous.
- [x] Tester qualité, flou, dimensions et redimensionnement, ainsi que les erreurs `low_quality_image` et `model_unavailable`. Les tests couvrent les dimensions du JPEG de travail, l’entrée RGB redimensionnée du modèle, la dégradation par flou, le rejet des images trop petites ou uniformes et l’indisponibilité modèle. L’API NestJS transmet les deux codes.
- [x] Vérifier les classes, les annotations publiques et les décisions proposées. Décision MVP documentée : observation des feuilles de manioc et de maïs, reprise de photo et suivi, sans état de santé ni maladie attribués par le modèle. La revue agronomique et la validation terrain restent en V2. L’application du périmètre dans les parcours utilisateur reste à réaliser.
- [x] **Sortie — Évaluation terminée, promotion refusée.** Rapport par classe disponible. Le seuil expérimental détecte 54,89 % des feuilles malades contre un objectif provisoire de 85 %. La clôture acte la décision de limiter le MVP à l’aide à l’observation.

## Phase 5 — Packaging et registre

**Clôturée le 12 décembre 2026.** [Fiches des modèles et rapport de vérification](../docs/etude-ml/phase-5.md)

- [x] Versionner CropNet, ResNet, ViT et les deux formats du candidat MobileNet dans le registre. Manifeste, SHA-256, classes, prétraitement, seuils, métriques et provenance disponibles. Le chargement refuse un artefact dont l’empreinte diverge.
- [x] Associer la version, le hash, le prétraitement, les seuils et les scores à chaque inférence réelle. Vérifier leur transmission à `model_raw_output` dans l’API NestJS et exposer la version chargée via `GET /models` protégé par le jeton interne.
- [x] Stocker les artefacts sous `backend/models/` hors du paquet applicatif et du build Docker. Résoudre les chemins depuis la racine du backend et accepter les emplacements historiques compatibles.
- [x] Exporter MobileNet V8 en ONNX et vérifier sa parité sur 67 images. ONNX Runtime CPU charge le candidat au démarrage sans PyTorch ni TensorFlow. Les adaptateurs historiques conservent leurs runtimes jusqu’à leur propre conversion vérifiée.
- [x] Vérifier `USE_TF=0` pour Hugging Face et les distributions CPU de PyTorch et torchvision. Séparer les dépendances API, ML, export et tests.
- [x] **Sortie** — MobileNet ONNX chargé depuis son manifeste, SHA-256 vérifié, parité démontrée et 54 requêtes de référence réussies dans un environnement ONNX minimal. Candidat interne soumis à la décision de non-promotion de phase 4.

## Phase 6 — Déploiement

[Procédure de répétition locale et de reprise VPS](../docs/etude-ml/phase-6.md)

- [ ] Avant toute promotion d’un modèle, rendre le contrôle du lot de référence réel obligatoire en CI. Donner au job un accès autorisé aux images et poids privés et vérifier le contrôle requis sur la branche cible.
  - Le workflow `model-reference.yml` définit le contrôle réel. La configuration de l’environnement protégé, de l’artefact privé et du statut obligatoire sur la branche cible reste à vérifier sur GitHub.
- [ ] Distinguer `/health/live` et `/health/ready`. Vérifier la disponibilité des modèles et de PostgreSQL/Neon requis.
  - Le 14 décembre, les sondes NestJS, gateway et inférence ont passé les contrôles locaux, avec les trois modèles historiques chargés dans le service d’inférence et PostgreSQL simulé côté NestJS. Les deux migrations Prisma ont également été appliquées sur PostgreSQL 16 en conteneur isolé. Les sondes sur la pile Compose complète restent à vérifier.
  - Le workflow Compose vérifie maintenant une panne PostgreSQL puis une panne d’inférence. Il exige `live=200`, `ready=503` et le retour à `ready=200` après redémarrage. Le passage sur GitHub reste à vérifier.
- [ ] Construire une image multi-étapes non-root. Évaluer Docker Compose sur VPS, reverse proxy Nginx ou Caddy, HTTPS et GHCR selon l’infrastructure retenue.
  - Images d’exécution et outillage de test séparés. Compose dispose d’une surcharge locale avec PostgreSQL et stockage S3 dédiés. La validation VPS, HTTPS et le choix du registre restent ouverts.
- [ ] Remplacer le déploiement CI simulé. Exécuter lint, typage, tests et évaluation bloquante, avec ruff, mypy et pytest si retenus. Publier une image versionnée et déployer automatiquement en préproduction après fusion.
  - `actionlint` passe sur les deux workflows. Le workflow API prépare le test d’intégration de la pile et la préproduction après fusion sur `main` si son environnement a été configuré et activé. Les images sont taguées par version lors du déploiement sur le VPS. Publication dans un registre et exécution distante encore ouvertes.
- [ ] Préparer la promotion explicite en production et tester déploiement et retour arrière en une commande. Configurer sauvegardes quotidiennes PostgreSQL/Neon et tester leur restauration.
  - [x] Sauvegarde et restauration locales sur PostgreSQL 16. Deux observations fictives, manioc et maïs, ont été restaurées. Les nombres de lignes et les empreintes concordent sur les cinq tables applicatives. La sauvegarde seule a aussi réussi.
  - [x] Retour arrière répété avec une seule image Alpine. Une version volontairement indisponible a déclenché la reprise automatique en 19 s. Le retour manuel a pris 10 s. Le test Windows utilise un substitut de `flock` pour cette séquence sans concurrence. La vérification avec le verrou Linux reste au workflow CI.
  - Déploiement, retour arrière sous charge et planification quotidienne Neon restent à vérifier sur la cible.
- [ ] Intégrer contrôle qualité, filtre feuille, calibration et rejet `unknown`. Remplacer le choix du premier modèle sans erreur par une décision fondée sur la confiance calibrée et vérifier la priorité ResNet/ViT pour le maïs.
  - Contrôle de dimensions et d’uniformité déjà actif. Le test chronométré a sélectionné CropNet pour le manioc et ResNet pour le maïs. Le filtre feuille et le routage calibré restent du travail de recherche. La phase 4 maintient MobileNet V8 en candidat interne.
- [ ] Mesurer la capacité avant de fixer la concurrence d’inférence. Constituer des conseils locaux validés par un agronome. Limiter le LLM à une reformulation optionnelle avec cache par culture/classe, timeout proposé de 10 secondes, température au plus 0,3 et budget de sortie adapté.
  - [x] Mesurer l’inférence locale à chaud sur les modèles réels et quatre photos de validation. La latence médiane est passée de 467 ms à une requête simultanée à 827 ms à deux. La limite serveur attend une mesure sur la cible. La revue agronomique et la reformulation sur un catalogue validé restent ouvertes.
- [ ] **Sortie** — Préproduction automatique vérifiée, promotion explicite prête, sauvegarde restaurée et retour arrière chronométré.

## Phase 7 — Exploitation et boucle de retour

- [ ] Suivre latence p95, taux de `unknown`, distribution des confiances, erreurs par modèle et dérive. Configurer alertes et évaluer Prometheus, Grafana et Sentry avec les logs JSON.
- [ ] Organiser une lecture hebdomadaire du tableau de bord et une revue humaine des diagnostics. Réinjecter les corrections validées et consenties dans la collecte.
- [ ] Planifier un réentraînement tous les un à trois mois selon le volume de corrections.
- [ ] Documenter les conditions d’évolution vers annotation parallèle, segmentation, GPU supplémentaire, workers et file, registre avancé, réplication ou inférence mobile hors ligne.
- [ ] **Sortie** — Tableau de bord consulté, revue humaine et cycle de réentraînement planifiés.

## Validation finale du MVP

- [ ] Chaque réponse de production provient d’une inférence réelle ou d’un échec explicite.
- [ ] Chaque diagnostic conserve la version et le SHA-256 du modèle.
- [ ] Le parcours d’observation manioc et maïs applique le périmètre décidé en phase 4. Les sorties diagnostiques et les recommandations d’intervention du modèle restent internes. Toute activation d’un diagnostic automatique exige des seuils validés sur une évaluation indépendante.
- [ ] Déploiement et retour arrière sont reproductibles et testés.
- [ ] Photos privées, clé JWT sûre et limitation de débit sont vérifiés.
- [ ] Tableau de bord avec taux d’inconnu et latence p95 disponible.
- [ ] Corrections à liste fermée et consentement explicite opérationnels.

## V2 du produit — collecte et validation terrain reportées

- [ ] Collecter des photos locales de manioc et de maïs avec consentement, provenance, parcelle, plante et session lorsque disponibles, conformément au protocole terrain existant.
- [ ] Faire annoter ou revoir les images par les personnes compétentes ; compléter les classes insuffisamment couvertes et les cas hors domaine agricoles.
- [ ] Séparer les groupes réels de collecte entre entraînement, validation et test ; figer un test terrain indépendant de l'apprentissage et du réglage des seuils.
- [ ] Mesurer la généralisation locale, les dégradations et le rejet hors domaine ; confirmer avec un agronome les seuils et la portée des décisions proposées avant toute revendication de validation terrain.
- [ ] Publier une nouvelle version du corpus et ses preuves sans modifier les releases publiques déjà figées. Ne pas confondre cette V2 produit avec le nom technique du dataset `v2` existant.

