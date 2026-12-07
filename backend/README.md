# agropilot-backend

L’API publique du MVP AgroPilot utilise NestJS. Le service FastAPI local exécute les modèles et produit le diagnostic.

## Base de données cible

L’API NestJS utilise PostgreSQL/Neon via Prisma, des sessions opaques hachées et un bucket compatible S3 pour les photos.

## Stack

- Python 3.11+
- FastAPI, Uvicorn, Pydantic v2
- NestJS, Prisma et PostgreSQL Neon pour la persistance
- Sessions opaques hach�es et mots de passe bcrypt dans l�API NestJS
- Upload multipart, Pillow/Numpy pour prétraitement image
- NVIDIA Chat Completions pour le LLM Advisor
- Modèles ML locaux montés depuis `app/models/models-ml`
- Docker et Docker Compose

## Dépendances

L’image Docker installe PyTorch CPU avant de résoudre les dépendances ci-dessous.

```bash
pip install -r requirements.txt
```

`requirements-download.txt` est réservé au téléchargement manuel ponctuel via `scripts/download_models_once.py`. Il n'est jamais utilisé par l'API FastAPI.

## Modèles Locaux

Les modèles doivent être présents localement:

```text
app/models/models-ml/
├── 01-cropnet-cassava/
├── 02-agri-plant-disease-resnet50/
└── 03-crop-leaf-diseases-vit/
```

Le backend ne télécharge aucun modèle au runtime. Les runtimes d'inférence locaux CPU (`transformers`, `torch`, `tensorflow-cpu`) sont installés depuis `requirements.txt`, mais aucun runtime d'entraînement, CUDA, `tensorflow-hub`, `torchvision` ou `accelerate` n'est installé.

Variables clés:

```env
ENABLE_REAL_MODELS=true
ENABLE_MOCK_FALLBACK=false
ENABLE_MODEL_DOWNLOAD=false
MODEL_LOAD_MODE=local
MODEL_BASE_DIR=app/models/models-ml
CASSAVA_MODEL_PATH=app/models/models-ml/01-cropnet-cassava
GENERAL_RESNET_MODEL_PATH=app/models/models-ml/02-agri-plant-disease-resnet50
VIT_MODEL_PATH=app/models/models-ml/03-crop-leaf-diseases-vit
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
MODEL_DEVICE=cpu
```

## Lancement Docker

Compose lance NestJS et FastAPI. Renseigne la connexion PostgreSQL, le stockage et le jeton de service dans `.env`.

Lancement:

```bash
test -f .env || cp .env.example .env
docker compose build
docker compose up
```

Dans `.env`:

```env
ENABLE_REAL_MODELS=true
ENABLE_MOCK_FALLBACK=false
```

Vérifie les modèles montés avec `docker compose run --rm --no-deps ml python scripts/verify_models.py`. Les modèles sont montés en lecture seule.

```yaml
./app/models/models-ml:/app/app/models/models-ml:ro
```

Ils ne sont pas copiés dans l'image Docker.

## Lancement Local

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
test -f .env || cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Pour lancer l’API publique en local, utilise `npm ci`, `npm run prisma:generate`, `npm run build` et `npm start` dans `api/`.

Swagger:

```text
http://localhost:8000/docs
```

## Endpoints Principaux

- `GET /api/v1/health`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `GET /api/v1/users/me/stats`
- `GET /api/v1/crops/signals`
- `GET /api/v1/crops`
- `POST /api/v1/crops/model-defaults`
- `POST /api/v1/crops`
- `PATCH /api/v1/crops/{crop_id}`
- `POST /api/v1/assistant/chat`
- `POST /api/v1/diagnosis/analyze`
- `GET /api/v1/diagnosis/history`
- `GET /api/v1/diagnosis/{diagnosis_id}`
- `POST /api/v1/diagnosis/{diagnosis_id}/feedback`
- `GET /api/v1/admin/export-training-data` avec rôle `admin`

## Test Rapide

```bash
curl -X POST "http://localhost:3001/api/v1/auth/register" ^
  -H "Content-Type: application/json" ^
  -d "{\"full_name\":\"Morel\",\"email\":\"morel@example.com\",\"password\":\"Password123\"}"
```

```bash
curl -X POST "http://localhost:3001/api/v1/diagnosis/analyze" ^
  -H "Authorization: Bearer TOKEN" ^
  -F "crop=manioc" ^
  -F "location=Libreville" ^
  -F "file=@leaf.jpg"
```

Pour éviter de deviner la valeur `crop`, récupère les signaux supportés:

```bash
curl "http://localhost:3001/api/v1/crops/signals"
```

Chat agricole authentifié utilisant le LLM NVIDIA configuré côté serveur:

```bash
curl -X POST "http://localhost:3001/api/v1/assistant/chat" ^
  -H "Authorization: Bearer TOKEN" ^
  -H "Content-Type: application/json" ^
  -d "{\"messages\":[{\"role\":\"user\",\"content\":\"Pourquoi mes feuilles jaunissent ?\"}],\"context\":{\"crop_names\":[\"Maïs\"]}}"
```

La clé NVIDIA reste exclusivement dans le backend. Le client transmet au maximum douze
messages et un contexte agricole borné.

Puis crée une culture/parcelle avec le signal modèle canonique:

```bash
curl -X POST "http://localhost:3001/api/v1/crops" ^
  -H "Authorization: Bearer TOKEN" ^
  -H "Content-Type: application/json" ^
  -d "{\"model_signal\":\"manioc\",\"location\":\"Libreville\",\"plot_name\":\"Parcelle demo\"}"
```

Ou crée directement toutes les crops supportées par les modèles pour l'utilisateur connecté:

```bash
curl -X POST "http://localhost:3001/api/v1/crops/model-defaults" ^
  -H "Authorization: Bearer TOKEN"
```

Ensuite, le diagnostic peut envoyer `crop_id` au lieu de renvoyer une chaîne `crop`.

## Appel Depuis Expo

- Web local: `http://localhost:3001/api/v1`
- Android emulator: `http://10.0.2.2:3001/api/v1`
- Téléphone physique: `http://IP_DE_TON_PC:3001/api/v1`

Les origines CORS par défaut couvrent `localhost:8081`, `localhost:19006` et `localhost:3000`.

## Routage IA

`ModelRouter` choisit le modèle selon la culture:

- Manioc → CropNet.
- Maïs et pomme de terre → ResNet, puis ViT en cas d’indisponibilité.
- Tomate, poivron, raisin et pomme → ResNet.
- Riz et blé → ViT.

Une culture non prise en charge reçoit `422 unsupported_crop`. Si aucun modèle compatible ne répond, l’API renvoie `503 model_unavailable`. Le mock exige `APP_ENV=test` et `ENABLE_MOCK_FALLBACK=true`.

L’API renvoie `429 analysis_rate_limited` et `Retry-After` après cinq tentatives par compte et par fenêtre fixe de 60 secondes dans le processus NestJS. Le propriétaire du diagnostic obtient une URL de photo signée valable cinq minutes.

## LLM Advisor

`LLMAdvisorService` utilise NVIDIA Chat Completions si `NVIDIA_API_KEY` est configurée:

```env
NVIDIA_API_KEY=nvapi_xxx
NVIDIA_CHAT_INVOKE_URL=https://integrate.api.nvidia.com/v1/chat/completions
NVIDIA_CHAT_MODEL=stepfun-ai/step-3.7-flash
NVIDIA_CHAT_STREAM=true
```

La clé ne doit jamais être commitée. Si l'API NVIDIA n'est pas disponible, `RecommendationEngine` produit un JSON local strict.

## Téléchargement des modèles locaux

Le backend runtime ne télécharge jamais de modèle. La commande suivante récupère une fois
les artefacts complets de CropNet, ResNet et ViT, avec les configurations et preprocessors
nécessaires au chargement hors ligne:

```bash
pip install -r requirements-download.txt
python scripts/download_models_once.py
```

Vérifie ensuite que les trois modèles se chargent:

```bash
python scripts/verify_models.py
python scripts/verify_models.py --image chemin/vers/feuille.jpg --crop manioc
```

Un dossier contenant uniquement `saved_model.pb` ou `model.safetensors` est incomplet.
CropNet exige aussi son dossier `variables/`; un modèle Hugging Face exige au minimum
`config.json` et `preprocessor_config.json`.

## Logs et observabilité

Toutes les requêtes HTTP produisent automatiquement un log de début et de fin avec:

- `request_id`, méthode, route et code HTTP;
- durée en millisecondes;
- utilisateur authentifié quand il est connu;
- succès ou échec de chaque opération de service;
- chargement, sélection, durée et résultat de chaque modèle d'inférence.

Les logs sont en JSON par défaut. Configure `LOG_LEVEL` et `LOG_JSON` dans `.env`.
Le header `X-Request-ID` est renvoyé au client pour corréler une erreur mobile aux logs.
Le header `X-AgroPilot-Instance` identifie précisément le processus backend atteint.
Aucun mot de passe, token JWT, corps de requête ou clé API n'est journalisé.

Pour suivre les logs du conteneur en direct:

```bash
docker compose logs -f api
```

L'état détaillé des modèles, y compris `load_error`, reste disponible via:

```text
GET http://127.0.0.1:8000/health
```

## Feedback Et Dataset Futur

Chaque diagnostic stocke image, prédictions, décisions, validation et commentaire utilisateur dans PostgreSQL, avec une cl� d�image pointant vers le bucket Neon priv�. L'endpoint feedback permet:

```json
{
  "validation": "corrected",
  "corrected_crop": "manioc",
  "corrected_disease": "mosaïque du manioc",
  "comment": "Le technicien a confirmé la mosaïque.",
  "useful_decisions": true
}
```

Consulter le [protocole de collecte, de revue et d'export](../todo/collecte-phase-1-backend-ml.md) pour le consentement, la revue technique et la pagination des candidats.

## Limites MVP

- Les modèles intégrés sont des modèles MVP.
- Le diagnostic est indicatif.
- AgroPilot ne remplace pas un expert agricole.
- Les performances peuvent être moins bonnes sur images terrain réelles.
- Les feedbacks servent à améliorer les modèles futurs.
