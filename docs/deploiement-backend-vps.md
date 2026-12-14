# AgroPilot · Déploiement backend sur VPS

| Service Compose | Responsabilité |
| --- | --- |
| `api` | API NestJS existante avec comptes, sessions, PostgreSQL applicatif et stockage. Écoute sur `127.0.0.1:3001` par défaut pour le reverse proxy du VPS. |
| `ml` | FastAPI. Authentifie les appels entre services, valide les images, orchestre les demandes et construit la réponse. Compose nomme le conteneur à partir du projet et du service `ml`. |
| `inference` | Charge les poids vérifiés, choisit le modèle selon la culture et calcule les scores. Monte les fichiers en lecture seule. |
| `rag` | Interroge PostgreSQL en recherche plein texte française, puis transmet les extraits documentaires au LLM Gemini. Utilise un corpus contrôlé. |

Les trois services Python sont privés sur le réseau Compose. Le contrat client, les sessions et les chemins API restent compatibles. Le candidat MobileNet conserve l’activation interne explicite. Aucun fichier image n’est envoyé vers le RAG. Les trois services propagent `X-Request-ID` dans les logs.

## Préparer l’environnement GitHub

Dans **Settings → Environments**, créer `backend-vps` et limiter le déploiement aux branches prévues. Dans cet environnement, renseigner les variables `VPS_HOST`, `VPS_USER`, `VPS_PORT` (22 par défaut), `VPS_BACKEND_DIR` (par exemple `/srv/agropilot`) et éventuellement `VPS_COMPOSE_PROJECT` (par défaut `backend`). Si un Compose AgroPilot existe déjà sur le VPS, reprendre son nom de projet.

Renseigner les secrets `VPS_SSH_KEY`, `VPS_KNOWN_HOSTS` et `BACKEND_ENV`. `VPS_KNOWN_HOSTS` doit contenir la clé d’hôte vérifiée du VPS, au format `[hôte]:port` si nécessaire. Le compte SSH doit pouvoir écrire dans le répertoire de déploiement et lancer Docker Compose. [Environnements GitHub Actions](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

`BACKEND_ENV` contient le texte complet du fichier `.env`. Partir de `backend/.env.example` et renseigner les identifiants PostgreSQL de l’API, le stockage S3, le jeton interne et le chemin du modèle local. Les chemins de modèles sur VPS doivent pointer vers des répertoires persistants absolus via `MODEL_FILES_DIR` et, si nécessaire, `LEGACY_MODEL_FILES_DIR`. Les poids sont à déposer sur le VPS à partir des artefacts du registre, avec droits de lecture pour le worker. Pour la première vérification, le candidat MobileNet peut rester désactivé.

La base de l’API doit déjà disposer du schéma Prisma. Appliquer la procédure existante de migration à la base de test avant le premier déploiement. Le workflow ne modifie pas le schéma applicatif ni le corpus RAG pendant les mises à jour, ce qui permet de restaurer une version du service indépendamment de la base.

## Activer PostgreSQL et le LLM pour le RAG

Appliquer [init_rag.sql](../backend/scripts/init_rag.sql) à une base PostgreSQL choisie pour les documents, avec un compte administrateur. Donner au rôle de service la permission `USAGE` sur `agropilot_rag` et `SELECT` sur `agropilot_rag.documents`. Renseigner sa chaîne de connexion dans `RAG_DATABASE_URL`. Charger uniquement des documents contrôlés dans les colonnes `source`, `title` et `body`. Un corpus vide retourne zéro référence.

Pour Gemini, renseigner `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-3.1-flash-lite` et `ENABLE_LLM_ADVISOR=true` dans `BACKEND_ENV`. Le conteneur RAG reçoit ces paramètres. Le service peut démarrer avec le LLM désactivé. Avec une base RAG configurée, le contrôle de santé vérifie l’accès à la table de documents.

## Lancer et observer

Dans **Actions → API CI/CD**, choisir `agro-api` ou `main`, lancer **Run workflow** et activer `deploy`. Le workflow valide uniquement le backend. Il transfère le checkout backend et le `.env` par SSH, construit des images identifiées par release, puis attend les contrôles de santé. Le pointeur `current` avance après réussite. En cas d’échec, la dernière release gérée par le workflow est relancée avec ses images et sa configuration. Au premier déploiement géré, aucune release antérieure n’est disponible.

Sur le VPS depuis le dossier `current`, avec le même nom de projet et le tag de la release indiqué par le chemin réel du dossier :

```bash
cd /srv/agropilot/current
export BACKEND_RELEASE_TAG=$(basename "$(pwd -P)")
docker compose -p backend ps
docker compose -p backend logs --tail=100 -f api ml inference rag
curl -fsS http://127.0.0.1:3001/api/v1/health
```

Le reverse proxy HTTPS du VPS doit pointer vers le port local configuré dans `API_PORT`. Les anciennes releases contiennent leur configuration avec droits restreints et sont à conserver selon la politique de rétention du VPS. [Docker Compose up](https://docs.docker.com/reference/cli/docker/compose/up/)

## Vérification locale

Les 58 tests Python et `docker compose config` ont réussi. Les quatre services sont passés à l’état `healthy` après la construction locale des images. Le point de santé de NestJS a confirmé la connexion au PostgreSQL applicatif. Le parcours conteneurisé FastAPI → inférence a répondu avec CropNet réel et FastAPI → RAG → Gemini a répondu en 1,11 s sur une question fictive. La recherche documentaire était désactivée dans ce test, faute de `RAG_DATABASE_URL` local. Le workflow GitHub et le lancement VPS restent à vérifier dans leur environnement cible.
