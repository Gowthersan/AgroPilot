# Lot public provisoire — phase 1

Corpus public d’amorçage destiné au développement, à l’essai de l’import et de l’annotation : six images de manioc et 53 images de maïs sain. Ces images ne sont pas un jeu de test terrain gabonais et ne constituent pas une validation agronomique locale. Les étiquettes rapportent les noms donnés par les sources ; elles n’ont pas été validées par un technicien AgroPilot. Aucun identifiant de parcelle, de plant ou de visite n’a été inventé. Sans information sur les groupes de collecte, il est impossible de garantir une séparation indépendante par parcelle.

## Manioc

Divyanth, L. G., Soni, P. et Machavaram, R. (2021), *Cassava Leaf Disease Dataset*, version 1, DOI [10.17632/3832tx2cb2.1](https://doi.org/10.17632/3832tx2cb2.1), [fiche et licence](https://data.mendeley.com/datasets/3832tx2cb2/1), CC BY 4.0 ([texte](https://creativecommons.org/licenses/by/4.0/)). Images de champs commerciaux au Tamil Nadu, Inde, redimensionnées à 512 × 512 par la source ; les octets téléchargés n’ont subi aucune modification ici. CBB et CMD sont les libellés source ; les noms de fichier seuls ne prouvent pas une validation agronomique individuelle. Les six sommes SHA-256 concordent avec les métadonnées Mendeley. Licence déclarée par le déposant ; conserver l’attribution et vérifier d’éventuels droits tiers avant diffusion.

## Maïs

Tanzania Agricultural Research Institution (2025), *Image dataset of healthy and pathogen-affected maize leaves with suggested control measures*, version 1, DOI [10.5281/zenodo.17085836](https://doi.org/10.5281/zenodo.17085836), [fiche et licence](https://zenodo.org/records/17085836), CC BY 4.0 ([texte](https://creativecommons.org/licenses/by/4.0/)). Données recueillies en Tanzanie dans le cadre du projet EWA-BELT. Les images extraites de l’archive « ZEAMX_healthy leaves.zip » portent le libellé source « healthy ». Leur statut sanitaire n’est pas revérifié ici. Aucune modification des fichiers extraits. Conserver l’attribution et vérifier d’éventuels droits tiers avant diffusion.

## Usage et traçabilité

Les manifestes identifient les fichiers, les étiquettes d’origine et leurs empreintes SHA-256. `source_group` est le jeu de données, et ne représente pas une parcelle ; `plot_id`, `plant_id`, `label_final` et la revue technicien restent inconnus ou absents. Ne pas utiliser ces éléments comme validation clinique, agronomique ou preuve de performance. L’examen des sources Kaggle, PlantDoc, PlantVillage et Label Studio reste distinct de cet échantillon ; voir le protocole de collecte de phase 1.

## Examen documentaire complémentaire

- [Cassava Leaf Disease Classification 2020, Kaggle](https://www.kaggle.com/competitions/cassava-leaf-disease-classification/data) : pertinent pour le manioc photographié en Ouganda, mais [les règles du concours](https://www.kaggle.com/competitions/cassava-leaf-disease-classification/rules) n’ont pas fourni de texte lisible à cette consultation ; les conditions de réutilisation n’ont pas été confirmées. Aucun fichier de cette édition n’a été importé.
- [PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) : dépôt annonçant CC BY 4.0 ; [article des auteurs](https://arxiv.org/abs/1911.10317) décrit des images collectées sur Internet. Une licence déclarée pour le dépôt ne permet pas à elle seule de vérifier les droits de chaque photo tierce. Aucun fichier importé sans cette vérification et rapprochement des classes.
- [PlantVillage par Mohanty](https://huggingface.co/datasets/mohanty/PlantVillage) indique CC BY-SA 3.0. Réserver au pré-entraînement selon le cadrage existant après examen des obligations de partage à l’identique et de leurs effets éventuels ; éviter de supposer leur application ou non aux poids du modèle. Aucun fichier importé ici.
- [Label Studio : stockage local](https://labelstud.io/guide/storage_local) et [export](https://labelstud.io/guide/export) documentent des possibilités utiles pour l’annotation. Faisabilité documentaire seulement : vérifier en pratique une tâche par image, lien au fichier source, liste fermée par culture, auteur et date, décisions indéterminées et exclusion des tâches incomplètes. Aucune installation, revue humaine ni validation d’export n’ont été réalisées dans ce lot.
