# Structure du projet Expo

## Principe

- Organiser le code dans des dossiers racines correspondant a sa fonction.
- Organiser chaque domaine metier en sous-dossiers coherents dans ces categories.
- Chaque fichier a une seule responsabilite et reste dans la categorie qu'il implemente.
- Ne jamais placer API, modeles, composants, hooks, types ou utilitaires dans `app/`.

## Arborescence cible

```text
app/                         # Routes Expo Router et layouts uniquement
api/                         # Requetes HTTP et endpoints classes par module
  <module>/                  # Exemple: farms/, weather/, auth/
model/                       # Modeles, mappers et validation du domaine
  <module>/
screens/                     # Composition des ecrans classee par module
  <module>/
components/                  # Composants classes par module ou categorie UI
  ui/                        # Primitives UI generiques
  <module>/
hooks/                       # Hooks classes par module
  <module>/
store/                       # Etat global client, actions et selecteurs Zustand
types/                       # Contrats TypeScript classes par module
  <module>/
lib/                         # Clients, configuration et infrastructure technique
constants/                   # Constantes stables classes par domaine
utils/                       # Helpers purs classes par domaine
assets/                      # Images, polices et medias statiques
```

## Responsabilite des categories

| Dossier | Contenu autorise | Contenu interdit |
|---|---|---|
| `app/` | Routes, layouts, options de navigation | Logique metier, API, composants reutilisables |
| `api/` | Requetes HTTP, endpoints, serialization reseau | JSX, etat React, logique de presentation |
| `model/` | Modeles du domaine, mappers, schemas et validation | Requetes HTTP, composants, navigation |
| `screens/` | Composition d'un ecran, hooks et etats visuels | Client HTTP brut, composants generiques, logique metier |
| `components/` | Rendu, interactions et composition UI | Requetes API, stockage, logique metier |
| `hooks/` | Etat React, effets et orchestration | JSX complexe, client HTTP brut |
| `store/` | Etat global client, actions et selecteurs | UI, API brute, logique metier lourde |
| `types/` | Types, interfaces et contrats | Valeurs runtime et logique executable |
| `lib/` | Clients partages, configuration, stockage et infrastructure | UI ou logique metier d'un module |
| `constants/` | Valeurs stables nommees | Etat mutable ou donnees chargees |
| `utils/` | Helpers purs, courts et locaux | Logique metier centrale ou fourre-tout |

## Regles par fichier

- Un composant principal par fichier; extraire les sous-composants reutilisables.
- Un ecran par fichier, nomme `<purpose>-screen.tsx`.
- Un hook public par fichier, nomme `use-<purpose>.ts`.
- Un fichier API par ressource ou operation coherente, par exemple `api/farms/get-farms.ts`.
- Un modele ou mapper par contrat coherent, par exemple `model/farms/farm.ts`.
- Separer les types lorsqu'ils appartiennent a des contrats distincts.
- Nommer les fichiers selon leur fonction: `farm-list-screen.tsx`, `farm-card.tsx`, `use-farms.ts`, `get-farms.ts`.
- Eviter `index.ts` sauf facade stable; ne pas creer de barrel exports circulaires.
- Interdire `helpers.ts`, `common.ts`, `misc.ts`, `utils.ts` ou `types.ts` lorsqu'ils regroupent plusieurs sujets.

## Dependances entre couches

- `app/` configure la route et rend l'ecran correspondant depuis `screens/`.
- `screens/` compose les composants et hooks necessaires a un ecran.
- Les composants utilisent des hooks ou recoivent des donnees par props.
- Les hooks orchestrent `api/`, `model/` et l'etat React.
- `store/` garde l'etat global minimal et delegue les effets aux hooks ou API.
- `api/` utilise les clients et la configuration de `lib/`.
- `model/`, `types/`, `constants/` et les fonctions pures ne dependent pas de l'UI.
- Les sous-dossiers d'un meme module doivent conserver le meme nom entre les categories.

## Placement avant edition

- Identifier d'abord le module et la categorie du code.
- Reutiliser un fichier existant seulement si sa responsabilite reste unique.
- Creer un nouveau fichier lorsque l'ajout introduit une autre responsabilite.
- Pour tout nouveau dossier, verifier que son nom decrit une categorie stable et non une implementation temporaire.
