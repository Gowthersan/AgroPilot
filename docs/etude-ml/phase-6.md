# Phase 6 · Déploiement et conservation des observations

## Vérifications sur le poste local

Utiliser un seul essai Docker à la fois. Vérifier d’abord les conteneurs, les images compatibles et l’espace Docker. Réutiliser une image compatible si elle est déjà disponible. Pour un nouveau test, démarrer uniquement la dépendance à vérifier, collecter le résultat, puis supprimer son conteneur et son image de test. Utiliser le client Docker déjà installé sur Windows.

La vérification PostgreSQL utilise seulement `postgres:16-alpine`. Appliquer les migrations à une base isolée, y créer des observations fictives de manioc et de maïs, puis lancer le contrôle de sauvegarde et de restauration. Le client NestJS et les tests Python peuvent être exécutés depuis les environnements déjà installés sur l’hôte. Le test Compose complet ci-dessous est prévu pour la CI ou pour un hôte de test dimensionné.

Le 14 décembre, les deux migrations Prisma et les deux modes de sauvegarde ont réussi dans cet essai. Les cinq tables applicatives ont retrouvé leurs lignes et leurs empreintes après restauration, avec deux observations fictives et leurs retours. Le dump de test faisait 15 185 octets.

### Mesure d’inférence

Sur le poste Windows CPU, FastAPI a traité le même lot de quatre images de validation à chaud à chaque niveau de concurrence. Deux images de manioc et deux de maïs ont été vérifiées par empreinte. CropNet a répondu pour le manioc et ResNet pour le maïs, avec trace de version et SHA-256. Le LLM, le candidat MobileNet V8 et les services distants étaient désactivés pendant la mesure.

| Requêtes simultanées | Latence médiane | Latence maximale | Durée du lot |
| ---: | ---: | ---: | ---: |
| 1 | 467 ms | 689 ms | 1 880 ms |
| 2 | 827 ms | 1 386 ms | 1 730 ms |

Ce lot sert de repère pour le test sur le VPS. Les mesures cibles doivent inclure la pile réseau complète, le stockage, la charge soutenue et les limites mémoire avant de fixer la concurrence de production.

## Répétition de la pile complète sur un hôte de test

Depuis `backend/`, avec Docker Desktop démarré. La surcharge `compose.phase6-test.yml` fournit PostgreSQL et un stockage S3 locaux. Le fichier `compose.local.env` contient des valeurs réservées aux tests. L’API écoute sur `127.0.0.1:13001`. Les modèles historiques restent montés en lecture seule depuis les dossiers du dépôt.

```powershell
$phase6 = @('-p','agropilot-phase6','--env-file','compose.local.env','-f','docker-compose.yml','-f','compose.phase6-test.yml')
$env:BACKEND_RELEASE_TAG = 'phase6-local'
docker compose @phase6 up -d --wait postgres s3
docker compose @phase6 run --rm --build --no-deps tools npm run prisma:migrate
docker compose @phase6 up -d --build --wait --wait-timeout 300
docker compose @phase6 run --rm --no-deps tools npm run test:integration
```

`/api/v1/health/live` vérifie le processus HTTP. `/api/v1/health/ready` vérifie l’accès PostgreSQL et le chargement des modèles via FastAPI. Compose utilise la sonde de disponibilité. La [CI d’intégration](https://github.com/Gowthersan/AgroPilot/actions/runs/49296411913) coupe PostgreSQL 16 puis l’inférence. Elle vérifie que la sonde de vie reste à `200` et que la disponibilité retourne `503`, puis attend jusqu’à 60 secondes après chaque redémarrage pour retrouver `200` sans redémarrer l’API. La CI utilise le modèle simulé réservé au mode `test`. Le test local a chargé les trois modèles historiques et vérifié l’accès à Neon en lecture seule avec Prisma.

## Données pour la future étude au Gabon

PostgreSQL conserve les observations de manioc et de maïs, leur contexte de parcelle, la version et l’empreinte du modèle lorsqu’il est réel, le retour utilisateur et la décision de revue. Le stockage S3 conserve les photos privées. L’export réservé aux administrateurs exige le consentement et une revue valide. Un retrait de consentement retire l’observation des exports suivants.

Pour le futur réentraînement, les jeux doivent être construits à partir des observations consenties et revues, en documentant la provenance et en séparant les lots par parcelle, plante ou session. Les sorties du modèle servi restent des traces expérimentales et les annotations de référence proviennent de la revue. Les données de test restent réservées à l’évaluation. Le réentraînement et la représentativité au Gabon feront l’objet d’une validation distincte.

## Sauvegarde et restauration locale

Depuis `backend/api/`, cibler explicitement le réseau et la base de test. Les valeurs ci-dessous correspondent à la pile Compose complète.

```powershell
$env:DATABASE_URL_UNPOOLED = 'postgresql://agropilot:agropilot-local@postgres:5432/agropilot?sslmode=disable'
$env:AGROPILOT_BACKUP_NETWORK = 'agropilot-phase6_default'
$env:AGROPILOT_BACKUP_PG_IMAGE = 'postgres:16-alpine'
npm run backup:verify
```

Le script restaure le dump dans une instance jetable et compare le nombre et l’empreinte des lignes de chaque table applicative. Il vérifie PostgreSQL. Les photos stockées en S3 et, si utilisé, le schéma RAG séparé ont leur propre politique de sauvegarde. Pour créer seulement un dump, ajouter `-- --backup-only`. Sur le VPS, configurer le stockage protégé, la cadence quotidienne et la politique de rétention avant d’activer la tâche.

## Test et reprise sur VPS

Sur un hôte Linux avec Docker, `bash backend/tests/smoke-deploy.sh` vérifie deux versions saines, un démarrage volontairement en échec, le retour automatique à la dernière version saine et le retour manuel à la première version. Ce test utilise un projet Compose temporaire.

Le 14 décembre, la répétition séquentielle depuis Git Bash et Docker Desktop a réussi avec `alpine:3.21`. Elle a mesuré 19 secondes pour la reprise automatique et 10 secondes pour le retour manuel. Le verrou Linux `flock` a été remplacé par un substitut dans l’essai Windows. Le workflow CI exécute le même scénario avec le verrou réel sur Linux. Le conteneur, le réseau et l’image de test ont été retirés.

Préparer un projet Compose dédié, vérifier les chemins absolus des modèles et les droits de lecture de l’utilisateur du conteneur, puis valider l’accès à PostgreSQL et au stockage privé. Les migrations Prisma doivent être appliquées séparément avec la connexion non mutualisée et une sauvegarde récente. Les versions du schéma doivent rester compatibles avec une reprise applicative.

Le workflow API conserve un déclenchement explicite pour l’environnement `backend-vps`. La préproduction automatique après fusion sur `main` utilise `backend-staging` et la variable de dépôt `AGROPILOT_STAGING_ENABLED=true`. Configurer dans cet environnement une destination, un répertoire, un projet Compose, une base et un stockage distincts avant l’activation.

Le script n’avance le lien `current` qu’après succès de Compose. Pour réactiver une version déjà construite, appeler `bash backend/scripts/deploy-vps.sh <racine> <nom-du-dossier-de-version> <projet-compose> rollback`. Le test Docker local vérifie le comportement du script. Le proxy HTTPS, la publication d’images et l’exercice sur le VPS restent à valider sur l’infrastructure cible.

## Contrôle à la demande du lot de référence

Dans [GitHub Actions](https://github.com/Gowthersan/AgroPilot/actions/workflows/model-reference.yml), ouvrir **Model reference**, choisir **Run workflow**, puis sélectionner `main`. Le job `Real ONNX reference` télécharge le lot depuis une release en brouillon du dépôt privé. Le jeton temporaire de GitHub Actions a accès en écriture à `contents` pour lire le brouillon. Le modèle s’exécute ensuite dans un conteneur sans réseau. Ce workflow est un test manuel indépendant du déploiement et des fusions.

Si le lot doit être remplacé, joindre à la release en brouillon une archive ZIP contenant les poids ONNX sous `models/candidates/`, puis `release.json`, `validation.csv` et les 54 images sous `datasets/agropilot-unified/v8/` aux chemins du manifeste de référence. Reporter l’identifiant et l’empreinte du fichier dans les variables du dépôt `MODEL_REFERENCE_ASSET_ID` et `MODEL_REFERENCE_ASSET_SHA256`. MobileNet V8 conserve son statut de candidat interne.

## Critères de clôture en attente sur la cible

- Faire passer la CI de la pile complète, y compris les pannes PostgreSQL et inférence, puis vérifier un déploiement automatique de préproduction via HTTPS.
- Vérifier le choix du registre, la sauvegarde quotidienne de la base cible et le retour arrière sur cette infrastructure.
- Appliquer le contrat d’observation de la phase 4 aux parcours publics avant la mise en service. Les prédictions détaillées restent utiles à l’étude et à la revue interne. Le filtre feuille, la calibration de routage et les conseils agronomiques demandent leurs propres preuves avant activation.
