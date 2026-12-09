---
name: claude-code
description: "Déléguer de façon proactive ou sur demande une mission autonome à Claude Opus (Antigravity Claude agy.exe ou Claude Code claude -p) via le pont CLI unifié claude_subagent.py avec équilibrage automatique des quotas 5h et 7j."
---

# Comment déléguer une mission à Claude Opus en CLI (`claude-code`) ?

Le script [`claude_subagent.py`](file:///C:/Users/Jamet/Documents/VoiceNotes/_agents/scripts-for-skills/claude_subagent.py) permet au coordinateur Antigravity (Gemini) d'exécuter **Claude Opus (`medium`) en *full access*** à travers les deux pools de quotas affichés dans SlideFlow AGY :
- **`Antigravity Claude`** : via la CLI Antigravity (`agy.exe --model claude-opus-5-5-medium -p ...`, bucket `"Claude and GPT models"` `3p-weekly` / `3p-5h`) ;
- **`Claude Code (Opus)`** : via la CLI Anthropic (`claude -p --model opus --effort medium`, quota OAuth `api.anthropic.com/api/oauth/usage`).

Par défaut (`--backend auto`), le script compare les deux quotas (session 5h et semaine 7j face à la cible linéaire de 96 %) et route automatiquement l'appel vers le pool ayant le plus de marge disponible.

## 🎯 Quand l'utiliser ? (Délégation proactive pour équilibrer les 3 budgets IA)

- **Dès que l'agent Antigravity envisage un sous-agent ou identifie une sous-tâche autonome substantielle** (développement/refactoring isolé sur un dépôt de code, audit critique indépendant hors chambre d'écho Gemini, revue de code ou de manuscrit, chantier parallèle lors d'un `/one-shot` multi-projets) : **consulter d'abord `claude_subagent.py --quota-only`**. Si `Antigravity Claude` ou `Claude Code (Opus)` dispose d'une marge confortable (`delta_7d < 0 %` / budget hebdomadaire sous-utilisé et fenêtre 5h `< 80 %`), **privilégier `claude_subagent.py --backend auto` (ou répartir explicitement `--backend claude` et `--backend agy` sur 2 tâches parallèles)** plutôt que de tout consommer sur le seul quota Gemini.
- **Également sur demande explicite d'Henri** (invocation `/claude-code`, « fais bosser Claude », « demande un second avis à Claude »).
- **Garde-fou anti-récursion** : ne jamais appeler `claude_subagent.py` depuis l'intérieur d'une session déjà exécutée par Claude (`agy` Claude ou `claude -p`).

## 🔗 Synchronisation automatique des Règles & Skills (Zéro doublon)

- Les règles (`_agents/rules/*.md`) et les skills (`_agents/skills/*/SKILL.md`) sont reliés **uniquement au niveau global utilisateur** (`%USERPROFILE%\.claude\rules` et `%USERPROFILE%\.claude\skills`) par des **jonctions NTFS Windows**. *(Note : le sous-dossier `_agents/skills/synced/` est le cache automatique des skills internes `anthropic-skills` de Claude Code recréé à chaque lancement via la jonction `~/.claude/skills` — ne jamais chercher à le supprimer lors d'un audit `/dream`)*.
- **Pourquoi uniquement dans `%USERPROFILE%\.claude\` ?** Si un dossier `.claude\` existait aussi dans `VoiceNotes\`, Claude Code injecterait deux fois toutes les règles et tous les skills lorsqu'il travaille dans le coffre. En ne posant la jonction qu'au niveau global `%USERPROFILE%\.claude\`, les règles et skills sont chargés **une seule fois**, quel que soit le répertoire `--cwd` (`VoiceNotes` ou `~/Documents/code/<projet>`), et toute modification est instantanément active pour Claude.
- Le fichier `%USERPROFILE%\.claude\CLAUDE.md` rappelle à Claude l'application stricte de `coffre-obsidian.md`, `bonnes-pratiques-developpement.md`, `zero-trust.md` et `web-playwright.md`.

## 🚀 Comment l'appeler ?

1. **Consulter les deux quotas (`Antigravity Claude` & `Claude Code`) sans lancer de prompt** :
```powershell
python "$env:USERPROFILE\Documents\VoiceNotes\_agents\scripts-for-skills\claude_subagent.py" --quota-only
```

2. **Lancer une mission en CLI** : écrire le brief dans un fichier `brief_claude_<sujet>.md` (objectif, chemins absolus, périmètre), puis exécuter :
```powershell
python "$env:USERPROFILE\Documents\VoiceNotes\_agents\scripts-for-skills\claude_subagent.py" `
  --prompt-file "<chemin>\brief_claude_<sujet>.md" `
  --cwd "<racine du projet>" `
  --artefact "<chemin absolu>\result_claude.md"
```
*(Par défaut : `--backend auto`, `--model opus`, `--effort medium`, `--mode bypassPermissions` avec `--dangerously-skip-permissions`. **Invariant OAuth strict pour `claude`** : ne jamais appeler `platform.claude.com/v1/oauth/token` dans un script de test sans persister immédiatement le nouveau couple `accessToken`/`refreshToken` dans `~/.claude/.credentials.json`).*

3. **Lire la sortie standard** :

| Ligne | Usage |
|---|---|
| `BACKEND: agy / claude` | pool sélectionné automatiquement (`claude-opus-5-5-medium` via `agy.exe` ou `opus medium` via `claude`) |
| `SESSION: <id>` | à repasser avec `--resume <id>` pour continuer la **même** conversation |
| `STATUS: ok / error` | succès ou échec |
| `QUOTA_AGY_CLAUDE_5H / 7D:` | % utilisé sur 5h et 7j pour `Antigravity Claude` + comparaison à la **cible linéaire 96 %** |
| `QUOTA_CLAUDE_CODE_5H / 7D:` | % utilisé sur 5h et 7j pour `Claude Code (Opus)` + comparaison à la **cible linéaire 96 %** |
| `LOG:` | trace JSON complète dans `%USERPROFILE%\.claude\antigravity-runs\` |
| `ARTEFACT:` | chemin du fichier de sortie écrit par Claude |
| `----- RESULT -----` | réponse finale de Claude |

## 🧩 Options utiles

- `--backend auto|agy|claude` (défaut : `auto` — choisit le pool Opus ayant le `delta_7d` le plus bas sous les seuils de pause 85 %/96 %)
- `--model opus|sonnet` (défaut : `opus`)
- `--effort low|medium|high|xhigh|max` (défaut : `medium`)
- `--mode bypassPermissions|plan|acceptEdits|auto` (défaut : `bypassPermissions` = *full access* ; utiliser `plan` pour contraindre à la lecture seule)
- `--resume <session_id>` : poursuivre un échange multi-tours avec la même instance
- `--add-dir <chemin>` (répétable) : autoriser un répertoire supplémentaire
- `--no-contract` : ne pas ajouter de consigne de format d'artefact additionnelle

## 🔐 Auto-reconnexion OAuth autonome de Claude Code via MCP Playwright

Lorsque `claude auth status` renvoie `"loggedIn": false` ou que `claude_subagent.py` signale `not_logged_in` / `auth_error` (`Session Claude Code expirée` / `refresh token révoqué/invalide`), **ne JAMAIS solliciter Henri pour lancer `claude auth login` manuellement tant que sa session `claude.ai` (`henri.jamet@unil.ch`, organisation *DeSI - HEC*) est active dans Chrome** : l'agent DOIT se reconnecter en totale autonomie, sans voler le focus (`web-playwright.md`) :

1. **Lancer `claude auth login` en arrière-plan sans popup Chrome** (`WaitMsBeforeAsync: 5000`, `NotificationTimeoutSeconds: 120`) en injectant le shim `_agents/scripts-for-skills/claude_oauth_capture_browser.cmd` dans `$env:BROWSER`. Contrairement à l'URL imprimée sur `stdout` (`redirect_uri=https://platform.claude.com/oauth/code/callback`, flux copier-coller manuel), la variable `BROWSER` intercepte nativement l'appel de `claude.exe` avant `rundll32 url,OpenURL` (zéro popup, zéro vol de focus) et capture l'**URL OAuth automatique de callback local** (`https://claude.com/cai/oauth/authorize?...&redirect_uri=http%3A%2F%2Flocalhost%3A<PORT>%2Fcallback...`) :
   ```powershell
   $urlFile = "$env:TEMP\claude_oauth_url.txt"
   Remove-Item -LiteralPath $urlFile -ErrorAction SilentlyContinue
   $env:CLAUDE_OAUTH_URL_FILE = $urlFile
   $env:BROWSER = "$HOME\Documents\VoiceNotes\_agents\scripts-for-skills\claude_oauth_capture_browser.cmd"
   & "$env:USERPROFILE\.local\bin\claude.exe" auth login --email henri.jamet@unil.ch
   ```
   Lire ensuite l'URL exacte capturée dans `$env:TEMP\claude_oauth_url.txt` (`Get-Content -Raw "$env:TEMP\claude_oauth_url.txt"`).
2. **Approuver en onglet furtif MCP Playwright (`web-playwright.md`, zéro `select` / `bringToFront`)** :
   - Vérifier `browser_tabs(action="list")`. Si `0` est `about:blank`, naviguer dedans via `browser_navigate` ; sinon ouvrir un nouvel onglet d'arrière-plan via `browser_tabs(action="new", url="<CAPTURED_URL>")` sans toucher aux onglets personnels d'Henri.
   - Inspecter l'onglet en arrière-plan via `browser_run_code_unsafe` (`const target = page.context().pages().find(p => p.url().includes('claude.'))`) :
     - **Cas nominal (`claude.ai` connecté, cookie `sessionKey` actif ➔ `/oauth/authorize`)** : cliquer sur le bouton **`Authorize` / `Autoriser`** (`target.getByRole('button', { name: /^(Authorize|Autoriser)$/i }).click()`), attendre la redirection via `http://localhost:<PORT>/callback` (qui enchaîne vers `platform.claude.com/oauth/code/success?app=claude-code`), puis **fermer immédiatement l'onglet (`await target.close()`)** et supprimer `$env:TEMP\claude_oauth_url.txt`. `claude auth login` échange automatiquement le code PKCE, écrit `~/.claude/.credentials.json`, imprime `Login successful.` et termine avec `exit 0`.
     - **Garde-fou déconnexion / CAPTCHA (`Fail-Fast`, zéro contournement)** : si l'onglet redirige vers `claude.ai/login` (`sessionKey` absent dans Chrome), **ne JAMAIS tenter de résoudre ni contourner un défi hCaptcha / anti-bot** (sur une session `claude.ai` déconnectée, *Continuer avec Google* déclenche un hCaptcha visuel). Fermer aussitôt l'onglet Playwright, tuer la tâche `claude auth login` (`manage_task kill`), supprimer `$env:TEMP\claude_oauth_url.txt` et inviter Henri une unique fois (via `ask_question` en session navigateur interactive ou en tâche `🚨` en `/one-shot`) à se reconnecter à `https://claude.ai` (`henri.jamet@unil.ch`, *DeSI - HEC*) dans Chrome afin que les reconnexions suivantes passent sans CAPTCHA. *(Entre-temps, `claude_subagent.py --backend auto` bascule automatiquement sur `Antigravity Claude` `agy.exe`.)*
3. **Vérifier l'authentification et les deux quotas** :
   ```powershell
   claude auth status
   python "$env:USERPROFILE\Documents\VoiceNotes\_agents\scripts-for-skills\claude_subagent.py" --quota-only
   ```
   Attendu : `"loggedIn": true` dans `claude auth status`, et lignes `QUOTA_CLAUDE_CODE_5H` / `QUOTA_CLAUDE_CODE_7D` sans erreur.
