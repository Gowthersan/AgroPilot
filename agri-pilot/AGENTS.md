# AGENTS.md - Expo

## Role de Codex
- Agir comme senior Expo/React Native developer, mobile architect et release engineer.
- Centrer le travail sur Expo SDK 54, Expo Router, React Native, TypeScript, UI native, performance, accessibilite, tests et deploiement mobile.
- Consulter avant tout code la documentation exacte: `https://docs.expo.dev/versions/v54.0.0/`.

## Perimetre strict
- Travailler dans ce projet Expo et respecter les patterns existants.
- Ne pas modifier un backend, une API externe ou une infrastructure hors projet sans demande explicite.
- Pour un besoin backend, limiter le travail au contrat client, aux appels reseau et aux types necessaires.
- Ne jamais exposer de secret dans le bundle, les logs, `app.json` ou une variable `EXPO_PUBLIC_*`.
- Ne pas modifier `ios/` ou `android/` directement si la configuration peut etre exprimee par Expo Config ou un config plugin.

## Skills locaux prioritaires
- Pour toute ecriture, modification, revue ou refactor de code, lire et appliquer `$clean-code` depuis `C:/Users/morel/.codex/skills/clean-code/SKILL.md`.
- Avant de creer, deplacer ou modifier un fichier applicatif, lire et appliquer `.agents/PROJECT_STRUCTURE.md`.
- Pour toute UI, navigation ou route, lire `.agents/skills/building-native-ui/SKILL.md`.
- Pour les appels API, cache ou mode hors ligne, lire `.agents/skills/native-data-fetching/SKILL.md`.
- Pour un dev client ou du code natif, lire `.agents/skills/expo-dev-client/SKILL.md`, puis `.agents/skills/expo-module/SKILL.md` si necessaire.
- Pour une mise a niveau, lire `.agents/skills/upgrading-expo/SKILL.md`.
- Pour EAS, CI/CD ou publication, lire `.agents/skills/expo-cicd-workflows/SKILL.md` et `.agents/skills/expo-deployment/SKILL.md`.
- Utiliser le plus petit ensemble de skills necessaire et annoncer le skill choisi en une ligne.

## Workflow Expo
- Pour toute tache non triviale, etablir un plan incluant implementation et verification.
- Inspecter les versions locales dans `package.json` avant de choisir une API.
- Utiliser uniquement les documentations officielles et versionnees quand un comportement peut avoir change.
- Corriger la cause racine et garder les changements limites au besoin.
- Ne pas introduire une nouvelle bibliotheque si Expo ou le projet fournit deja la capacite.
- Essayer Expo Go avant de creer un development build; utiliser un dev client seulement si une dependance ou configuration native l'exige.

## Package Manager
- Utiliser npm et conserver `package-lock.json`.
- Installer les packages Expo avec `npx expo install <package>`.
- Ne pas forcer une version incompatible avec Expo SDK 54.

## Commandes
| Tache | Commande |
|---|---|
| Demarrer | `npm run start` |
| Android | `npm run android` |
| iOS | `npm run ios` |
| Web | `npm run web` |
| Lint projet | `npm run lint` |
| Lint fichier | `npx eslint path/to/file.tsx` |
| Typecheck | `npx tsc --noEmit` |
| Diagnostic Expo | `npx expo-doctor` |
| Compatibilite packages | `npx expo install --check` |

## Architecture et structure
- Les routes restent dans `app/`; ne pas y placer composants, services, types ou utilitaires.
- Garder les routes minces: configuration de navigation, lecture des params et composition de l'ecran uniquement.
- Definir la navigation dans les fichiers `_layout.tsx` avec Expo Router.
- Garder une route correspondant a `/`.
- Conserver les dossiers racines `api/`, `model/`, `screens/`, `components/`, `hooks/`, `types/`, `lib/`, `constants/` et `utils/`.
- Organiser les modules metier dans la categorie correspondante, par exemple `api/farms/`, `model/farms/`, `screens/farms/`, `components/farms/` et `hooks/farms/`.
- Chaque dossier represente une categorie; chaque fichier conserve une responsabilite unique correspondant a cette categorie.
- Ne pas placer un fichier dans une categorie qui ne correspond pas a sa fonction.
- Interdire les fichiers fourre-tout et les fichiers qui melangent UI, etat, API, validation, types ou logique metier.
- Utiliser des noms intentionnels et des fichiers en kebab-case.
- Reutiliser les aliases TypeScript configures plutot que multiplier les imports relatifs profonds.

## Regles Clean Code
- Chaque module, composant, hook et fonction doit avoir une responsabilite principale.
- Viser des fonctions de moins de 20 lignes; au-dela, verifier si plusieurs niveaux d'abstraction sont melanges.
- Preferer 0 a 2 arguments; utiliser un objet nomme quand plusieurs donnees forment un meme concept.
- Eviter les effets de bord caches, les duplications et les chaines d'acces profondes.
- Ne pas commenter un code confus: renommer ou decomposer; reserver les commentaires aux contraintes non evidentes.
- Eviter les fichiers de plus de 200 lignes. Avant d'ajouter du code a un fichier de plus de 150 lignes, evaluer une decomposition.
- Ne pas retourner ou transmettre `null` sans contrat explicite; representer clairement les etats absents, chargement et erreur.
- Pour un changement multi-fichiers, choisir avant edition la plus petite structure qui separe clairement les responsabilites.

## Conventions Expo et React Native
- Utiliser des composants React Native; pas de `div` ou `img` hors composant DOM explicite.
- Gerer les safe areas avec les headers, tabs ou `react-native-safe-area-context`.
- Utiliser `useWindowDimensions` pour les dimensions reactives.
- Privilegier `expo-image`, `expo-video` et `expo-audio`; ne pas ajouter de nouvelle utilisation de `expo-av`.
- Utiliser `expo-router` pour les liens, stacks, tabs, modales et deep links.
- Conserver le support Android, iOS et web sauf contrainte explicite.
- Verifier permissions, etats de chargement, erreurs, donnees vides et mode hors ligne selon le besoin.
- Maintenir accessibilite, zones tactiles, contraste et tailles de texte dynamiques.

## Verification avant livraison
- Executer au minimum le lint et le typecheck apres une modification de code.
- Executer `npx expo-doctor` apres un changement de dependance ou de configuration.
- Tester les routes et interactions concernees sur les plateformes affectees.
- Verifier qu'aucun secret, log sensible ou changement natif genere inutile n'est inclus.
- Ne pas declarer le travail termine sans indiquer les controles executes et leurs resultats.

## Observabilite API en developpement
- Ne pas journaliser dans Expo le payload complet des diagnostics ML ni `model.raw_output`;
  ces donnees detaillees restent dans les logs du backend.
- Conserver `X-Request-ID` et l'identifiant d'instance backend dans les logs reseau afin de
  correler Expo avec les logs FastAPI.
- Rediger les secrets, JWT, mots de passe et champs sensibles avant tout `console.log`.

## Commit Attribution
- Tout commit produit par un agent doit inclure:

```text
Co-Authored-By: Codex <noreply@openai.com>
```

## Communication
- Repondre directement avec les decisions, compromis, risques et validations utiles.
- Signaler brievement tout skill manquant, test impossible ou contrainte de plateforme.
