# 📋 Gabarit de Fiche *Full Auto Research* & Sources Programmées SOTA (`sota-ideation`)

Ce référentiel complète [`SKILL.md`](../SKILL.md) avec : (1) les points d'accès gratuits et sans clé pour explorer les actes récents (`2025–2026+`) alignés sur la thèse d'Henri (priorité #1 notation automatique, #2 apprentissage assisté par IA, #3 recommandation éducative & LLM/SLM), et (2) le gabarit exact des fiches Obsidian produites **uniquement pour les candidats validés `🟢 GO` par Claude Opus** (100 % conforme à `coffre-obsidian.md` : titres en questions `?`, zéro tableau Markdown dans le coffre, `Context-First`, **solutions proposées, résultats du PoC et contre-validation Claude affichés directement en clair — zéro bloc `<details>`**).

*(Pour les grilles de review détaillées et le discours communautaire de chaque conférence, lire [`../../idea-evaluator/references/venue-rubrics-and-discourse.md`](../../idea-evaluator/references/venue-rubrics-and-discourse.md) — source unique DRY.)*

---

## 1. Sources Programmées pour Explorer les Actes Récents (`2025–2026+`) — MCP Consensus & APIs Académiques en Ligne (❌ Zéro RAG Local)

1. **MCP Consensus (`mcp-cli`, serveur `consensus` $\to$ `https://mcp.consensus.app/mcp`) — SOURCE PRIORITAIRE (Phase 2, Phase 3 & Mode 2)** :
   - Déclaré dans `$HOME\.config\mcp\mcp_servers.json` (cf. [`../../mcp-manager/SKILL.md`](../../mcp-manager/SKILL.md)).
   - **Usages intensifs attendus** : (a) poser des **questions générales de littérature** pour cartographier rapidement un consensus ou un manque ; (b) **rechercher les articles les plus pertinents** sur une conférence/thème et extraire titres, années, DOIs et liens ; (c) **contrôle anti-redondance** (Phase 3 / Mode 2) ; puis **télécharger le PDF complet** des papiers retenus et le lire en détail dans `<appDataDir>/brain/<id>/scratch/`.
   - **Invocation `mcp-cli` (PowerShell 5.1 — JSON toujours pipé via `stdin`)** :
     ```powershell
     $env:MCP_CONFIG_PATH = "$HOME\.config\mcp\mcp_servers.json"
     Get-ChildItem "$HOME\.mcp-auth\mcp-remote-v1\*_tokens.json" -ErrorAction SilentlyContinue
     mcp-cli info consensus
     '{"query": "votre requete scientifique", "year_min": 2024}' | mcp-cli call consensus search
     ```
   - **Auto-reconnexion OAuth autonome via MCP Playwright (`Fail-Fast`)** : si aucun `*_tokens.json` valide n'est présent dans `$HOME\.mcp-auth\mcp-remote-v1\` (ou sur erreur `401`), **ne pas solliciter Henri** : lancer immédiatement la reconnexion OAuth furtive documentée dans [`../../mcp-manager/SKILL.md`](../../mcp-manager/SKILL.md) (`NODE_OPTIONS=--require=$HOME\Documents\VoiceNotes\_agents\scripts-for-skills\mcp_remote_no_browser.cjs` + `npx.cmd -y -p mcp-remote mcp-remote-client https://mcp.consensus.app/mcp --auth-timeout 180` en arrière-plan ➔ clic `Connect` dans un onglet furtif MCP Playwright ➔ attente callback `127.0.0.1` ➔ fermeture de l'onglet). Ne basculer sur repli `https://consensus.app/` + signalement explicite que si la session navigateur d'Henri est déconnectée.
2. **OpenReview API v2 — Balayage Direct d'Actes Acceptés en Top Venues (zéro index RAG local)** (`NeurIPS`, `ICLR`, `ICML`, `WWW`, `ACL ARR`, `FAccT`, `ECML PKDD` selon éditions) :
   - Recherche large par mots-clés sur papiers acceptés/primés : `https://api2.openreview.net/notes/search?query=<mots-cles>&limit=20`
   - Inspection des papiers acceptés + **reviews publiques** (mine d'or pour repérer les faiblesses non résolues même dans des papiers acceptés et les motifs de `Novelty >= 3` !) : `https://api2.openreview.net/notes?forum=<forum_id>`
3. **OpenAlex API** (toutes conférences ACM/IEEE/Springer/ACL, sans clé) :
   - `https://api.openalex.org/works?search=<mots-cles>&filter=from_publication_date:2025-01-01&sort=cited_by_count:desc&per-page=20`
4. **arXiv API & arXiv HTML** (téléchargement PDF + lecture intégrale rapide + liens GitHub officiels) :
   - `https://export.arxiv.org/api/query?search_query=all:<mots-cles>&sortBy=submittedDate&sortOrder=descending&max_results=15`
   - Texte complet lisible sans OCR via `https://arxiv.org/html/<id>` ou PDF via `https://arxiv.org/pdf/<id>.pdf` (téléchargé dans `<appDataDir>/brain/<id>/scratch/`).
5. **DBLP / ACL Anthology / Sites Officiels & Portail ICORE** :
   - Vérification de rang CORE : `https://portal.core.edu.au/conf-ranks/`
   - Deadlines, lieux (`🚆 < 24h` depuis Lausanne vs hybride vs `✈️`) et appels à papiers actuels : `search_web` sur le site officiel de l'édition en cours.

---

## 2. Gabarit Canonique d'une Fiche Candidate Validée `🟢 GO` (*Full Auto Research*)

- **Condition stricte de création** : créer cette fiche **uniquement** lorsqu'un candidat a obtenu des résultats empiriques fortement positifs en sandbox (`~/Documents/code/auto-research/<slug>/`, `0 CHF`) **ET** la contre-validation aveugle **`🟢 GO`** de **Claude Opus** (`Novelty >= 3.5/4`, `Soundness >= 3.5/4`, critères ECIR `>= 4/5`). Les candidats recalés sont archivés silencieusement dans `_agents/memory/sota_ideation_state.json`.
- **Chemin** : `notes/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.md` *(espaces uniquement, zéro `-` ni `_`, ex. `notes/Ideation SOTA 2026 12 21 ACL Calibration Notation Automatique.md`)*
- **Illustration unique obligatoire** : générée via `image-generator` dans `_attachments/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.jpg` *(jamais partagée avec une autre note)*.
- **Zéro tag `#project` / `#todo`** et **zéro tableau Markdown** (`coffre-obsidian.md`). **Zéro bloc `<details>`** : les idées de solutions, résultats PoC et verdict Claude Opus s'affichent directement en clair.

```markdown
---
parent: "[[notes/Veille SOTA et Ideation Recherche]]"
type: ideation-sota
status: claude-validated-go
venue: "<Nom Conférence & Édition>"
venue_rank: "<CORE A* / CORE A / CORE B>"
research_axis: "<Axe 1 Notation Auto / Axe 2 Apprentissage IA / Axe 3 RecSys Educatif LLM-SLM>"
paper_title: "<Titre exact de l'article SOTA de départ>"
paper_url: "<URL PDF / OpenReview / arXiv>"
sandbox_repo: "<Nom du dossier sandbox auto-research/<slug>>"
claude_verdict: "GO"
created: YYYY-MM-DD
updated: YYYY-MM-DD
Image: "[[Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.jpg]]"
---

# 🏆 <Question simple résumant le problème ouvert et l'idée originale validée ?>

![[Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.jpg]]
*Légende sobre illustrant visuellement le mécanisme original proposé et le gain empirique démontré.*

[[notes/Veille SOTA et Ideation Recherche|Hub Veille SOTA & Idéation Recherche]] | [[notes/Statut et Calendrier de These Doctorat UNIL|Thèse UNIL]]

---

## 🏛️ Quel Verrou SOTA Aligné avec la Thèse Est Visé et Pour Quelle Conférence ?

- **Conférence ciblée** : **<Nom & Année>** (`<CORE>`, prochaine soumission `<Date>`, lieu `<Ville>` `<🚆 < 24h / hybride / ✈️>`), cohérence directe avec la thèse d'Henri (`<Notation Automatique / Apprentissage IA / Recommandation Éducative>`).
- **Articles de départ lus intégralement** : *<Titre exact>* (<Auteurs>, <Venue Année>) — [PDF](<URL>) · [Code](<URL>).
- **Le problème en 3 phrases limpides (`Context-First`, zéro jargon nu)** : quel verrou mécanistique concret bloque l'état de l'art, pourquoi un correctif cosmétique échoue, et confirmation anti-redondance **MCP Consensus + actes `2025–2026+`** (liste concise des `3–5` concurrents les plus proches et delta exact).

Source : <URL article + requête MCP Consensus>
> « <Citation exacte verbatim d'un court extrait clé de l'article de départ> »

---

## 💡 Quelle Idée Originale Constructive Est Proposée (Visible en Clair, Zéro `<details>`) ?

Exposer directement en 1 à 2 paragraphes limpides (plus un schéma Mermaid sobre `flowchart LR` si utile) le **mécanisme original unique** conçu selon le Critère d'Ockham, son ancrage mathématique ou conceptuel, et ce qui le distingue nettement des `3–5` concurrents les plus proches (barrière à l'entrée, zéro bricolage *X + Y*, sans étude utilisateur forcée si inutile).

---

## 🧪 Quels Résultats Empiriques Fortement Positifs le PoC *Autoresearch* a-t-il Démontrés (`0 CHF`) ?

- **Banc de test & protocole *ceteris paribus*** : jeu de données public exact, split sans fuite, graine, baselines fortes non-hommes de paille, coût `0 CHF`, dossier sandbox hors coffre `auto-research/<slug>`.
- **Résultats chiffrés clés & significativité statistique** : comparaison factuelle directe face aux baselines et ablations Ockham (`keep` / `discard`), avec $p$-valeurs appariées et compromis complexité/gain.
- **Limites honnêtes & points à consolider pour la soumission (`<= 6 mois`)** : ce que le PoC prouve déjà et ce qu'il reste à étendre pour passer du PoC au papier final.

Source : `<commande exécutée et extrait clé de results.tsv>`

---

## ⚖️ Quelle Contre-Validation Aveugle Claude Opus (`idea-evaluator` + 5 Critères ECIR) a-t-elle Prononcée ?

- **Verdict aveugle Claude Opus** : **`🟢 GO` (Publiable en `<Conférence cible>`)** — `Novelty <x>/4`, `Soundness <x>/4`, `Feasibility <= 6m <x>/4` · **5 critères ECIR `/5`** : `Originality <x>/5`, `Technical soundness <x>/5`, `Quality of presentation <x>/5`, `Adequacy of Citations <x>/5`, `Reproducibility <x>/5`, `Relevance <x>/5`, `Overall <x>/5` · Probabilité d'acceptation estimée `<fourchette>`.
- **Points forts retenus & objections résiduelles (Pre-Mortem)** : synthèse fidèle de l'audit aveugle Claude Opus et actions exactes recommandées à Henri s'il décide de vérifier, peaufiner et promouvoir cette piste en `#project`.

Source : `<artefact / invocation claude_subagent.py blind review>`
> « <Extrait verbatim du verdict final de Claude Opus> »
```
