# Corpus maïs unifié

Les sources sont les dépôts officiels [Cropped PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) et [PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset). Les scripts utilisent des révisions Git fixes et vérifient le SHA-1 du blob Git ainsi que le SHA-256 du fichier téléchargé. L’inventaire PlantVillage est obtenu par sous-arbres pour éviter la troncature de l’arbre récursif GitHub.

## Assemblage du 3 décembre 2026

| Source | Fichiers récupérés | Révision |
| --- | ---: | --- |
| PlantDoc, train et test maïs | 376 | `5467f6012d78d1c446145d5f582da6096f852ae8` |
| PlantVillage, maïs couleur | 3 852 | `7f7ecc7e1eaca78107e3affe7cb5abd9427e139a` |
| PlantVillage, maïs niveaux de gris | 3 852 | même révision |
| PlantVillage, maïs segmenté | 3 852 | même révision |
| TARI/Zenodo, maïs sain déjà collecté | 53 | DOI `10.5281/zenodo.17085836`, version 1 |
| Total | 11 985 | |

Les variantes PlantVillage correspondent à 3 852 identifiants d’image. Le manifeste complet conserve tous les fichiers. La sélection couleur `primary.jsonl` compte 4 274 enregistrements. Quatre doublons exacts supplémentaires sont présents, dont trois groupes dont les annotations source se contredisent. Les six enregistrements de ces trois groupes sont exclus de la sélection couleur et le quatrième doublon est représenté une seule fois.

| Classe commune | Sélection couleur |
| --- | ---: |
| `gray_leaf_spot` | 578 |
| `common_rust` | 1 192 |
| `northern_leaf_blight` | 985 |
| `healthy` | 1 214 |
| `leaf_blight_unspecified` | 189 |
| `rust_unspecified` | 116 |

Le rapport local contient les identifiants des conflits et les empreintes des manifestes. L’intégrité source, les dimensions et le mode RGB des fichiers formatés sont vérifiables avec `verify_maize.py`.

## Stockage local

- `maize-sources/plantdoc/` contient les originaux maïs des dossiers train et test et leur inventaire. Les noms locaux sont les empreintes Git pour accepter sur Windows les noms source contenant des caractères réservés.
- `maize-sources/plantvillage/` conserve les chemins originaux, les trois variantes et les métadonnées des auteurs.
- `maize-unified/images/` contient les images formatées. `manifest.jsonl` et `manifest.csv` décrivent tous les fichiers. `primary.jsonl` contient la sélection couleur avec exclusion des doublons exacts et des conflits d’étiquette. `report.json` donne les volumes et les conflits détectés.
- Le maïs sain TARI/Zenodo du lot `public-phase1` est ajouté au même format.

Les images et inventaires volumineux restent locaux et sont exclus de Git et du contexte Docker. Les scripts et ce document permettent de reconstruire le corpus.

## Construction

Depuis `backend/`, utiliser le Python de l’environnement du projet.

```powershell
.venv/Scripts/python.exe scripts/datasets/download_plantdoc.py
.venv/Scripts/python.exe scripts/datasets/download_plantvillage.py
.venv/Scripts/python.exe scripts/datasets/assemble_maize.py
.venv/Scripts/python.exe scripts/datasets/verify_maize.py
```

Les téléchargements reprennent les fichiers déjà présents après contrôle d’intégrité. Une erreur de téléchargement ou de décodage bloque la production d’un inventaire complet.

## Format et classes

Chaque image est orientée selon les métadonnées EXIF, convertie en RGB, redimensionnée proportionnellement et complétée par des marges à 256 × 256 pixels, puis enregistrée en JPEG qualité 95. Les fichiers sources conservent leurs octets d’origine. Les manifestes incluent l’origine, le chemin, la révision, l’étiquette source, l’étiquette commune, la licence, la variante, le regroupement disponible, les dimensions et les deux empreintes avant et après transformation.

| Source | Étiquette source | Étiquette commune |
| --- | --- | --- |
| PlantVillage | Cercospora leaf spot / Gray leaf spot | `gray_leaf_spot` |
| PlantVillage | Common rust | `common_rust` |
| PlantVillage | Northern Leaf Blight | `northern_leaf_blight` |
| PlantVillage et TARI | Healthy | `healthy` |
| PlantDoc | Corn Gray leaf spot | `gray_leaf_spot` |
| PlantDoc | Corn rust leaf | `rust_unspecified` |
| PlantDoc | Corn leaf blight | `leaf_blight_unspecified` |

Les libellés larges PlantDoc ne déterminent pas l’espèce de pathogène. Ils restent disponibles pour une annotation plus précise. Les doublons exacts conservent leurs traces de provenance et reçoivent `duplicate_of`. Un même fichier avec plusieurs étiquettes différentes est exclu de `primary.jsonl` jusqu’à revue. Les variantes grises et segmentées restent dans le manifeste complet. La variante couleur constitue le choix initial dans `primary.jsonl`.

## Licences et évaluation

PlantDoc déclare CC BY 4.0. Les auteurs décrivent une collecte d’images sur Internet. L’attribution et la licence déclarées par le dépôt restent attachées à chaque fichier. PlantVillage déclare CC BY-SA 3.0 dans sa fiche officielle. Le lot TARI est sous CC BY 4.0. Chaque source conserve sa licence dans le corpus assemblé. [Licence PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset/blob/master/LICENSE.txt) · [Fiche PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset/blob/master/README_HF.md) · [TARI](https://zenodo.org/records/17085836).

Les annotations sont celles des sources. Les identifiants de parcelle et de feuille absents restent inconnus. Le champ `split` reste vide et le découpage original PlantDoc est conservé séparément. Avant de fixer une évaluation, il faut rechercher les doublons visuels et respecter les groupes de feuille ou de prise de vue disponibles. PlantVillage conserve son usage prévu de pré-entraînement. Les métriques terrain doivent provenir d’un jeu indépendant.

Le fichier de regroupement PlantVillage téléchargé est conservé. Les identifiants de feuille non retrouvés pour les images de maïs restent vides. `derivative_group_id` relie les trois variantes partageant le même identifiant d’image PlantVillage, et `duplicate_group_id` relie les fichiers source strictement identiques. Ces groupes doivent rester ensemble lors du découpage. Ils ne prouvent pas qu’aucune autre vue de la même feuille n’existe.

Le rapprochement des variantes utilise le libellé de classe et le nom de prise de vue après retrait du préfixe UUID et du suffixe de segmentation. Il produit 3 851 groupes conservateurs, dont un groupe contenant deux entrées dans chacune des trois variantes. Les préfixes UUID de certaines images de rouille diffèrent entre les variantes, ce qui empêche de les utiliser seuls pour ce rapprochement.
