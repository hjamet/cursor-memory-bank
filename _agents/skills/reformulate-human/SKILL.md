---
name: reformulate-human
description: "Vérification anti-détection IA (avoid-ai-writing + certification réelle GPTZero via Playwright MCP) et traduction FR->EN fidèle au mot près ou via Google Traduction Classique sans reformulation LLM."
---
# 🛡️ Comment Contrôler l'Empreinte IA (`avoid-ai-writing` & GPTZero) et Traduire Sans Lisser la Voix d'Henri ?

> [!CAUTION]
> **Suppression définitive de `stealth_rewriter.py` (`20/12/2026`, directive ferme d'Henri)** : tout moteur local de paraphrase neuronale est définitivement supprimé (jugé catastrophique et inopérant). **Ne jamais recréer ni invoquer de paraphraseur automatique.**

Ce skill réunit les outils de **diagnostic anti-détection IA** ([avoid-ai-writing](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/avoid-ai-writing/) et [gptzero_prepare_scan.py](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/gptzero_prepare_scan.py)) et les protocoles de **traduction FR $\to$ EN sans lissage LLM** pour les textes écrits à la main par Henri.

---

## 🔄 Quel Protocole Appliquer pour Préserver l'Authenticité Humaine ?

1. **Rédaction humaine par Henri (jamais de reformulation libre par LLM)** : toute réécriture libre par un grand modèle RLHF (Claude/Gemini) imprime une signature statistique immédiatement détectée à `100 % AI` par GPTZero `Model 5.0b`. L'agent corrige **uniquement** l'orthographe, la grammaire et les erreurs factuelles dans le texte d'Henri.
2. **Traduction FR $\to$ EN au choix selon la demande d'Henri** :
   - **Traduction littérale au mot près (prioritaire pour conserver le rythme et les tournures personnelles d'Henri)** : traduire strictement au mot près en n'adaptant chirurgicalement que les passages où une traduction littérale serait factuellement fausse ou agrammaticale en anglais (zéro lissage, zéro connecteur artificiel, zéro tiret cadratin).
   - **Option Google Traduction en mode « Classique » (`gtranslate_classic_prepare.py`)** : sur demande d'Henri, exécuter [gtranslate_classic_prepare.py](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/gtranslate_classic_prepare.py) (force et vérifie `Fail-Fast` le mode **`Classique`**, jamais `Avancé` Gemini) via `browser_run_code_unsafe(filename=".playwright-mcp/gtranslate_run.js")`, puis ne corriger **que les purs contresens** et tirets cadratins. *(Attention : sur des formules diplomatiques françaises très calibrées, la traduction neuronale automatique peut malgré tout lisser l'anglais vers une distribution de tokens proche de ChatGPT.)*

---

## 🔬 Contrôle Déterministe Local (`avoid-ai-writing`) & Certification Réelle GPTZero (`Model 5.0b`)

- **Pré-filtre déterministe local (`< 0,5 s`, `0` crédit)** :
  ```powershell
  node "c:\Users\hjamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\skills\ai-writing-detector\scripts\detect.js" --file "<fichier>" --context technical
  node "c:\Users\hjamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\detector\validate.js" "<avant>" "<apres>"
  node "c:\Users\hjamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\scripts\check-style.js" "<apres>" --config technical
  ```
- **Certification Réelle GPTZero (`Model 5.0b`, uniquement sur demande ou avant soumission critique — surveiller le quota mensuel gratuit de `10 000` mots)** : `avoid-ai-writing` reste un filtre heuristique lexical qui peut afficher `HUMAN_ONLY` alors que le vrai GPTZero classe le même texte `AI_ONLY`. Utiliser [gptzero_prepare_scan.py](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/gptzero_prepare_scan.py) + MCP Playwright sur la session Chrome authentifiée `https://app.gptzero.me/` (onglet arrière-plan furtif, zéro `bringToFront`, zéro contournement de quota/CAPTCHA, fermeture d'onglet obligatoire en sortie) :
  ```powershell
  python "_agents\scripts-for-skills\gptzero_prepare_scan.py" "<fichier_md_ou_txt>" --by-h2 --only "<Section>"
  ```
  Puis exécuter `.playwright-mcp/gptzero_run.js` via `browser_run_code_unsafe(filename=".playwright-mcp/gptzero_run.js")`, puis fermer l'onglet (`browser_tabs(action="list")` $\to$ `close`).
