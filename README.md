# AgroPilot

Photo-assisted crop observation for **cassava** and **maize**, with Gabon as the intended field context.

> **Status: early-stage prototype.** AgroPilot has not been validated in the field and does not replace an agronomist. Its model predictions should not drive treatment decisions.

## What is in this repository

| Folder | Content | Status |
| --- | --- | --- |
| [`backend/api`](backend/api) | NestJS public API, Prisma, PostgreSQL, S3-compatible photo storage | MVP |
| [`backend/app`](backend/app) | FastAPI inference service | MVP |
| [`agri-pilot`](agri-pilot) | Expo / React Native mobile app | UI prototype running on mock data, not yet connected to the API |
| [`agro-pilot-web`](agro-pilot-web) | React + Vite website | Presentation site |
| [`docs`](docs) | ML study, evaluation reports and deployment notes (mostly in French) | |

## What we measured

A MobileNetV3 Small candidate was trained and evaluated on public leaf images.

- **Model comparison:** 6 model families, 3 seeds each (18 runs).
- **Frozen test set:** 3,287 leaf images, of which only 82 are maize.
- **Macro F1:** 68.6% when the crop is declared, 56.9% under Gaussian blur, 62.3% with JPEG quality 25.
- **Weakest area:** cassava bacterial blight, 41.1% recall.
- **Existing baseline:** on shared cassava classes, CropNet beats the candidate (macro F1 71.9% vs 68.9%).

**Decision: the candidate was not promoted.** It did not jointly meet the exploratory targets for disease recall and out-of-domain rejection. It stays disabled by default.

The evaluation also concluded that the product should guide observation and not display automatic disease labels, health status or severity to users. **This is not yet applied in the API and interfaces.**

Details: [ML study](docs/etude-ml/README.md) · [public evaluation](docs/etude-ml/phase-4.md) · [model registry and ONNX parity](docs/etude-ml/phase-5.md) · [deployment](docs/etude-ml/phase-6.md)

## Getting started

### Backend

Requires Docker, a PostgreSQL database, S3-compatible storage and the model files, which are not stored in Git.

```bash
cd backend
cp .env.example .env              # fill in database, storage and service token
pip install -r requirements-download.txt
python scripts/download_models_once.py
docker compose up --build
```

Database migrations are applied separately. See the [backend guide](backend/README.md) (in French) for the full setup.

### Website

```bash
cd agro-pilot-web
npm ci
npm run dev
```

### Mobile app

```bash
cd agri-pilot
npm ci
npm start
```

### Tests

```bash
cd backend
pip install -r requirements.txt -r requirements-test.txt
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] Connect the mobile app to the API
- [ ] Apply the observation-only scope to the API and interfaces
- [ ] Improve weak classes, starting with cassava bacterial blight
- [ ] Validate staging and server deployment
- [ ] Get an agronomic review of the recommendations
- [ ] Collect consented, reviewed field data in Gabon

## Contributing

Issues and pull requests are welcome, in English or French.

## License

The source code is licensed under the [Apache License 2.0](LICENSE).

The license does **not** cover third-party datasets, pretrained models or model weights (including CropNet, ResNet, ViT, PlantVillage, PlantDoc and the Cassava competition data). Each remains under its own terms. Some allow non-commercial use only, so check them before reuse.
