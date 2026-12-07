const fs = require('node:fs');
const path = require('node:path');

let input;
try {
  input = JSON.parse(fs.readFileSync(0, 'utf8'));
} catch {
  process.exit(0);
}

if (input.hook_event_name !== 'UserPromptSubmit') process.exit(0);

let context = 'AgroPilot fonctionne en solo hors délégation prévue pour la roadmap backend et ML. Lire AGENTS.md à la racine du monorepo et les instructions du dossier concerné. Priorité au site web autonome. Backend en attente de reprise explicite. Lire le skill agropilot-clean-code avant édition et les skills UI pertinents. Vérifier les changements selon les commandes locales et rapporter les preuves. Appliquer la grille des modèles dans AGENTS.md selon la mission. Le modèle et son effort sont sélectionnés dans le client Codex.';
const prompt = typeof input.prompt === 'string' ? input.prompt : '';
if (/checklist.{0,40}(backend|ml)|roadmap.{0,40}(backend|ml)|phase\s*[0-7]\b|phase.{0,40}(backend|ml|agropilot)|agropilot-ml-phases/i.test(prompt)) {
  const checklist = path.resolve(__dirname, '../../todo/checklist-backend-ml-production.md');
  try {
    const content = fs.readFileSync(checklist, 'utf8');
    const phases = [...content.matchAll(/^## Phase (\d) — ([^\r\n]+)([\s\S]*?)(?=^## |$(?![\s\S]))/gm)];
    const active = phases.find((phase) => /^- \[ \]/m.test(phase[3]));
    const phaseStatus = active ? `Première phase ouverte : ${active[1]} — ${active[2]}.` : 'Aucune phase ouverte détectée ; vérifier la checklist et ses preuves.';
    context += ` Roadmap backend et ML : ${phaseStatus} Lire .agents/rules/backend-ml-phases.md et .agents/skills/agropilot-ml-phases/SKILL.md. Choisir au moins deux skills pertinents. Déléguer au moins une tâche ou vérification de la phase à un sous-agent gpt-6.1-terra lorsque la session le permet, attendre son résultat et vérifier les preuves avant validation. Signaler toute impossibilité de déléguer.`;
  } catch {
    context += ' Roadmap backend et ML : checklist inaccessible. Lire .agents/rules/backend-ml-phases.md et signaler le problème.';
  }
}
process.stdout.write(JSON.stringify({ hookSpecificOutput: {
  hookEventName: 'UserPromptSubmit',
  additionalContext: context
} }));

