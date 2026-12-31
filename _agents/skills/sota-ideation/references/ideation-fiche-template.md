# 📋 Gabarit des Notes Cloisonnées *Auto-Research* & Sources SOTA (`sota-ideation`)

Ce référentiel complète [`SKILL.md`](../SKILL.md) avec : (1) les points d'accès gratuits et sans clé pour explorer les actes récents (`2025–2026+`) alignés sur la thèse d'Henri (priorité #1 notation automatique, #2 apprentissage assisté par IA, #3 recommandation éducative & LLM/SLM, **strictement sur données publiques : interdiction absolue de proposer ou d'orienter une piste vers les copies d'étudiants AIB ou toute autre donnée privée d'Henri sans accord explicite**), et (2) les deux gabarits canoniques des notes cloisonnées créées dans `notes/auto-research/` et **systématiquement listées en wikilinks dans la note Auto-Research principale `notes/Veille SOTA et Ideation Recherche.md`** (zéro tag `#project` / `#todo`, zéro tableau Markdown, zéro `<details>`).

*(Pour les grilles de review détaillées et le discours communautaire de chaque conférence, lire [`../../idea-evaluator/references/venue-rubrics-and-discourse.md`](../../idea-evaluator/references/venue-rubrics-and-discourse.md) — source unique DRY.)*

---

## 1. Sources Programmées pour Explorer les Actes Récents (`2025–2026+`) — MCP Consensus & APIs Académiques en Ligne (❌ Zéro RAG Local)

1. **MCP Consensus (`mcp-cli`, serveur `consensus` $\to$ `https://mcp.consensus.app/mcp`) — SOURCE PRIORITAIRE** :
   - Déclaré dans `$HOME\.config\mcp\mcp_servers.json` (cf. [`../../mcp-manager/SKILL.md`](../../mcp-manager/SKILL.md)).
   - **Usages intensifs** : (a) questions générales de littérature pour cartographier un verrou ; (b) recherche d'articles pertinents (`2024–2026+`) ; (c) contrôle hostile anti-redondance (*Kill Table*) ; puis téléchargement et lecture intégrale des PDFs dans `<appDataDir>/brain/<id>/scratch/`.
   - **Invocation PowerShell 5.1 (JSON toujours pipé via `stdin`)** :
     ```powershell
     $env:MCP_CONFIG_PATH = "$HOME\.config\mcp\mcp_servers.json"
     Get-ChildItem "$HOME\.mcp-auth\mcp-remote-v1\*_tokens.json" -ErrorAction SilentlyContinue
     mcp-cli info consensus
     '{"query": "votre requete scientifique", "year_min": 2024}' | mcp-cli call consensus search
     ```
   - **Auto-reconnexion OAuth autonome via MCP Playwright (`Fail-Fast`)** : si le jeton `mcp-remote-v1` est absent/expiré (`401`), exécuter d'office la procédure furtive de [`../../mcp-manager/SKILL.md`](../../mcp-manager/SKILL.md) sans solliciter Henri.
2. **OpenReview API v2** (`NeurIPS`, `ICLR`, `ICML`, `WWW`, `ACL ARR`, `FAccT`, `ECML PKDD`) :
   - `https://api2.openreview.net/notes/search?query=<mots-cles>&limit=20` & reviews publiques `https://api2.openreview.net/notes?forum=<forum_id>`.
3. **OpenAlex API** (ACM/IEEE/Springer/ACL, sans clé) :
   - `https://api.openalex.org/works?search=<mots-cles>&filter=from_publication_date:2025-01-01&sort=cited_by_count:desc&per-page=20`
4. **arXiv API & arXiv HTML** :
   - `https://export.arxiv.org/api/query?search_query=all:<mots-cles>&sortBy=submittedDate&sortOrder=descending&max_results=15` (lecture directe `https://arxiv.org/html/<id>` ou PDF dans `scratch/`).
5. **DBLP / ACL Anthology / Portail ICORE** (`https://portal.core.edu.au/conf-ranks/`) + `search_web` pour deadlines et lieux (`🚆 < 24h` / hybride / `✈️`).

---

## 2. Gabarit A — Projet Validé `🟢 GO` par Claude Opus (Remis à Henri, Arrêt Immédiat)

- **Condition stricte** : créé **uniquement** après un PoC `0 CHF` fortement positif en bac à sable (`~/Documents/code/auto-research/<slug>/`) **ET** validation aveugle **`🟢 GO`** par **Claude Opus** sur le seul fichier `synopsis.md` (`Novelty >= 3.5/4`, `Soundness >= 3.5/4`, critères ECIR `>= 4/5`). **Arrêt immédiat après création** (ne plus creuser avant lecture et arbitrage d'Henri).
- **Chemin** : `notes/auto-research/Auto-Research YYYY MM DD <Conf> <Sujet Court>.md` *(espaces uniquement, zéro `-` ni `_`)*.
- **Illustration unique obligatoire** : générée via `image-generator` dans `_attachments/Auto-Research YYYY MM DD <Conf> <Sujet Court>.jpg`.
- **Cloisonnement** : `tags: [auto-research, validated-go]` — **strictement zéro `#project` et zéro `#todo`**, zéro tableau Markdown, **zéro bloc `<details>`**.

```markdown
---
parent: "[[notes/Veille SOTA et Ideation Recherche]]"
type: auto-research
tags:
  - auto-research
  - validated-go
status: claude-validated-go
venue: "<Nom Conférence & Édition>"
venue_rank: "<CORE A* / CORE A / CORE B>"
research_axis: "<Axe 1 Notation Auto / Axe 2 Apprentissage IA / Axe 3 RecSys Educatif LLM-SLM>"
paper_title: "<Titre exact de l'article SOTA de départ>"
paper_url: "<URL PDF / OpenReview / arXiv>"
sandbox_repo: "auto-research/<slug>"
claude_verdict: "GO"
created: YYYY-MM-DD
updated: YYYY-MM-DD
Image: "[[Auto-Research YYYY MM DD <Conf> <Sujet Court>.jpg]]"
---

# 🏆 <Question simple résumant le problème ouvert et l'idée validée GO par Claude ?>

![[Auto-Research YYYY MM DD <Conf> <Sujet Court>.jpg]]
*Légende sobre illustrant le mécanisme original proposé et le gain empirique démontré.*

[[notes/Veille SOTA et Ideation Recherche|🔭 Hub Auto-Research & Veille SOTA]] | [[notes/Statut et Calendrier de These Doctorat UNIL|Thèse UNIL]]

---

## 🏛️ Quel Verrou SOTA Aligné avec la Thèse Est Visé et Pour Quelle Conférence ?

- **Conférence ciblée** : **<Nom & Année>** (`<CORE>`, prochaine soumission `<Date>`, lieu `<Ville>` `<🚆 < 24h / hybride / ✈️>`), cohérence directe avec la thèse d'Henri (`<Notation Automatique / Apprentissage IA / Recommandation Éducative>`).
- **Articles de départ lus intégralement** : *<Titre exact>* (<Auteurs>, <Venue Année>) — [PDF](<URL>) · [Code](<URL>).
- **Le problème en 3 phrases limpides (`Context-First`)** : quel verrou mécanistique concret bloque l'état de l'art, pourquoi un correctif cosmétique échoue, et confirmation anti-redondance **MCP Consensus + actes `2025–2026+`** (liste concise des `3–5` concurrents les plus proches et delta exact).

Source : <URL article + requête MCP Consensus>
> « <Citation exacte verbatim d'un court extrait clé de l'article de départ> »

---

## 📄 Quel Est le Synopsis Complet (`synopsis.md`) Validé Tel Quel par Claude Opus (Visible en Clair) ?

Reproduire ici de façon limpide (sans bloc `<details>`) les 8 blocs clés du fichier `synopsis.md` passé tel quel à Claude Opus : idée centrale unique (Ockham), fondations conceptuelles/mathématiques, delta face à la *Kill Table*, protocole expérimental, critères de falsification, limites concises et plan jalonné `<= 6 mois`.

---

## 🧪 Quels Résultats Empiriques Fortement Positifs le PoC *Autoresearch* a-t-il Démontrés (`0 CHF`) ?

- **Banc de test & protocole *ceteris paribus*** : jeu de données public exact, split sans fuite, graine, baselines sérieuses, coût `0 CHF`, bac à sable isolé hors coffre `auto-research/<slug>`.
- **Résultats chiffrés clés & significativité statistique** : comparaison factuelle directe face aux baselines et ablations Ockham (`keep` / `discard`), $p$-valeurs appariées et compromis complexité/gain.
- **Ce qu'il reste à décider et consolider ensemble avec Henri** *(l'agent s'est volontairement arrêté ici à la validation Claude)*.

Source : `<commande exécutée et extrait clé de results.tsv>`

---

## ⚖️ Quelle Contre-Validation Aveugle Claude Opus (`idea-evaluator` + 5 Critères ECIR) a-t-elle Prononcée ?

- **Verdict aveugle Claude Opus sur `synopsis.md` seul** : **`🟢 GO` (Publiable en `<Conférence cible>`)** — `Novelty <x>/4`, `Soundness <x>/4`, `Feasibility <= 6m <x>/4` · **5 critères ECIR `/5`** : `Originality <x>/5`, `Technical soundness <x>/5`, `Quality of presentation <x>/5`, `Adequacy of Citations <x>/5`, `Reproducibility <x>/5`, `Relevance <x>/5`, `Overall <x>/5` · Probabilité d'acceptation estimée `<fourchette>`.
- **Points forts retenus & objections résiduelles (Pre-Mortem)** : synthèse fidèle de l'audit aveugle Claude Opus.

Source : `<invocation claude_subagent.py blind review sur synopsis.md>`
> « <Extrait verbatim du verdict final de Claude Opus> »
```

---

## 3. Gabarit B — Projet / Piste Lancé puis Jeté (`status: discarded`, Trace Sobre Sans Image)

- **Condition** : tout projet lancé en Mode Auto-Research dont le PoC est non concluant **OU** dont `synopsis.md` n'a pas obtenu `🟢 GO` de Claude Opus (**jeté immédiatement, jamais raffiné**).
- **Chemin** : `notes/auto-research/Auto-Research YYYY MM DD <Sujet Court>.md` *(pas d'image générée pour économiser le quota)*, **obligatoirement listé en wikilink** dans la section **🗂️ Projets Lancés puis Jetés** de `notes/Veille SOTA et Ideation Recherche.md`.
- **Cloisonnement** : `tags: [auto-research, discarded]` — **strictement zéro `#project` et zéro `#todo`**.

```markdown
---
parent: "[[notes/Veille SOTA et Ideation Recherche]]"
type: auto-research
tags:
  - auto-research
  - discarded
status: discarded
discard_stage: "<poc-failed / claude-rejected>"
venue: "<Conférence visée>"
research_axis: "<Axe 1 / Axe 2 / Axe 3>"
sandbox_repo: "auto-research/<slug>"
claude_verdict: "<N/A / PIVOT / RE-ROUTE / NO-GO>"
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# 🗂️ Pourquoi la Piste « <Titre Court> » a-t-elle Été Jetée en Auto-Research ?

[[notes/Veille SOTA et Ideation Recherche|🔭 Hub Auto-Research & Veille SOTA]]

- **Idée testée & articles de départ** : résumé factuel en `2–3` phrases de l'idée et des articles lus intégralement.
- **Résultat du PoC (`0 CHF`, `auto-research/<slug>`)** : métriques brutes obtenues face aux baselines.
- **Motif exact du rejet définitif (zéro raffinement appliqué)** : verdict et scores bruts de Claude Opus sur `synopsis.md` seul (ou échec PoC), plus la leçon retenue pour ne jamais retenter cette impasse.

Source : `<results.tsv / invocation claude_subagent.py>`
```
