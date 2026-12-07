# Phase 2 — première version du corpus unifié

Livraison locale du 3 décembre 2026, à la demande du porteur du projet. Cette étape prépare les données ; elle ne clôture pas la phase 2 et ne commence pas l'entraînement de phase 3.

## Livrables et volumes vérifiés

- Dossier : `backend/datasets/agropilot-unified/v1/`.
- Archive de transfert : `backend/datasets/agropilot-unified/v1.zip`, 1 577 309 650 octets, 33 399 fichiers. SHA-256 : `28ab3992db5dac545e234a1771511dbabee23971533ab43510db222c913e99f7`.
- 33 388 images dans le manifeste complet, incluant les variantes PlantVillage et les enregistrements exclus.
- 25 677 images couleur dans la sélection principale : 4 274 maïs et 21 403 manioc. Cette sélection n'est pas un jeu de test et conserve les annotations source non revues.
- Onze classes qualifiées par culture ; IDs stables dans une taxonomie à compléter par ajout, sans renumérotation.
- Images RGB JPEG 256 × 256, orientation corrigée, proportions conservées ; originaux intacts. Une future résolution supérieure exige de repartir des originaux.

| Classe | Sélection principale |
| --- | ---: |
| cassava:bacterial_blight | 1 090 |
| cassava:brown_streak_disease | 2 189 |
| cassava:green_mottle | 2 386 |
| cassava:healthy | 2 577 |
| cassava:mosaic_disease | 13 161 |
| maize:common_rust | 1 192 |
| maize:gray_leaf_spot | 578 |
| maize:healthy | 1 214 |
| maize:leaf_blight_unspecified | 189 |
| maize:northern_leaf_blight | 985 |
| maize:rust_unspecified | 116 |

Les sources sont PlantDoc (376 fichiers), PlantVillage (11 556 fichiers avec variantes), TARI/Zenodo (53), Cassava Kaggle 2020 (21 397) et le lot manioc Mendeley de phase 1 (6). L'archive Cassava inclut des TFRecords équivalents et une image test sans vérité terrain ; ils restent dans l'original et ne sont pas réimportés.

## Qualité et portabilité

Les doublons exacts sont recherchés sur les octets source et formatés. Les six enregistrements des trois conflits de classes maïs sont exclus de la sélection ; un autre doublon exact est représenté une fois. Les exclusions préexistantes et les variantes restent traçables.

Le dHash sur JPEG final signale 22 paires couleur distantes d'au plus quatre bits, à revoir. Ces candidats et les variantes connues partagent leur `leakage_group_id`. Le corpus complet compte 25 661 groupes, avec un groupe maximal de six enregistrements. Cette recherche ne garantit pas l'absence de vues recadrées ou tournées de la même feuille. Aucun doublon perceptuel n'est supprimé automatiquement.

Manifestes CSV/JSONL, taxonomie, répartition, candidats perceptuels, empreintes et lecteur Python sont inclus. Le lecteur portable a retrouvé 25 677 images, dont 4 274 maïs et 21 403 manioc. Le ZIP a été vérifié sur l'inventaire et les CRC. Aucun téléversement Kaggle n'a été effectué. La licence Cassava reste `competition_terms_unverified` : les droits de redistribution doivent être confirmés avant transfert. Aucune licence globale libre n'a été supposée.

## Contrôles exécutés

Depuis `backend/`, avec `.venv/Scripts/python.exe` :

| Commande / contrôle | Résultat |
| --- | --- |
| `scripts/datasets/assemble_unified.py --version v1` | Construction complète réussie, empreintes d'entrée et de sortie consignées |
| `scripts/datasets/verify_unified.py datasets/agropilot-unified/v1` | Réussi sur 33 388 images et 25 677 sélections ; décodage, mode, dimensions, empreintes, classes, exclusions, groupes et exhaustivité des paires perceptuelles |
| `scripts/datasets/package_unified.py datasets/agropilot-unified/v1` | Réussi ; ZIP de 33 399 fichiers, inventaire, CRC et SHA-256 vérifiés |
| `-m compileall -q app scripts tests` | Réussi ; script de packaging ajouté ensuite contrôlé avec `-m py_compile` |
| `-m unittest discover -s tests -v` | 32 tests réussis ; test packaging ajouté ensuite, exécuté séparément et réussi (33 tests distincts au total) |
| `scripts/verify_models.py --image tmp/unified-checks/outside-domain.png --crop manioc` | Trois modèles réels chargés ; image blanche rejetée, statut normalisé `unknown`, aucun fallback |
| Revue indépendante gpt-6.1-terra | Correctifs revus ; sur 20 jeux synthétiques, les paires perceptuelles concordent avec une recherche exhaustive |
| Diff et fichiers générés | Pas d'erreur d'espacement détectée ; corpus volumineux et ZIP exclus de Git et du contexte Docker existant |

Les tests ajoutés protègent les conflits transitifs entre annotations, la sélection exacte, la recherche perceptuelle et son contrôle indépendant, le regroupement par plante, le formatage et les images corrompues, les chemins portables, l'immutabilité des versions et le packaging avec refus de fichiers altérés.

Une première préparation a été interrompue pour corriger le calcul du hash perceptuel et les groupes par plante, puis la construction actuelle a été relancée intégralement. La suppression de `backend/datasets/agropilot-unified/.v1.interrupted/` a été refusée par le contrôle automatique (`blocked by policy`). Ce dossier temporaire reste local et n'est pas inclus dans le ZIP.

## Travail restant après la livraison initiale v1 — état historique

Les cases globales restent ouvertes : revue de l'utilisabilité et des 22 paires, recherche complémentaire de doublons, ajout d'images hors domaine, collecte des groupes parcelle/session, découpage reproductible, test terrain indépendant figé, puis évaluation DVC et stockage privé. Aucun split aléatoire n'a été substitué à ces preuves. PlantVillage conserve son usage `pretraining`. Aucune annotation agronomique ni représentativité terrain gabonaise n'est revendiquée.

[Contrat de données, reconstruction, évolution et utilisation Kaggle](../backend/datasets/unified-README.md).

## Avancement effectif de la phase 2 — version v2

Le 3 décembre 2026, le porteur du projet a demandé de commencer la phase 2 puis confirmé l'absence de photos terrain regroupées. La version `v2` ajoute donc un découpage **public de développement**, sans revendiquer un test indépendant par parcelle/session.

Le scan technique porte sur les 25 677 images couleur de `v1`, avec vérification des empreintes, décodage intégral, dimensions d'origine, dynamique et mesure conservatrice de netteté. Aucun fichier ne déclenche les seuils automatiques d'exclusion ; cela n'est pas une revue visuelle exhaustive de l'utilisabilité. Les 22 paires dHash et 22 paires DCT ont été inspectées par l'agent puis vérifiées par un sous-agent indépendant. Les 44 décisions sont enregistrées dans le dataset et dans les scripts suivables par Git. Les ressemblances incertaines sont conservées et regroupées. Parmi les images admissibles de `v1`, 18 doublons visuels sont retirés de la sélection et quatre images supplémentaires sont exclues pour conflit d'étiquette. Les étiquettes source ne sont pas réécrites.

Dix photos réelles non-feuilles provenant de scikit-image, à révision fixe et empreintes vérifiées, amorcent le hors domaine. Les droits sont documentés individuellement et les originaux conservés ; aucune licence de package n'est supposée être une licence de photo. Ce lot n'est pas représentatif d'une collecte agricole locale.

| Partition v2 | Images sélectionnées |
| --- | ---: |
| Entraînement public | 15 255 |
| Validation publique | 3 268 |
| Test public figé | 3 291 |
| Pré-entraînement PlantVillage | 3 841 |
| Validation hors domaine | 5 |
| Test hors domaine figé | 5 |
| Total | 25 665 |

Le manifeste complet compte 33 398 images, dont 7 733 exclues de la sélection principale. Les groupes connus et les candidats perceptuels restent dans une seule partition. Le test original PlantDoc est conservé ; un éventuel groupe avec contraintes incompatibles est mis en quarantaine. Le constructeur utilise une graine fixe, trie les groupes de manière stable, refuse l'écrasement et vérifie que son code n'a pas changé pendant la construction. Le test public est identifié par ses IDs et empreintes dans `test-freeze.json` ; il ne doit servir ni à l'apprentissage ni au réglage des seuils.

Les neuf classes de développement ont des exemples dans chacun des ensembles entraînement, validation et test. Les deux classes `maize:common_rust` et `maize:northern_leaf_blight` sont présentes seulement dans le pré-entraînement. Elles sont donc **absentes de la validation et du test** : ce corpus ne permet pas encore une évaluation indépendante sur les onze classes. Les proportions ciblées 70/15/15 sont appliquées aux groupes libres de développement, avec les contraintes du test source ; ce ne sont pas des proportions imposées à PlantVillage ou au lot hors domaine.

Les 41 tests backend passent, dont huit nouveaux tests phase 2. Ils couvrent le déterminisme, la conservation des groupes, les quarantaines des contraintes incompatibles, la séparation OOD/pré-entraînement/test source, les conflits perceptuels, l'exhaustivité de la recherche sur fixtures, les images plates ou altérées et la lecture par partition. La compilation Python passe. Les trois modèles réels chargent ; l'image blanche hors domaine est rejetée avec statut normalisé `unknown` et sans fallback. Aucun modèle actif ni contrat API n'a été modifié.

Le vérificateur réel `scripts/datasets/verify_phase2.py datasets/agropilot-unified/v2` a réussi sur les 33 398 images et les 25 665 sélections. Il contrôle les empreintes, le décodage, la taxonomie, les partitions CSV, les liens exacts et perceptuels, les familles et l'inventaire figé du test public. Un audit complémentaire a recalculé les mesures qualité, empreintes DCT et drapeaux de **25 687 images** (sélection v1 + dix hors domaine), sans écart avec les valeurs du manifeste. Toutes les empreintes des entrées enregistrées à la construction concordent encore après la livraison. Les classes absentes de validation et de test ont été calculées séparément : les mêmes deux classes maïs citées ci-dessus. Les résultats de cet audit sont conservés localement dans `backend/datasets/phase2-review/v2-independent-audit.json`, associé au SHA-256 du fichier de release `1d282bee84f265c00ab5a29e50746703bb2b3e0868f3c10667dbfa8040b739c3`.

Un recalcul du découpage sur les **données réelles mélangées** a retrouvé exactement l'affectation de chaque ID. Le lecteur portable a également chargé les 59 exemples de validation maïs et les cinq exemples de test hors domaine, avec IDs de maladie absents pour ces derniers. Le sous-agent a contrôlé indépendamment les manifestes : aucune fuite par groupe, empreinte ou identifiant connu, aucun déplacement du test PlantDoc parmi les sélectionnés, toutes les sources et les onze classes initiales conservées.

L'archive locale finale `backend/datasets/agropilot-unified/v2.zip` contient **33 418 fichiers**, pèse **1 633 514 519 octets** et a réussi les contrôles des empreintes d'entrée, de l'inventaire et des CRC ZIP. SHA-256 : `fe07ea7d6a88b77b95376289db719676f4bea2d7b2b5f1d35856a3df2d45c753`. Le fichier `v2.zip.sha256` est fourni à côté. Aucun fichier source, secret ou dossier de préparation n'est inclus ; seules les images formatées et les métadonnées prévues par le manifeste de release sont empaquetées.

[Format v2 et commandes](../backend/datasets/phase2-README.md) · [Évaluation DVC et stockage privé](phase-2-versionnement-stockage.md).

**La phase 2 MVP reste ouverte pour ses travaux techniques :** revue d'utilisabilité au-delà des paires détectées et complément du périmètre hors domaine. Les limites d'évaluation des deux classes maïs restent explicites. L'absence de groupes réels de parcelle/session et de test terrain ne constitue plus un blocage MVP après l'arbitrage ci-dessous. Aucun entraînement de phase 3 ni téléversement Kaggle n'a été lancé. Les restrictions de redistribution Cassava restent à confirmer.

## Arbitrage ultérieur — données terrain en V2 du produit

Le 3 décembre 2026, le porteur du projet a précisé que les données terrain pourront être récoltées pour une V2. La roadmap est adaptée : le MVP utilise le corpus public et son test public figé ; la collecte par parcelle/session, la revue terrain et le test local indépendant relèvent de la **V2 du produit**. Leur absence ne bloque plus à elle seule la clôture des phases MVP. Les autres contrôles ouverts ne sont pas validés automatiquement par ce report.

Cette V2 produit n'est pas la version technique `agropilot-unified/v2`, déjà construite sur les sources publiques. Les images, manifestes, archives, empreintes et résultats de vérification de cette release sont inchangés. Les mentions du test terrain comme condition de clôture dans les README figés et les paragraphes historiques ci-dessus reflètent l'ancien cadrage ; la [checklist actuelle](checklist-backend-ml-production.md) définit le périmètre MVP actualisé. Le test public reste un test public et aucune performance terrain n'est revendiquée.

## Complément v3 — 6 décembre 2026

La release locale `backend/datasets/agropilot-unified/v3` ajoute 18 photos Commons après revue documentaire des droits. Trois candidates ont été écartées pour clarifications de droits. Les notices d'attribution et conditions individuelles sont incluses dans `ood-commons-rights.json`. Le lot total hors domaine comporte 13 images de validation et 15 de test. Les 3 296 images du test figé v2 sont conservées, ainsi que les partitions des maladies. Les photos retenues ont été comparées par dHash et empreinte DCT à l'ensemble des 33 398 enregistrements v2 ; aucune paire sous les seuils retenus n'a été détectée. Les groupes de séries photographiques sont maintenus ensemble.

La commande `scripts/datasets/verify_phase2.py datasets/agropilot-unified/v3` a vérifié 33 416 images et 25 683 sélections. Un contrôle indépendant a vérifié les empreintes des images hors domaine, les droits renseignés et la préservation du test. Les 41 tests backend et la compilation Python ont réussi. Le script réellement utilisé pour la construction est conservé sous `scripts/datasets/build_ood_release_v3.py` et correspond à `builder_sha256` ; le constructeur `build_ood_release.py` a été renforcé après cette construction.

Une revue exploratoire reproductible de 100 images a identifié huit scènes à examiner plus en détail pour cadrage ou visibilité. Les planches et leurs identifiants sont dans `backend/datasets/phase2-review/usability-sample-100.md`. Elle ne constitue pas la revue exhaustive du corpus : les deux cases ouvertes de la phase 2 restent ouvertes. Les deux classes de maïs sans évaluation indépendante et l'absence de validation terrain demeurent des limites.

## Clôture décidée par le porteur — 7 décembre 2026

Le porteur a demandé de clôturer la phase 2 avec la meilleure sélection locale disponible afin de poursuivre vers l'entraînement. La release retenue est `backend/datasets/agropilot-unified/v8`, SHA-256 du `release.json` : `9479d7d5354d914ad4ceff6c9940607654674113e1637a89b907801cd4bd2e30`. C'est une version du corpus et non une version du produit. Le dossier local contient le manifeste, les partitions, les images, les décisions de quarantaine et les empreintes. L'ancien README intégré décrit la v2 ; les volumes ci-dessous correspondent à la sélection retenue.

Le contrôle `.venv/Scripts/python.exe scripts/datasets/verify_phase2.py datasets/agropilot-unified/v8` a réussi sur 33 416 fichiers image et 25 670 sélections : 15 247 en entraînement, 3 267 en validation, 3 287 en test public, 3 841 en pré-entraînement, 13 en validation hors domaine et 15 en test hors domaine. Les partitions contiennent les exclusions confirmées au cours de la revue. Quatre photos de racines ont été retirées du test entre v3 et v7 : le nouveau gel v7/v8 conserve la référence et les IDs retirés ; les tests historiques restent disponibles. V8 ajoute deux exclusions d'entraînement, une photo de racine et une photo portant un filigrane Alamy. Une autre photo portant un filigrane Shutterstock a aussi été exclue de la sélection. Les images exclues restent dans le manifeste et les fichiers locaux pour traçabilité.

La revue en planches a couvert 4 416 images distinctes en format réduit sur 25 655 images de domaine de la v3 ; 2 232 cas ont été signalés pour examen plus approfondi selon des critères conservateurs. Ces résultats ne sont pas une validation visuelle exhaustive ni une adjudication des étiquettes. La clôture constitue un arbitrage explicite du porteur ; elle n'affirme pas que ces contrôles sont achevés. `report.json` reste immuable et conserve le statut technique historique `phase_2_complete: false`.

Les classes `maize:common_rust` et `maize:northern_leaf_blight` sont réservées au pré-entraînement et n'ont pas de test indépendant. Les étiquettes publiques n'ont pas été revues par un agronome, les groupes réels de parcelle/session sont inconnus et les données terrain sont reportées à la V2 du produit. La redistribution Cassava demeure à confirmer ; les exclusions filigranées restent physiquement présentes et ne doivent pas être considérées comme libres de droits. Le jeu hors domaine reste petit et ne permet pas à lui seul de généraliser le taux de rejet.
