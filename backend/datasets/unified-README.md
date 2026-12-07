# AgroPilot — corpus unifié maïs et manioc

Version initiale `v1`, schéma 1. Corpus local d'amorçage pour la phase 2 ; aucun entraînement ni publication Kaggle n'est effectué par ces scripts. Les résultats vérifiés figurent dans `report.json` et `distribution.csv` de chaque version.

## Construire et vérifier

Depuis `backend/`, avec l'environnement Python existant (Pillow requis) :

```powershell
.venv/Scripts/python.exe scripts/datasets/assemble_unified.py --version v1
.venv/Scripts/python.exe scripts/datasets/verify_unified.py datasets/agropilot-unified/v1
.venv/Scripts/python.exe scripts/datasets/package_unified.py datasets/agropilot-unified/v1
```

Le constructeur conserve les originaux. Il lit le corpus maïs existant, les JPEG annotés de l'archive Cassava 2020 et le petit lot manioc Mendeley de phase 1. Les TFRecords ne sont pas importés une seconde fois. L'image test Kaggle sans annotation et `sample_submission.csv` ne constituent pas une vérité terrain et restent dans l'archive.

Les fichiers sont préparés dans `.v1.building`, puis renommés en `v1` après succès. Une version ou préparation existante bloque l'écrasement. En cas d'échec, inspecter le dossier de préparation ; reconstruire sous un nouveau nom. Aucune suppression automatique. Le SHA-256 de l'archive complète, des manifestes d'entrée, de la taxonomie, du code et des sorties est enregistré. Les versions Python/Pillow sont consignées. Pour une reconstruction identique, conserver ces entrées, versions de dépendances et scripts.

## Arborescence portable

L'outil de packaging crée `v1.zip` et `v1.zip.sha256` à côté du dossier versionné, sans écrasement. Il vérifie les empreintes des fichiers avant copie, puis l'inventaire et les CRC du ZIP. Le ZIP contient les chemins relatifs ci-dessous directement à sa racine ; les originaux et la préparation interrompue n'y sont pas inclus. Cela prépare un transfert local, sans accorder de droits supplémentaires ni publier le corpus.

```text
v1/
  images/maize/<id>.jpg
  images/cassava/<id>.jpg
  manifest.csv / manifest.jsonl
  primary.csv / primary.jsonl
  taxonomy.json
  distribution.csv
  perceptual-candidates.jsonl
  report.json
  release.json
  kaggle_loader.py
  README.md
```

Toutes les images ont une orientation EXIF corrigée, un mode RGB et une taille 256 × 256 avec conservation des proportions et marges. Le JPEG utilise qualité 95, sous-échantillonnage 0. Les JPEG maïs déjà vérifiés sont recopiés sans nouvelle compression. Garder les originaux pour une future version à plus haute résolution : cette transformation peut atténuer des symptômes fins.

`manifest` conserve tous les enregistrements et leurs exclusions ; `primary` sélectionne les variantes couleur admissibles, sans doublons exacts ni conflits d'étiquette exacts. Les variantes grises/segmentées PlantVillage restent disponibles dans le manifeste complet. L'utilisation recommandée de PlantVillage reste `pretraining` ; les autres sources sont `development`. Ces champs ne sont pas des splits.

## Contrat et évolution

- `id` : identifiant stable fondé sur la source et son identifiant de fichier ; les IDs maïs existants sont conservés.
- `crop` : `maize` ou `cassava` ; `label` : condition canonique ; `class_key` : combinaison `culture:condition` ; `class_id` : entier stable du registre `taxonomy.json`. Les deux classes saines sont distinctes. Les classes PlantDoc `rust_unspecified` et `leaf_blight_unspecified` restent larges.
- `source`, `source_path`, `source_url`, `source_revision`, `source_label` et éventuellement `source_class_id` conservent la provenance et l'annotation originale. `original_file` localise l'original sur la machine de construction, avec `!/` pour un membre ZIP. Ce champ est informatif et n'est pas nécessaire à la lecture Kaggle.
- `source_sha256` et `image_sha256` vérifient l'intégrité avant/après formatage. `image` est un chemin relatif portable.
- `license`, `license_url`, `attribution` et `modified` sont conservés par source. Une licence inconnue n'est pas remplacée par une licence libre.
- `plot_id`, `plant_id`, `leaf_id`, `session_id` restent inconnus en l'absence de preuve. `leakage_group_id` relie doublons exacts, variantes connues, groupes disponibles et candidats perceptuels. Il ne prouve pas une indépendance par parcelle.
- `annotation_status=source_annotation`, `review_status=not_reviewed`, `label_final=null` : aucune validation AgroPilot ou agronomique n'est inventée. `consent_training=null` n'est pas un consentement applicatif ; les usages des sources publiques relèvent de leurs conditions propres.
- `split=unassigned` : aucun partage aléatoire n'est présenté comme un test terrain. `domain=in_domain` décrit le périmètre annoté des sources, sans validation de chaque photo.

Pour ajouter une source/culture : ajouter un adaptateur dans `unified_sources.py`, fournir les mêmes champs avec vérification des empreintes et de la licence, ajouter uniquement de nouveaux IDs à `taxonomy.json`, puis produire `v2` (ou une version suivante). Ne jamais renuméroter les classes, modifier une version livrée ou utiliser un hash de contenu comme seule identité d'annotation. Les origines contradictoires doivent rester auditables. Les scripts sont des outils hors ligne ; l'API et les modèles actifs ne sont pas modifiés.

## Qualité et suite de la phase 2

Le décodage intégral et les dimensions sont contrôlés. Une image illisible bloque la construction ; elle doit être examinée et son exclusion documentée dans une future entrée source, sans effacer l'original. Ce contrôle ne remplace pas une revue de flou, de feuille visible ou d'utilisabilité.

Les doublons exacts sont regroupés sur les empreintes source **ou** formatée ; tous les membres d'un groupe avec plusieurs classes sont exclus de `primary`. Le dHash 64 bits signale les paires couleur distantes d'au plus 4 bits. Ces paires sont des **candidats à revoir**, pas une preuve de doublon. Elles sont conservées ensemble pour empêcher un futur découpage de les disperser. Le dHash n'est pas invariant aux rotations/recadrages ; compléter la recherche et la revue avant de figer les splits.

La phase 2 reste ouverte : revue des candidats et de l'utilisabilité, images hors domaine, métadonnées de parcelle/session, test terrain indépendant figé, découpage reproductible et évaluation DVC/stockage privé restent à réaliser. Les distributions sources sont déséquilibrées ; aucune augmentation ou duplication artificielle n'est ajoutée. Éviter d'interpréter les volumes comme une représentativité du Gabon.

## Kaggle

Le dossier versionné est techniquement lisible comme entrée d'un notebook, avec des chemins relatifs et un CSV sans dépendance spécifique. Exemple après attachement autorisé du corpus :

```python
import sys
from pathlib import Path

root = Path('/kaggle/input/<dataset-slug>')  # dossier contenant primary.csv
sys.path.insert(0, str(root))
from kaggle_loader import load_samples

samples = load_samples(root, crop='cassava', recommended_use='development')
# samples fournit image_path, class_id et toutes les métadonnées CSV.
# Pour un classifieur limité au manioc, créer une correspondance locale
# {class_id_global: indice_local} sans renuméroter la taxonomie publiée.
# Définir/valider les splits de phase 2 avant d'entraîner ou d'évaluer.
```

Avant tout téléversement, confirmer les droits d'utilisation et de redistribution de Cassava auprès des [règles de la compétition](https://www.kaggle.com/competitions/cassava-leaf-disease-classification/rules). L'archive locale ne contient pas de licence permettant de conclure à une redistribution libre. Le champ reste `competition_terms_unverified`. Les sources maïs ont leurs propres conditions, dont CC BY-SA 3.0 pour PlantVillage et CC BY 4.0 déclarées pour PlantDoc/TARI ; le lot Mendeley déclare CC BY 4.0. Conserver les attributions et examiner la compatibilité des conditions avant de choisir une licence de dataset globale. Aucun `dataset-metadata.json` prêt à publier avec une licence supposée n'est fourni.

Après clarification des droits, préparer les métadonnées selon la [documentation Kaggle officielle](https://github.com/Kaggle/kaggle-api/blob/main/docs/datasets_metadata.md), avec l'identifiant du compte réel et les conditions adaptées. Une autre voie consiste à attacher l'archive compétition directement au notebook Kaggle et à y reconstruire la sélection Cassava, selon les droits accordés. Aucune publication n'a été lancée.
