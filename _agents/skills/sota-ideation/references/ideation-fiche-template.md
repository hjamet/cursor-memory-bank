# 📋 Gabarit de Fiche Hebdomadaire & Sources Programmees SOTA (`sota-ideation`)

Ce référentiel complète [`SKILL.md`](../SKILL.md) avec : (1) le gabarit exact des fiches Obsidian d'idéation (100 % conforme à `coffre-obsidian.md` : titres en questions `?`, zéro tableau Markdown dans le coffre, `Context-First`, bloc anti-spoiler `<details>`), et (2) les points d'accès gratuits et sans clé pour explorer les actes récents (`2025–2026+`).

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

## 2. Gabarit Canonique d'une Fiche Hebdomadaire Obsidian

- **Chemin** : `notes/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.md` *(espaces uniquement, zéro `-` ni `_`, ex. `notes/Ideation SOTA 2026 12 14 RecSys Debiasing LLM Rerankers.md`)*
- **Illustration unique obligatoire** : générée via `image-generator` dans `_attachments/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.jpg` *(jamais partagée avec une autre note)*.
- **Zéro tag `#project` / `#todo`** : c'est une fiche de veille/idéation rattachée au hub [[notes/Veille SOTA et Ideation Recherche|Veille SOTA et Idéation Recherche]].
- **Zéro tableau Markdown dans la note Obsidian** (`coffre-obsidian.md`).

```markdown
---
parent: "[[notes/Veille SOTA et Ideation Recherche]]"
type: ideation-sota
status: to-read
venue: "<Nom Conférence & Édition>"
venue_rank: "<CORE A* / CORE A / CORE B>"
research_axis: "<Axe 1 RecSys-IR / Axe 2 Human-AI / Axe 3 AI-Ed / Axe 4 LLM-Eval>"
paper_title: "<Titre exact de l'article audité>"
paper_url: "<URL PDF / OpenReview / arXiv>"
code_url: "<URL GitHub / HF ou none>"
reproduction_status: "<reproduced | discrepancy | skipped>"
created: YYYY-MM-DD
updated: YYYY-MM-DD
Image: "[[Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.jpg]]"
---

# 🔭 <Question simple résumant le problème nu identifié dans l'article ?>

![[Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.jpg]]
*Légende sobre illustrant visuellement le mécanisme ou point de rupture étudié.*

[[notes/Veille SOTA et Ideation Recherche|Hub Veille SOTA & Idéation Recherche]] | [[notes/Statut et Calendrier de These Doctorat UNIL|Thèse UNIL]]

---

## 🏛️ Quelle Conférence et Quel Article Récent Sont Audités Cette Semaine ?

- **Conférence ciblée** : **<Nom & Année>** (`<CORE>`, prochaine soumission `<Date ou fenêtre>`, lieu `<Ville>` `<🚆 < 24h / hybride / ✈️>`). **Discours actuel de la conférence** : `1–2` phrases sur ce que le comité valorise en ce moment et pourquoi cela recoupe nos thèmes.
- **Article audité** : *<Titre exact>* (<Auteurs>, <Venue Année>) — [PDF](<URL>) · [Code](<URL ou "Code non publié">).
- **L'article en 3 phrases limpides (`Context-First`, zéro jargon nu)** : (1) quel problème les auteurs attaquent et sur quelles données/tâches ; (2) comment fonctionne leur méthode dans ses grandes lignes ; (3) quel résultat principal ils revendiquent.

Source : <URL complète de l'article + URL officielle de la conférence>

---

## 🔍 Quel Est le Problème ou la Limitation Réelle Identifiée (Sans Spoiler de Solution) ?

Expliquer le point qui coince de manière **très simple, concrète et auto-suffisante** en 1 à 2 paragraphes courts (et, si cela éclaire immédiatement le mécanisme, un schéma Mermaid minimal `flowchart LR` ou un exemple concret chiffré). Distinguer clairement :
- **Ce que l'article suppose ou affirme** (ancré mot pour mot sur `[§x]`, `[Table y]`, `[Eq. z]`).
- **Où cela casse, biaisé ou devient fragile** (limitation explicite des auteurs ou faille cachée repérée façon reviewer), et pourquoi un correctif cosmétique ne suffit pas.
- **Vérification anti-doublon (MCP Consensus + actes `2025–2026+`)** : `1` phrase confirmant après fouille récente si ce verrou reste réellement ouvert (en précisant le statut d'accès MCP Consensus si OAuth requis).

Source : <URL article (`[§x]`, `[Table y]`)>
> « <Citation exacte verbatim d'un court extrait clé de l'article ou d'une limitation officielle> »

---

## 🧪 Qu'a Donné la Mini-Reproduction Gratuite et Rapide ?

- **Statut** : `✅ Reproduit` / `⚠️ Écart constaté` / `⏭️ Non reproduit (raison factuelle : <ex. code privé / dataset > 20 Go / API payante>)`.
- **Si exécutée (`0 CHF`, `<= 15 min`, dossier hors coffre `~/Documents/code/sota-repro/<slug>/`)** :
  - *Périmètre exact testé* : jeu de données / tranche, modèle, graine, commande exécutée et durée réelle.
  - *Résultat publié vs résultat reproduit* : comparaison factuelle directe (zéro spin).
  - *Résultat de la micro-sonde diagnostique* (le cas échéant) : ce que le test ciblé confirme ou infirme sur la limitation.

Source : `<commande exacte exécutée et sortie brute clé ou URL du dépôt officiel>`

---

## 🧠 Quelles Questions d'Amorce Pourraient Guider Ta Propre Intuition ?

- <Question ouverte 1 centrée sur la cause racine du problème — sans souffler la réponse>
- <Question ouverte 2 centrée sur un protocole expérimental, une métrique ou (uniquement si le sujet l'exige — arbitrage Yash `09/12/2026`) une étude humaine possible>
- <Question ouverte 3 centrée sur l'angle qui rendrait une solution difficile à répliquer en un week-end (`Novelty >= 3`)>

---

## 💡 Quelles Premières Intuitions l'Agent Propose-t-il en Complément ?

<details>
<summary>💡 Premières intuitions et pistes de l'agent (ouvrir après ta propre réflexion)</summary>

### Piste 1 — <Nom court du mécanisme candidat> ?
- **Intuition centrale (1 phrase)** : <Comment attaquer la cause racine simplement selon Ockham>.
- **Barrière à l'entrée & Fit conférence** : <Pourquoi ce n'est pas un simple « X + Y » et pourquoi cela vise `Novelty >= 3` / `Soundness >= 3` en `<= 6 mois`>.
- **Risque principal (*Ideation-Execution Gap*)** : <Hypothèse la plus risquée à tester en premier sur un Spike MVP>.

### Piste 2 (optionnelle) — <Angle alternatif (ex. diagnostic formel, benchmark contrôlé, ou étude humaine si pertinent)> ?
- **Intuition centrale (1 phrase)** : <...>.
- **Suite proposée si tu veux creuser** : commenter cette fiche dans SlideFlow pour obtenir un avis critique sans complaisance, concevoir un PoC très rapide (exécuté uniquement après ton accord) puis passer l'idée retenue au crible de `/idea-evaluator` (synopsis 1 page recto-verso + MCP Consensus + second avis aveugle Claude Opus).

</details>
```
