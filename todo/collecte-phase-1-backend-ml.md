# Phase 1 — Collecte du manioc et du maïs

## Fiche terrain

1. Avant la prise de vue, expliquer l’usage des photos et recueillir séparément l’accord pour le diagnostic et l’autorisation de réutiliser les images pour l’entraînement. Consigner la version de l’information présentée, la date et la référence de l’accord. Pour une image externe, conserver l’auteur, la source, la version et la licence applicable.
2. Attribuer des identifiants stables à la parcelle, à la visite et au plant. Noter la culture, la date, la localité à précision communale, le modèle de l’appareil et, si elle est connue, la variété. Conserver les preuves nominatives à accès restreint et éviter les visages, coordonnées précises et autres identifiants dans les exports.
3. Photographier la même feuille en lumière naturelle diffuse. Prendre trois vues nettes et centrées, de face, en oblique et du revers. Garder un identifiant différent pour chaque image et conserver l’identifiant commun du plant. Enregistrer le stade et les symptômes visibles. Recueillir aussi des plants sans symptômes apparents.
4. Contrôler le flou, la surexposition et le cadrage avant de quitter la parcelle. Faire examiner chaque image avec les observations associées par un technicien agricole. Enregistrer sa référence, la date, sa décision et la version du référentiel. Une suspicion ou un désaccord reste en attente de confirmation.
5. Conserver la sortie originale du modèle et la correction utilisateur comme traces distinctes. Renseigner `label_final` uniquement après revue technique. Une image devient candidate après validation de l’étiquette, identification de la parcelle et vérification du droit de réutilisation. Un refus, une absence d’accord ou un retrait exclut l’image de l’export soumis au consentement.

Le [cadrage de phase 0](cadrage-phase-0-backend-ml.md) fournit les classes initiales à présenter au technicien. Prévoir une décision « indéterminé » ou « hors référentiel » lorsqu’aucune classe ne convient. Ces décisions restent disponibles pour la revue. Les vues d’un même plant ou d’une même parcelle devront rester ensemble lors du découpage.

## Sources publiques et annotation

| Source | Adéquation et conditions d’usage |
| --- | --- |
| Cassava Leaf Disease Classification | Données collectées en Ouganda, adaptées à une comparaison externe sur le manioc. La page officielle des règles n’a pas fourni de texte exploitable pendant la consultation. Archiver les conditions exactes de l’édition 2020 et confirmer l’autorisation pour l’usage prévu avant tout import. [Kaggle, données](https://www.kaggle.com/competitions/cassava-leaf-disease-classification/data) · [Règles](https://www.kaggle.com/competitions/cassava-leaf-disease-classification/rules) |
| Cropped-PlantDoc | Le dépôt affiche CC BY 4.0. L’article documente des photos collectées sur Internet. Vérifier la provenance et les droits des images retenues avant intégration. La variété visuelle peut compléter des exemples de maïs après rapprochement des classes et revue des annotations. [Dépôt](https://github.com/pratikkayal/PlantDoc-Dataset) · [Article](https://arxiv.org/abs/1911.10317) |
| PlantVillage | La version de l’auteur indique CC BY-SA 3.0. Réserver cette source au pré-entraînement après vérification des conditions applicables au modèle issu de ce pré-entraînement. [Fiche du jeu](https://huggingface.co/datasets/mohanty/PlantVillage) |
| Label Studio Community Edition | Le stockage local et l’export JSON documentés conviennent à un essai privé avec une tâche par image. L’essai doit vérifier la liaison à l’identifiant source, la liste fermée par culture, la conservation de l’auteur et de la date de revue et l’exclusion des tâches incomplètes. L’outil reste à essayer sur un lot réel. [Stockage local](https://labelstud.io/guide/storage_local) · [Export](https://labelstud.io/guide/export) |

## État du backend applicatif

L’API NestJS dispose d’un schéma Prisma PostgreSQL, d’une migration initiale et d’un stockage S3 avec lecture signée. FastAPI reste le service d’inférence. Le test d’intégration de phase 0 apporte une preuve de fonctionnement du parcours neuf. L’existence de données MongoDB historiques, leur reprise et une restauration de sauvegarde restent à établir.

L’API garde la culture normalisée, le classement et les probabilités brutes du diagnostic. Elle conserve une correction éventuelle dans le retour utilisateur. Les probabilités antérieures à la migration restent absentes lorsque la sortie originale est indisponible.

- Le propriétaire enregistre ou retire son accord via `PATCH /api/v1/diagnosis/:id/training-consent` avec `consent_training` et `notice_version`. Le serveur enregistre la date de cette décision.
- Un compte habilité avec le rôle `technician` consulte la photo consentie avec parcelle via `GET /api/v1/admin/diagnosis/:id/training-review`, puis enregistre `label_final` par `PATCH` sur la même route. Le serveur contrôle l’étiquette par culture et conserve l’auteur et la date de revue.
- Un compte `admin` exporte jusqu’à 100 candidats via `GET /api/v1/admin/export-training-data`. Passer `next_cursor` via `?after=` jusqu’à une valeur nulle. Les URL d’image sont signées pour cinq minutes. Le retrait d’un accord exclut la photo des exports suivants. Les liens déjà émis restent utilisables jusqu’à expiration.
- Les diagnostics antérieurs à la migration commencent sans autorisation d’entraînement ni étiquette technique. Les sept photos trouvées dans le répertoire local historique `backend/uploads` restent hors corpus. Leur parcelle, leurs droits d’usage et leur annotation ne sont pas établis.

## Vérifications du 2 décembre 2026

| Contrôle | Résultat |
| --- | --- |
| Compilation et tests unitaires Python | 25 tests passés. |
| `scripts/verify_models.py --image /tmp/agropilot-phase0-blue.png --crop manioc` dans le conteneur ML | Trois modèles réels disponibles. Image bleue classée `unknown`, score de santé nul. |
| Génération Prisma, build TypeScript et intégration sur schéma temporaire du Neon configuré | Migrations appliquées. Inférence réelle, probabilités d’origine conservées, refus des accès non habilités, revue technicien, export autorisé, retrait du consentement et échec de lecture après suppression S3 vérifiés. |
| Sauvegarde et restauration sur le même Neon | `pg_dump` et `psql` 18 opérés sur deux schémas temporaires. Données synthétiques restaurées, jointure préservée et relation invalide refusée. Les deux schémas ont été supprimés. |
| Inventaire en lecture seule du schéma applicatif configuré | Zéro utilisateur, culture, diagnostic et retour dans Neon. Aucune sauvegarde MongoDB ni volume Docker Mongo identifié dans le périmètre inspecté. |
| Migration sur le schéma Neon configuré | Migration additive appliquée après l’inventaire. Colonnes de probabilités, accord, étiquette et parcelle vérifiées. Le schéma temporaire d’intégration a été supprimé. |
| Références résiduelles et CI | Aucun usage MongoDB, Beanie ou Motor dans le périmètre actif inspecté. Le job GitHub Actions vérifie désormais le schéma Prisma et la compilation NestJS. Le workflow reste à exécuter sur GitHub. |

Pour restaurer une sauvegarde applicative, utiliser la connexion directe Neon, un client `pg_dump` au moins de la version du serveur et une base ou branche de vérification isolée. Restaurer avec `pg_restore`, comparer les volumes et les relations avant toute bascule, puis vérifier les objets dans le stockage séparé. L’essai synthétique valide la restauration PostgreSQL et les contraintes sur une cible isolée. Une restauration complète avec les données applicatives et les objets privés reste à vérifier.

## Périmètre MVP adapté à la demande du porteur du projet

Le 2 décembre 2026, le porteur du projet a demandé de terminer la phase 1 avec les données publiques disponibles, avant les situations terrain. La collecte initiale utilise donc des images publiées sous licence et leurs annotations source. Les annotations source sont conservées comme telles dans les manifestes, avec auteur, version, empreinte et licence. Les parcelles, plants et sessions absents des sources restent inconnus. Le protocole terrain ci-dessus reste applicable aux futures collectes. Les images publiques servent au développement et à l’amorçage du corpus. Leurs lacunes de groupement doivent être traitées avant de figer le test indépendant en phase 2.

Le [lot public et ses manifestes](../backend/datasets/public-phase1/README.md) contient 59 images sous licence CC BY 4.0, soit six images de manioc Mendeley (bactériose et mosaïque) et 53 images de maïs sain TARI/Zenodo. L’agent principal a vérifié indépendamment le décodage des 59 fichiers, leur empreinte SHA-256 et la présence de la licence dans les manifestes. Ce lot d’amorçage devra être complété pour couvrir les classes maladie du maïs et les autres classes manioc avant l’évaluation. Il conserve les labels source avec un statut explicite de revue, sans leur attribuer une validation AgroPilot. La licence publique constitue le droit d’usage de ces images. Les photos des utilisateurs restent soumises au consentement et à la revue technique déjà implémentés.

## Vérifications complémentaires de clôture MVP

- La compilation NestJS a réussi. Le test d’intégration sur Neon et le bucket configurés a confirmé l’inférence réelle, les probabilités originales, les contrôles d’accès, le consentement et son retrait, la revue d’étiquette, l’export et la suppression des objets créés par le test. Les comptes temporaires sont nettoyés.
- Le script `backend/api/scripts/verify-restore.cjs`, lancé par `npm run backup:verify`, sauvegarde le schéma applicatif courant vers `backend/backups/`, puis restaure le dump dans un conteneur PostgreSQL 18 jetable. Il compare les volumes et les empreintes de contenu ordonnées de cinq tables. Le contrôle a réussi avec les volumes réels actuels, soit zéro utilisateur, session, culture, diagnostic et feedback. Le dump fait 14 893 octets. Le conteneur cible est supprimé après vérification. Les sauvegardes sont exclues de Git et du contexte Docker. Cet outil d’essai charge le dump en mémoire avec une limite de 256 Mo. Une écriture concurrente sur la source peut faire diverger l’inventaire et doit conduire à reprendre l’essai sur un instantané stable.
- La restauration précédente sur données synthétiques apportait une preuve avec relations. La restauration du dump courant complète cette preuve avec l’état réel de l’application. L’intégration vérifie séparément le cycle des objets privés, hors sauvegarde PostgreSQL.
- Le contrôle de santé renvoie désormais HTTP 503 si PostgreSQL ou le service ML est indisponible. Le cas normal renvoie 200. La perte de connexion PostgreSQL a été simulée au niveau du contrôleur pour vérifier le 503, puis le cas normal a été vérifié sur le service local.
- L’inventaire n’a trouvé aucune variable MongoDB active, aucun conteneur ni volume Docker MongoDB local, et aucune dépendance MongoDB, Beanie ou Motor dans les chemins actifs inspectés. L’API actuelle et les cinq tables PostgreSQL ont été vérifiées. Aucune donnée historique à reprendre n’a été identifiée dans le périmètre accessible. L’existence d’une ressource distante non configurée ne peut pas être déduite de cet inventaire.

La phase 1 est clôturée le 2 décembre 2026 pour le périmètre MVP demandé, soit l’amorçage public et le pipeline de données applicatives. Les données terrain, l’annotation AgroPilot et le test représentatif du Gabon restent suivis par les phases de qualité et d’évaluation. L’évaluation de Label Studio est documentaire et son installation n’est pas nécessaire au parcours de revue déjà disponible dans l’API.

## Extension du corpus maïs du 3 décembre 2026

À la demande du porteur du projet, tous les fichiers maïs des dépôts officiels PlantDoc et PlantVillage ont été récupérés aux révisions consignées, puis réunis avec les 53 images TARI déjà présentes. Le corpus compte 11 985 fichiers, dont les trois variantes PlantVillage. Le format commun est RGB JPEG 256 × 256, avec annotations source, licences, provenance et empreintes. La sélection couleur compte 4 274 enregistrements après exclusion des doublons exacts et des conflits identifiés. Les originaux sont conservés localement. [Format, sources et commandes de reconstruction](../backend/datasets/maize-README.md).

L’examen des droits cité plus haut décrit l’état initial de la phase 1. Cette extension utilise les licences déclarées par les dépôts auteurs, avec attribution par enregistrement. Les regroupements absents restent inconnus. La partition de données et les contrôles de similarité visuelle de la phase 2 restent à réaliser.
