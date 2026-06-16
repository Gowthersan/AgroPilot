# agropilot-backend

Backend FastAPI du MVP AgroPilot pour diagnostic agricole, recommandations prudentes, feedback utilisateur et préparation d'un futur dataset de réentraînement.

## Stack

- Python 3.11+
- FastAPI, Uvicorn, Pydantic v2
- MongoDB avec Beanie ODM et PyMongo async
- JWT avec `python-jose`, hash password avec `passlib` + `bcrypt`
- Upload multipart, Pillow/Numpy pour prétraitement image
- NVIDIA Chat Completions pour le LLM Advisor
- Modèles ML locaux montés depuis `app/models/models-ml`
- Docker et Docker Compose

## Dépendances

L'image Docker installe uniquement ce fichier:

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
ENABLE_MOCK_FALLBACK=true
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

Le `docker-compose.yml` ne démarre pas MongoDB et ne pull aucune image de base de données. Il attend un MongoDB déjà disponible via `MONGODB_URI`.

Lancement:

```bash
cp .env.example .env
docker compose build
docker compose up
```

Dans `.env`:

```env
ENABLE_REAL_MODELS=false
ENABLE_MOCK_FALLBACK=true
```

Les modèles sont montés en lecture seule:

```yaml
./app/models/models-ml:/app/app/models/models-ml:ro
```

Ils ne sont pas copiés dans l'image Docker.

## Lancement Local

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

MongoDB doit être lancé séparément ou fourni par un service externe. Adapte `MONGODB_URI` dans `.env` avant de démarrer l'API.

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
- `GET /api/v1/crops`
- `POST /api/v1/crops`
- `PATCH /api/v1/crops/{crop_id}`
- `POST /api/v1/diagnosis/analyze`
- `GET /api/v1/diagnosis/history`
- `GET /api/v1/diagnosis/{diagnosis_id}`
- `POST /api/v1/diagnosis/{diagnosis_id}/feedback`
- `GET /api/v1/admin/export-training-data` avec rôle `admin`

## Test Rapide

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" ^
  -H "Content-Type: application/json" ^
  -d "{\"full_name\":\"Morel\",\"email\":\"morel@example.com\",\"password\":\"Password123\"}"
```

```bash
curl -X POST "http://localhost:8000/api/v1/diagnosis/analyze" ^
  -H "Authorization: Bearer TOKEN" ^
  -F "crop=manioc" ^
  -F "location=Libreville" ^
  -F "file=@leaf.jpg"
```

## Appel Depuis Expo

- Web local: `http://localhost:8000/api/v1`
- Android emulator: `http://10.0.2.2:8000/api/v1`
- Téléphone physique: `http://IP_DE_TON_PC:8000/api/v1`

Les origines CORS par défaut couvrent `localhost:8081`, `localhost:19006` et `localhost:3000`.

## Routage IA

`ModelRouter` choisit le modèle selon la culture:

- manioc/cassava: `CASSAVA_MODEL_PATH`
- maïs, tomate, pomme de terre, poivron, raisin, pomme: `GENERAL_RESNET_MODEL_PATH`
- riz, blé, maïs, pomme de terre: `VIT_MODEL_PATH` en priorité ou fallback
- culture inconnue: modèle général local avec warning
- échec de modèle réel: `MockPlantDiseaseModel` si `ENABLE_MOCK_FALLBACK=true`

Le JSON retourné reste stable même quand le fallback mock est utilisé.

## LLM Advisor

`LLMAdvisorService` utilise NVIDIA Chat Completions si `NVIDIA_API_KEY` est configurée:

```env
NVIDIA_API_KEY=nvapi_xxx
NVIDIA_CHAT_INVOKE_URL=https://integrate.api.nvidia.com/v1/chat/completions
NVIDIA_CHAT_MODEL=stepfun-ai/step-3.7-flash
NVIDIA_CHAT_STREAM=true
```

La clé ne doit jamais être commitée. Si l'API NVIDIA n'est pas disponible, `RecommendationEngine` produit un JSON local strict.

## Téléchargement Manuel CropNet

Le backend runtime n'utilise jamais `kagglehub`. Pour télécharger manuellement CropNet:

```bash
pip install -r requirements-download.txt
python scripts/download_models_once.py
```

Copie ensuite manuellement les fichiers dans:

```text
app/models/models-ml/01-cropnet-cassava
```

## Feedback Et Dataset Futur

Chaque diagnostic stocke image, prédictions, décisions, validation et commentaire utilisateur dans MongoDB. L'endpoint feedback permet:

```json
{
  "validation": "corrected",
  "corrected_crop": "manioc",
  "corrected_disease": "mosaïque du manioc",
  "comment": "Le technicien a confirmé la mosaïque.",
  "useful_decisions": true
}
```

`GET /api/v1/admin/export-training-data` extrait les diagnostics validés/corrigés pour préparer un futur dataset de réentraînement.

## Limites MVP

- Les modèles intégrés sont des modèles MVP.
- Le diagnostic est indicatif.
- AgroPilot ne remplace pas un expert agricole.
- Les performances peuvent être moins bonnes sur images terrain réelles.
- Les feedbacks servent à améliorer les modèles futurs.
