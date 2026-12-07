# Phase 2 — évaluation du versionnement et du stockage

Évaluation du 3 décembre 2026, limitée aux datasets ; aucune modification de l'API ou de l'infrastructure ni aucun envoi de données.

## État et choix local appliqué

Les versions sont des dossiers immuables `backend/datasets/agropilot-unified/v1`, puis `v2`. Les constructeurs refusent l'écrasement, le manifeste garde la provenance et les exclusions, le fichier de release garde les empreintes des entrées et sorties et l'archive dispose de sa somme SHA-256. `v2` conserve les partitions, leur distribution par classe/source et un inventaire figé du test public. Les sources et images sont exclues de Git et du contexte Docker. Les scripts, décisions de contrôle visuel et documentation sont prévus pour le suivi Git ; aucun commit ou push n'a été fait durant cette tâche.

Cette approche permet la reconstruction et l'audit local sans nouvelle dépendance. Elle consomme plusieurs copies des images et ne fournit pas de synchronisation distante ou de restauration distante testée. Elle n'assure pas à elle seule une sauvegarde.

## DVC

La [documentation officielle](https://doc.dvc.org/start) décrit les fichiers de suivi légers associés à Git, le cache de contenus et les commandes `add`, `push`, `pull`. DVC correspond au besoin futur de partager des versions volumineuses et de relier données, code et expériences. Le [stockage S3 et compatible S3](https://doc.dvc.org/user-guide/data-management/remote-storage/amazon-s3) peut servir de remote, avec configuration d'endpoint et d'identifiants propre à l'environnement.

**Conclusion d'évaluation :** DVC est adapté au partage des prochains essais ; son adoption n'est pas nécessaire pour créer le présent découpage local. Il n'est pas installé dans l'environnement inspecté. Ne pas l'ajouter aux dépendances d'inférence de l'API. Prévoir un environnement d'outillage séparé et un essai isolé `add → push → pull → contrôle des SHA-256`, avec une image autorisée, avant de migrer le suivi du corpus. Ne pas générer manuellement un faux fichier `.dvc` ou prétendre avoir effectué cet essai. L'installation et l'essai n'ont pas été faits ici.

## Stockage objet privé

La phase 1 documente un stockage applicatif privé et ses essais d'intégration ; cela ne prouve pas la présence d'un dépôt de versions ML séparé. Pour le corpus, un préfixe ou bucket privé dédié séparerait originaux immuables, manifests et releases ; limiter les droits de lecture/écriture, conserver les attributions et n'accorder que des accès temporaires autorisés. Les exports applicatifs avec consentement doivent rester séparés des sources publiques.

Un remote privé est préférable pour les photos terrain à venir. Vérifier la capacité, les coûts, le versionnement objet, le retrait du consentement et une restauration réelle avant adoption. Aucun secret ne doit entrer dans Git ou dans un bundle Kaggle. Les droits Cassava n'étant pas confirmés, aucune copie du corpus n'est envoyée vers un nouveau service durant cette étape. Les paramètres réels du bucket et les frais n'ont pas été revalidés ; aucune infrastructure n'est provisionnée.

**Décision appliquée :** releases locales et archives avec empreintes pour ce lot public de développement ; DVC + remote privé évalués et retenus comme option de synchronisation à valider par essai isolé avant partage d'équipe. L'évaluation est réalisée ; l'installation, le stockage distant du dataset et la restauration distante restent non réalisés. Le porteur du projet a ensuite reporté la collecte et le test terrain à la V2 du produit : ils ne bloquent plus le MVP. La phase 2 reste ouverte pour la revue d'utilisabilité et le complément hors domaine, selon la checklist actualisée.
