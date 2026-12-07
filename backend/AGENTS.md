# AGENTS.md - Backend AgroPilot

## Périmètre

- Ce dossier contient l'API FastAPI, PostgreSQL, l'inférence ML et les intégrations externes.
- Préserver la séparation `routes -> services -> models/inference`.
- Les routes valident et délèguent; la logique métier reste dans les services.
- Les téléchargements de modèles sont manuels. Aucun modèle ne doit être téléchargé au démarrage de l'API.

## Persistance

- L’API applicative NestJS utilise PostgreSQL via Prisma. FastAPI assure l’inférence. Vérifier l’inventaire des données historiques avant toute reprise ou suppression d’une ressource MongoDB.
- Lors de la reprise, préserver les contrats API et préparer le schéma relationnel, les migrations versionnées et la vérification des données existantes. Valider la couche d’accès Python avant d’ajouter une dépendance.

## Observabilité obligatoire

- Toute route HTTP doit être couverte par `RequestLoggingMiddleware`.
- Tout nouveau service dans `app/services/` doit utiliser `@instrument_service`.
- Journaliser explicitement les étapes externes ou longues: base de données, stockage, modèle ML et API tierce.
- Chaque opération doit produire un événement de succès ou d'échec et sa durée.
- Propager et retourner `X-Request-ID` afin de corréler client, route et service.
- Ne jamais logger un mot de passe, JWT, secret, clé API, image brute ou corps de requête sensible.
- Une erreur technique détaillée va dans les logs et `/api/v1/health`; la réponse utilisateur reste concise et exploitable.

## Modèles ML

- Valider la présence de tous les artefacts avant de charger un modèle.
- TensorFlow SavedModel exige `saved_model.pb` et `variables/`.
- Hugging Face local exige `config.json`, `preprocessor_config.json` et les poids.
- Le fallback mock ne doit jamais être présenté comme un diagnostic réel ou comme une culture saine.
- Toute sortie d'un modèle réel doit être transmise au LLM avec sa confiance et son statut
  de fiabilité; le LLM doit conserver l'incertitude et ne jamais changer la prédiction.
- Pour un classifieur multi-cultures, conserver les probabilités originales, filtrer la
  décision sur les classes de la culture déclarée et exposer aussi le classement global,
  la masse de probabilité de la culture et les probabilités brutes dans `model.raw_output`.
- Les logs `model.inference.completed` doivent inclure les prédictions sélectionnées et
  `model_output` afin qu'une sortie hors domaine soit vérifiable sans ambiguïté.
- Chaque diagnostic réussi doit produire un événement serveur `diagnosis.response` après
  construction de la réponse, avec les mêmes champs JSON que le client Expo: `diagnosis_id`,
  `crop`, `model`, `advisor`, `prediction`, `analysis`, `decisions` et `warnings`.
- Le chat utilisateur doit passer par une route authentifiée du backend. La clé NVIDIA ne
  doit jamais être exposée au client; seuls l'historique borné et le contexte agricole utile
  sont transmis au fournisseur.
- Une sortie mock ne doit jamais être envoyée au LLM comme si elle provenait d'un modèle réel.
- Une classe `unknown`/`invalid`, une confiance insuffisante ou un fallback doit produire un statut `unknown`, un score de santé nul et une demande de nouvelle photo.
- Après toute modification ML, exécuter `python scripts/verify_models.py` et au moins une inférence sur une image hors domaine.

## Qualité et vérification

- Utiliser Python 3.11+, les types explicites et les API async pour les entrées/sorties.
- Ajouter ou mettre à jour les tests pour chaque comportement modifié.
- Vérifier au minimum:

```bash
python -m compileall app scripts tests
python -m unittest discover -s tests -v
python scripts/verify_models.py
```

- Pour une modification de route, tester un succès et un échec et vérifier les logs associés.
- Ne pas déclarer une tâche terminée tant que la sortie réelle n'a pas été inspectée.

## Sécurité

- Les secrets restent dans `.env`, jamais dans Git ou les réponses API.
- Toutes les ressources utilisateur doivent vérifier la propriété via `user_id`.
- Les routes administrateur doivent utiliser `require_admin`.
- Les logs ne remplacent pas les réponses d'erreur structurées ni les contrôles d'accès.

## Commit Attribution

Tout commit produit par un agent doit inclure:

```text
Co-Authored-By: Codex <noreply@openai.com>
```

## Configuration AI Blueprint partagée
Appliquer aussi le `AGENTS.md` racine et les règles pertinentes de `../.agents/rules/`. La bibliothèque commune est dans `../.agents/skills/`. Pour la roadmap backend et ML, appliquer la délégation prévue par la règle de suivi des phases. Les instructions spécifiques de ce dossier restent applicables. La priorité actuelle porte sur le web. Toute reprise applicative de ce dossier dépend de la demande utilisateur.

## Roadmap backend et ML
Pour les travaux sur la checklist, appliquer [la règle de suivi des phases](../.agents/rules/backend-ml-phases.md) et le skill agropilot-ml-phases.
