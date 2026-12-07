# AgroPilot — v2 : qualité et partitions publiques

**Cadrage actualisé le 3 décembre 2026 :** les données terrain et leur test indépendant sont reportés à la **V2 du produit**, sur instruction du porteur du projet. Le MVP poursuit ses phases sur les sources publiques et le test public figé. La V2 produit est distincte du dataset `v2` décrit ici. Le terrain ne constitue plus un critère de clôture de la phase 2 MVP ; les autres travaux de qualité encore ouverts restent à réaliser. Les README déjà inclus dans les archives immuables décrivent le cadrage au moment de leur construction. Voir la [roadmap actuelle](../../todo/checklist-backend-ml-production.md).

Cette version dérive de `v1` et prépare la phase 2. **Les données publiques sont découpées ; le test terrain indépendant est absent.** Le porteur du projet a confirmé ne pas disposer de photos terrain regroupées. Aucune indépendance par parcelle inconnue ni validation agronomique n'est inventée. Aucun entraînement n'a été lancé.

## Construction et vérification

Depuis `backend/`, avec l'environnement Python existant (Pillow et NumPy déjà disponibles) :

```powershell
.venv/Scripts/python.exe scripts/datasets/phase2_quality.py datasets/agropilot-unified/v1 datasets/phase2-review/scan-v1
.venv/Scripts/python.exe scripts/datasets/build_phase2.py --review scripts/datasets/phase2-visual-review.json
.venv/Scripts/python.exe scripts/datasets/verify_phase2.py datasets/agropilot-unified/v2
.venv/Scripts/python.exe scripts/datasets/package_unified.py datasets/agropilot-unified/v2
```

Les sorties existantes bloquent l'écrasement. Le scan est conservé séparément et n'est pas relancé si ses résultats existent déjà. Les originaux, `v1` et les annotations source sont conservés. `release.json` identifie les entrées, les scripts, les dépendances et les empreintes des fichiers de sortie. Chaque image conserve son empreinte source et formatée. Le code est contrôlé au début et à la fin de la construction pour refuser une exécution dont les scripts changent en cours de route.

Pour reconstruire depuis les sources, suivre d'abord le README de `v1`. Le lot hors domaine est décrit dans `ood-source-inventory.json` : télécharger les `source_url` fixes dans `backend/datasets/ood-sources/`, vérifier chaque `sha256`, puis conserver cet inventaire sous `inventory.json`. Les licences et attributions doivent rester attachées à chaque image. Les données volumineuses restent hors Git et hors contexte Docker.

## Nettoyage effectué et limites

Le scan couvre intégralement la sélection principale `v1` : intégrité, décodage, dimensions d'origine, contraste et variance du Laplacien sur l'image utile, hors marges. Les seuils conservateurs signalent une dimension minimale inférieure à 64 pixels, une dynamique luminance 1–99 % inférieure à 24 ou une variance du Laplacien inférieure à 8. Ils ne prouvent pas une netteté suffisante. Seules les images quasiment constantes (écart type inférieur à 1) ou de dimension minimale inférieure à 32 sont exclues automatiquement. Aucune suppression physique d'original.

Deux empreintes complémentaires sont utilisées : dHash 64 bits, rayon 4 ; empreinte DCT 8 × 8 calculée sur luminance 32 × 32, médiane hors composante DC, rayon 6. La seconde est un algorithme DCT documenté localement, sans nouvelle dépendance SciPy. Ces empreintes ne couvrent pas tous les recadrages, rotations ou vues d'une même feuille. La recherche ne remplace pas une validation terrain.

`visual-qc-decisions.json` conserve les décisions de contrôle visuel par l'agent sur les paires détectées. Ce n'est ni une revue humaine ni une adjudication des maladies. Les doublons visuels confirmés de même classe ne conservent qu'un représentant admissible ; les groupes de doublons avec annotations contradictoires sont exclus entièrement jusqu'à revue spécialisée. Une ressemblance incertaine reste disponible, mais les images sont affectées au même groupe pour le découpage. Les variantes et exclusions initiales restent dans le manifeste complet.

Le petit lot hors domaine comprend dix photos réelles non-feuilles. Il sert à amorcer les parcours de rejet. Il est trop petit et trop éloigné des prises de vue agricoles pour mesurer un taux de rejet en production ; compléter par sols, mains, outils, autres cultures et situations locales avant évaluation. Les photos synthétiques des tests logiciels ne sont pas ajoutées au corpus.

## Partitions et fichiers

Les chemins des JPEG RGB 256 × 256 restent relatifs. `manifest.csv/jsonl` contient tous les enregistrements, `primary.csv/jsonl` seulement les images admissibles. `exclusion_reasons` explique les retraits ; `qc_review_status` distingue l'écran automatique du contrôle visuel de l'agent. `review_status` et `label_final` conservent leur signification d'annotation agronomique, sans validation ajoutée.

| Fichier | Usage |
| --- | --- |
| `train.csv` | Apprentissage sur les sources publiques de développement |
| `validation.csv` | Réglage des choix et seuils de développement |
| `test.csv` | Évaluation publique figée, à ne pas utiliser pour entraîner ou régler les seuils |
| `pretrain.csv` | PlantVillage et familles liées, réservées au pré-entraînement |
| `ood_validation.csv` | Petit lot non-feuilles pour préparer le rejet |
| `ood_test.csv` | Petit lot non-feuilles figé, distinct du réglage |
| `distribution.csv` | Répartition effective par partition, classe et source |
| `test-freeze.json` | IDs, empreintes d'images et groupes du test public figé |
| `report.json` | Volumes, exclusions, classes manquantes et limites |

La cible de découpage des groupes publics libres est 70 % entraînement, 15 % validation, 15 % test, avec graine fixe `agropilot-phase2-public-v1`. Les groupes existants, les liens perceptuels conservateurs et les métadonnées connues feuille/plante/parcelle/session restent ensemble. Le test source PlantDoc reste dans le test. PlantVillage ne sert pas à l'évaluation publique ; un groupe qui met ces contraintes en conflit est exclu avec `conflicting_split_constraints`. Les données hors domaine ne sont pas ajoutées comme une maladie : `class_id=null` et partitions dédiées.

Le tri des groupes et les affectations sont reproductibles et indépendants de l'ordre d'entrée. Les groupes et le test PlantDoc imposé font varier les proportions effectives. Une petite strate peut ne pas avoir de validation ou de test. Les classes maïs `common_rust` et `northern_leaf_blight`, provenant ici de PlantVillage, ne disposent donc pas d'évaluation de développement indépendante. Consulter la répartition réelle avant toute comparaison. Le découpage repose sur les groupes disponibles ; les parcelles/sessions absentes restent inconnues. Ce découpage public ne peut pas satisfaire le critère « test terrain indépendant ».

## Lecture locale ou sur Kaggle

Après extraction du ZIP ou attachement autorisé du corpus :

```python
from pathlib import Path
import sys

root = Path('/kaggle/input/<dataset-slug>')  # dossier contenant primary.csv
sys.path.insert(0, str(root))
from kaggle_loader import load_samples

train = load_samples(root, split='train')
validation = load_samples(root, split='validation')
test = load_samples(root, split='test')
pretrain = load_samples(root, split='pretrain')
ood_test = load_samples(root, split='ood_test', domain='out_of_domain')
```

Le lecteur filtre les images hors domaine par défaut et ne convertit pas leur ID absent en classe de maladie. Pour un modèle limité à une culture, créer une correspondance locale des `class_id` globaux vers des indices contigus, sans renuméroter la taxonomie publiée.

Les restrictions par source de `v1` continuent de s'appliquer, notamment Cassava Kaggle `competition_terms_unverified`, PlantVillage CC BY-SA 3.0 et les attributions des autres sources. Aucune licence globale libre n'est déclarée et aucun téléversement n'est effectué. Confirmer les droits de redistribution avant un transfert sur Kaggle. Les partitions sont techniquement portables, mais aucune exécution dans un notebook Kaggle n'est revendiquée.
