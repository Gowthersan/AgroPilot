# Identité visuelle et sources de composants

## Application

Appliquer cette règle à toute conception ou modification d’interface, de CSS, de composant, de police ou d’animation, même sans invocation du skill.

- Lire le contrat `design/system.md`, les tokens et le catalogue indiqués avant modification ; appliquer obligatoirement le thème établi et la dernière version explicitement validée à toute maquette et interface. Ne pas sortir de ce cadre ni modifier un choix validé sans demande ou accord explicite de l’utilisateur ; ne pas présenter les éléments encore ouverts comme validés.
- Pour toute tâche UI/UX, invoquer et lire les skills projet `design-system`, `frontend-design` et `frontend-dev-guidelines`, puis les autres skills frontend pertinents pour la stack et la tâche. Transmettre cette obligation aux agents UI/UX délégués et vérifier leurs preuves. Dans la restitution, nommer les skills effectivement utilisés, expliquer leur application et les vérifications réalisées, et signaler toute indisponibilité ou étape non réalisée.
- En l’absence de contrat validé, préparer un brouillon et une proposition de validation avec le workflow `.agents/skills/design-system/SKILL.md` ; ne pas déclarer une identité définitive ni choisir la stack par défaut.
- UIArc est la source obligatoire des composants de l’interface Momo : consulter son inventaire officiel (https://uiarc.dev/) et réutiliser en priorité les composants UIArc déjà intégrés localement ; sinon intégrer le composant ou le bloc UIArc existant adapté au besoin. Ne pas développer soi-même un équivalent disponible dans UIArc.
- Appliquer les pratiques frontend modernes et communes : composition et réutilisation, HTML sémantique, accessibilité, adaptation mobile, états complets, performance et maintenance, en conservant le style UIArc validé pour Momo.
- Consulter la source du composant avant intégration ; tracer URL, licence, version disponible, dépendances et adaptations dans le catalogue. Signaler une source inaccessible ou une licence inconnue.
- Si aucun composant UIArc adapté n’existe ou si sa licence, son accès ou sa compatibilité empêche son utilisation, signaler précisément le blocage et proposer une solution ; ne pas créer un équivalent maison ni substituer une autre bibliothèque sans accord explicite. Les composants Pro et leurs conditions d’accès ne sont pas automatiquement autorisés.
- Utiliser les tokens partagés pour la couleur, la typographie, l’espace, les tailles et la motion ; documenter les exceptions approuvées. Préserver clavier, focus, contrastes, accès mobile et réduction du mouvement.
- Les presets de `use-style` et les recommandations de skills UI s’appliquent dans les limites du contrat validé ; ils ne le remplacent pas.
- Pour un style issu de `use-style`, lire son guide complet et ses surcharges ; conserver les principes techniques retenus dans la matrice de `design/system.md` : shell, primitives, composition, responsive, interactions et anti-patterns. Traduire ces principes dans la stack confirmée et tracer tout écart ; une ressemblance de couleurs seule ne suffit pas.
- Préparer les évolutions globales en brouillon ; après validation, mettre à jour contrat, tokens, catalogue et tous les usages concernés. Signaler les usages non migrés.
- Ces règles guident les agents ; elles ne constituent pas un contrôle automatique du CSS ou des imports. Ne pas annoncer une garantie technique sans contrôle effectivement installé et exécuté.
