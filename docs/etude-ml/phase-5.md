# Phase 5 · Registre des modèles et parité ONNX

**Clôturée le 12 décembre 2026.** Le registre est opérationnel localement et la parité ONNX de MobileNet V8 est vérifiée. Le candidat conserve son statut interne.

Le [registre](../../backend/app/data/model_registry.json) fige trois modèles historiques et deux formats de MobileNet V8. Il contient les versions, les fichiers et leurs SHA-256, les classes dans l’ordre de sortie, le prétraitement, les seuils, les métriques publiques et la provenance disponible. Les chemins par défaut sont relatifs à `backend/`, puis résolus en chemins absolus. Les poids de travail se trouvent dans `backend/models/served/` et `backend/models/candidates/`. Les installations historiques restent compatibles avec les emplacements vérifiés sous `backend/app/models/models-ml/`. Les poids restent en dehors de Git et de l’image Docker.

## Fiches de modèle

| Modèle | Usage de la version | Résultat publié dans l’étude |
| --- | --- | --- |
| CropNet Cassava | Adaptateur historique manioc · TensorFlow SavedModel | F1 macro 71,86 % sur 2 847 feuilles à classes communes |
| Agri Plant Disease ResNet50 | Adaptateur historique général · Transformers avec PyTorch | F1 macro 92,51 % sur 20 feuilles de maïs à classes communes |
| Crop Leaf Diseases ViT | Adaptateur historique de repli · Transformers avec PyTorch | F1 macro 76,19 % sur ces mêmes 20 feuilles |
| MobileNet V8, graine 42, époque 5 | Candidat interne manioc et maïs · PyTorch et ONNX opset 17 | F1 macro conditionné à la culture de 68,60 % sur 3 287 feuilles. Rappel binaire de 54,89 % avec le seuil expérimental |

La provenance exacte des jeux d’entraînement historiques et leur indépendance vis-à-vis de ces cohortes publiques restent incomplètes. Le seuil historique de confiance de 0,45 relève de la règle logicielle de service. Le seuil MobileNet de 0,902074 et la température de 1,114387 restent des valeurs d’étude. Le candidat demeure désactivé par défaut et réservé à l’évaluation interne. [Évaluation publique et décision MVP](phase-4.md)

## Chargement et traçabilité

FastAPI vérifie les fichiers contre le manifeste avant de charger chaque modèle dans son cycle de démarrage. Un fichier absent ou modifié rend le modèle indisponible. Pour un modèle multifichier, `artifact_sha256` représente le SHA-256 de la liste triée des couples chemin et SHA-256. Pour un fichier unique, il représente le SHA-256 du fichier.

`GET /models` utilise le jeton interne et expose la version, le runtime, les classes, les seuils et l’état de chargement. Le résultat d’une inférence réelle transporte la même identité dans `model.raw_output.artifact`, avec les scores par classe et le prétraitement. Le service NestJS conserve cet objet JSON dans le champ Prisma existant `model_raw_output`. Les diagnostics historiques conservent les métadonnées disponibles lors de leur création.

## Résultat de conversion

Le graphe ONNX prend un tenseur FP32 `1 × 3 × 224 × 224` et renvoie neuf logits. La session utilise `CPUExecutionProvider`. Le fichier `MobileNet-42-opset17.onnx` a l’empreinte `b9ed98e345fa99e0fd9d8e93435963a9b0eb97f23a76b3254bbcc551640b1e23`.

Sur 54 feuilles du [lot figé](../../backend/scripts/reference_candidate_v8.json) et les 13 non-feuilles de validation, le tenseur obtenu avec Pillow et NumPy est identique à celui de torchvision. Les premières classes globales et celles de chacune des deux cultures concordent sur les 67 images. L’écart absolu maximal sur les neuf probabilités est de **5,25 × 10⁻⁶** pour une tolérance de **10⁻⁵**. Le lot de référence HTTP conserve les sorties attendues du checkpoint PyTorch vérifié en phase 4. La parité mesure la conservation des prédictions, y compris les erreurs et les scores hors domaine.

ONNX devient le runtime CPU par défaut du candidat lorsqu’il est activé explicitement. Le format PyTorch reste disponible pour la reproduction. Les adaptateurs historiques gardent leurs runtimes jusqu’à une conversion et une preuve de parité propres. Hugging Face utilise `USE_TF=0` pendant cette coexistence. [API Python ONNX Runtime](https://onnxruntime.ai/docs/api/python/api_summary.html) · [Export PyTorch 2.12](https://docs.pytorch.org/docs/2.12/onnx.html)

## Reproduction locale

Depuis `backend/`, avec les artefacts privés aux emplacements du registre. Le fichier de sortie de l’export doit être neuf.

```powershell
python scripts/export_mobilenet_onnx.py --checkpoint models/candidates/MobileNet-42.pt --output tmp/mobilenet-reexport.onnx
python scripts/verify_onnx_parity.py
python scripts/reference_regression.py
python scripts/verify_models.py
python -m compileall -q app scripts tests
python -m unittest discover -s tests -v
docker compose config --no-interpolate --quiet
```

Le runtime local complet utilise PyTorch 2.12.0+cpu, torchvision 0.27.0+cpu et ONNX Runtime 1.24.4. L’export utilise ONNX 1.17.0, compatible avec les versions de NumPy et de `ml-dtypes` exigées par TensorFlow 2.17. Avec un environnement FastAPI minimal, `onnxruntime==1.24.4` suffit pour exécuter la route du candidat et le contrôle HTTP de référence.

## Vérifications et limites

| Contrôle | Résultat |
| --- | --- |
| Deux exports avec `scripts/export_mobilenet_onnx.py` | SHA-256 identiques. |
| `scripts/verify_onnx_parity.py` | Parité vérifiée sur 67 images, avec les neuf probabilités et les premières classes globales et par culture. |
| `scripts/reference_regression.py` en environnement FastAPI et ONNX Runtime | 54 requêtes alignées sur la référence PyTorch, avec version et empreinte concordantes entre le résultat et `/models`. PyTorch, torchvision, TensorFlow et Transformers absents de cet environnement. |
| `scripts/verify_models.py --image <non-feuille> --crop manioc` et route HTTP d’inférence | Trois modèles historiques chargés et non-feuille traitée avec statut `unknown`. La route a utilisé l’empreinte de CropNet déclarée par `/models`. L’indisponibilité de TensorFlow pour Transformers a été vérifiée avec `is_tf_available()`. |
| `npm run build` et contrôle de la transaction NestJS | Compilation réussie. Un appel avec transaction Prisma simulée a confirmé la transmission au champ `model_raw_output` de la version, du hash, des seuils, du prétraitement et des scores. Aucune écriture distante pendant ce contrôle. |
| `python -m compileall -q app scripts tests` et `python -m unittest discover -s tests -v` | Compilation réussie et 56 tests passés dans l’environnement complet. La suite minimale compte 51 tests passés et cinq ignorés pour dépendances facultatives. |
| `docker compose config --no-interpolate --quiet`, lecture du YAML CI et `git diff --check` | Validés localement. Le moteur Docker était indisponible et le workflow distant n’a pas été lancé. |

Le contrôle réel requis en CI avant promotion, la conversion des adaptateurs historiques et le déploiement restent en dehors de cette clôture. Les métriques de phase 4 continuent de motiver la décision de non-promotion.
