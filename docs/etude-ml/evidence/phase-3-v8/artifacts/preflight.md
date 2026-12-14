# Benchmark privé AgroPilot V8

Le 12 décembre 2026, à partir de la révision `25d49100f1c0e0047b978191caa56f77c912a525`, la phase 3 reprend le benchmark V7 sur le corpus V8. Le contrat de livraison couvre le run Kaggle GPU, la lecture des résultats, le téléchargement des trois poids et leur rechargement local. Le test figé et la calibration restent réservés à la phase 4.

1. Vérifier les partitions de la release V8 et la couverture des images nécessaires.
2. Démarrer un notebook privé sur Tesla T4 avec le runner V7, ses poids ImageNet, ses augmentations, ses hyperparamètres et ses trois graines.
3. Vérifier les artefacts transférés, les comparer à la V7 sur les mêmes images de validation, puis enregistrer les poids dans le dossier local des expériences.

## Revue des risques

- L’archive d’images ouvertes V7 contient l’image PlantDoc exclue en V8. Le lanceur suit exclusivement les manifestes V8 vérifiés par empreinte. La source officielle Kaggle fournit Cassava.
- Les deux versions ont la même validation, mais l’écart entre leurs scores ne mesure pas un gain généralisable. Les faibles effectifs maïs et la variabilité entre graines restent pertinents.
- La première exécution Kaggle s’est arrêtée au montage du dossier temporaire. La version suivante crée explicitement le parent et vérifie les tailles de partitions avant d’appeler le runner.

## Tests locaux

- Audit des manifestes et des 335 JPEG ouverts sélectionnés en V8. Les 3 267 lignes du manifeste de validation sont identiques octet pour octet. L’entraînement passe de 15 249 à 15 247 images.
- Exécution CPU de fumée avec deux images par classe dans chaque partition. Le lanceur a traité 36 images et produit le rapport.
- Injection d’une empreinte de release altérée. Le runner a quitté en erreur avec `Release fingerprint mismatch`.

[Exécution Kaggle corrigée](https://www.kaggle.com/code/morelmintsa/agropilot-phase-3-v8?scriptVersionId=381777398)
