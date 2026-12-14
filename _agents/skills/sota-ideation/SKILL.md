---
name: sota-ideation
description: "Mode Full Auto Research autonome & veille SOTA cohérente avec la thèse d'Henri (priorité #1 notation automatique / automated grading, #2 apprentissage assisté par IA & tuteurs, #3 recommandation de contenus d'apprentissage & LLM/SLM) : fouille MCP Consensus et APIs académiques (zéro RAG local), conception d'une idée originale constructive (jamais une simple critique/reproduction négative isolée), implémentation et test PoC autonome en mode autoresearch dans un sandbox isolé (~/Documents/code/auto-research/<slug>/, 0 CHF), contre-validation aveugle obligatoire par Claude Opus (idea-evaluator / 5 critères ECIR), et soumission à Henri — solutions visibles en clair, zéro masquage <details> — UNIQUEMENT si les résultats sont clairement positifs et validés GO publiables par Claude. Inclut aussi Mode 2 d'audit critique d'une idée soumise par Henri. Trigger sur /sota-ideation ou /veille-sota."
aliases:
  - sota-ideation
  - veille-sota
  - ideation-sota
  - paper-scout
  - full-auto-research
---

# 🔭 Skill SOTA Ideation — Mode Full Auto Research Autonome (Thèse & Notation Automatique), PoC *Autoresearch* & Porte Aveugle Claude Opus

> [!IMPORTANT]
> **Rôle Canonique dans le Cycle de Recherche (5 Skills Orthogonaux)** :
> 0. **`sota-ideation` (ÉTAPE 0 — MODE FULL AUTO RESEARCH AUTONOME & AUDIT CRITIQUE)** :
>    - **Mode 1 — Full Auto Research (par défaut depuis le `14/12/2026`)** : explore en autonomie complète la littérature récente (`MCP Consensus` + APIs académiques en ligne, zéro RAG local) strictement alignée sur la thèse d'Henri (**#1 Notation automatique**, **#2 Apprentissage assisté par IA**, **#3 Recommandation éducative & LLM/SLM**), conçoit une **idée réellement originale et constructive**, l'implémente et la teste en mode `/autoresearch` dans un sandbox isolé (`~/Documents/code/auto-research/<slug>/`, `0 CHF`), la soumet à la **contre-validation aveugle de Claude Opus** (`idea-evaluator` + `5` critères ECIR), et **ne remonte à Henri (solutions visibles en clair, zéro `<details>`) que les pépites clairement positives et validées publiables (`🟢 GO`) par Claude**.
>    - **Mode 2 — Audit Critique d'une Idée d'Henri** : évalue sans complaisance toute idée soumise par Henri, puis propose un PoC rapide après accord.
> 1. [`idea-evaluator`](../idea-evaluator/SKILL.md) *(PORTE DE QUALITÉ — Go/No-Go & Contre-Validation Aveugle Claude Opus)* : évalue *Novelty*, *Soundness*, faisabilité `<= 6 mois` et les **5 critères ECIR** (Consensus + Claude Opus aveugle).
> 2. [`autoresearch`](../autoresearch/SKILL.md) *(EXÉCUTION)* : expérimentation itérative *ceteris paribus* + Rasoir d'Ockham (**verrou humain strict sur tous les projets existants d'Henri** ; autonomie complète autorisée exclusivement dans le sandbox isolé `~/Documents/code/auto-research/<slug>/` du Mode 1).
> 3. [`scientific-writing`](../scientific-writing/SKILL.md) *(RÉDACTION)* : prose senior, tableaux, *Limitations* concises, workflow FR $\to$ EN fidèle.
> 4. [`reviewer`](../reviewer/SKILL.md) *(AVAL)* : red-team pré-soumission, relecture officielle et audit papier–code.

> [!CAUTION]
> **Les 5 Invariants Non Négociables (Directives d'Henri Jamet des `09/12` & `14/12/2026` + Retour Yash `09/12/2026`)** :
> 1. **Cohérence Stricte Thèse, Compétences & Priorité Notation Automatique (`14/12/2026`)** : rester impérativement centré sur le cœur de thèse d'Henri et ses articles existants — **Priorité #1 : Notation automatique (*Automated Grading / Scoring / Rubric LLM Grading / HITL Grading*)** ; **Priorité #2 : Apprentissage assisté par IA, tuteurs, métacognition & graphes de connaissances** ; **Priorité #3 : Recommandation de contenus d'apprentissage, estimation de difficulté & LLM/SLM sobres**. Écarter les sujets hors-thèse (ex. tweets génériques sans lien direct avec l'éducation, la recommandation ou l'évaluation).
> 2. **Idée Originale Constructive (`Novelty >= 3.5` & `Soundness >= 3.5`) — ❌ Jamais une Simple Critique/Reproduction Négative Isolée (`14/12/2026`)** : partir d'articles récents (`2025–2026+`) via **MCP Consensus** et APIs académiques (❌ zéro RAG local lourd) pour inventer un **mécanisme nouveau et constructif** qui résout un verrou ouvert (jamais un papier « agressif » qui se contente de montrer qu'un unique article ne marche pas, jamais un simple *prompt tweak* ou *X + Y*, et **sans jamais forcer d'étude utilisateur si le sujet ne l'exige pas** — arbitrage Yash `09/12/2026`).
> 3. **Autonomie Complète en Sandbox Isolé (`0 CHF`) & Sanctuarisation des Projets Existants (`14/12/2026`)** : en Mode 1 (*Full Auto Research*), l'agent est **explicitement autorisé** à implémenter, itérer et tester ses idées de bout en bout selon `/autoresearch` **uniquement dans `~/Documents/code/auto-research/<slug>/`** (jamais dans `VoiceNotes/`, jamais sur les dépôts des projets actifs d'Henri) avec un **budget strict de `0 CHF`** (zéro API commerciale payante sans accord préalable ; jeux de données publics et modèles open-weight / CPU / GPU locaux).
> 4. **Porte Aveugle Impitoyable Claude Opus — Ne Soumettre à Henri QUE les Pépites Validées `🟢 GO` (`14/12/2026`)** : toute preuve de concept doit passer une **contre-validation aveugle par Claude Opus** (`claude_subagent.py`) utilisant [`idea-evaluator`](../idea-evaluator/SKILL.md) (échelles Yash `1–4` + **5 critères ECIR `1–5`**). **Critère couperet de remontée** : résultats empiriques **clairement, fortement positifs et statistiquement significatifs** face à des baselines sérieuses **ET** verdict Claude Opus **`🟢 GO` (CORE A/A\*)** avec `Novelty >= 3.5/4` (`Originality >= 4/5`), `Soundness >= 3.5/4` (`Technical soundness >= 4/5`) et `Overall >= 4/5`. Tout candidat recalé (`PIVOT` non résolu / `RE-ROUTE` / `NO-GO` / gain marginal) est **archivé silencieusement** dans `_agents/memory/sota_ideation_state.json` sans déranger Henri ni créer de fiche candidate ni de `#project`.
> 5. **Transparence Directe des Solutions (`14/12/2026`) — ❌ Fin du Masquage `<details>`** : sur toute fiche validée présentée à Henri (ou réponse en Mode 2), exposer **directement en clair** l'idée de solution proposée, son mécanisme, les résultats du PoC et l'évaluation complète de Claude Opus — **ne plus jamais cacher les pistes dans un bloc `<details>` anti-spoiler**.

---

## 🧭 Quand Activer Ce Skill ? (2 Modes Complémentaires)

- **Mode 1 — Full Auto Research Autonome (Par Défaut)** : déclenché chaque semaine ISO par le watcher SlideFlow `sota-ideation` (**lundi `09h30 Europe/Zurich`**, sondage `15 min`, `reuse_conversation: false`, dédupliqué via `_agents/memory/sota_ideation_state.json`), ou à la demande (`/sota-ideation [thème]`). Suit les **Phases 1 à 6** ci-dessous de bout en bout.
- **Mode 2 — Audit Critique Sans Complaisance sur une Idée Soumise par Henri** : activé dès qu'Henri soumet une idée personnelle :
  1. Fouille hostile via **MCP Consensus** + lecture intégrale des `2–3` PDF concurrents les plus proches (`<appDataDir>/brain/<id>/scratch/`).
  2. Avis critique brutal (prior = rejet, zéro complaisance, solutions/pivots affichés en clair sans `<details>`).
  3. Proposition d'un PoC falsifiable (`0 CHF`, exécuté après accord d'Henri si sur un projet existant, ou directement si Henri demande un test immédiat) puis passage par [`idea-evaluator`](../idea-evaluator/SKILL.md) (Claude Opus aveugle).

---

## 🔬 Protocole du Mode 1 (*Full Auto Research*) en 6 Phases Séquentielles

### Phase 1 — Sélection Thématique Alignée Thèse & Conférence Cible (Anti-Doublon)
Lire [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md), `notes/Veille SOTA et Ideation Recherche.md`, `_agents/memory/sota_ideation_state.json` et [`idea-evaluator/references/venue-rubrics-and-discourse.md`](../idea-evaluator/references/venue-rubrics-and-discourse.md).
1. **Axes strictement cohérents avec la thèse et les compétences d'Henri** (priorité renforcée sur l'Axe 1) :
   - **Axe 1 (PRIORITAIRE) — Notation Automatique & Évaluation Assistée par IA (*Automated Grading / Scoring / Rubric LLM-as-a-Judge / Budgeted HITL Grading*)** : calibration, routage sélectif humain–IA, feedback formatif vérifiable, robustesse aux biais d'évaluation et équité — conférences `ACL / EMNLP (ARR)`, `AAAI`, `NeurIPS / ICLR (Eval)`, `EDM`, `AIED`, `LAK`, `ACM L@S`.
   - **Axe 2 — Apprentissage Assisté par IA, Tuteurs & Graphes de Connaissances (*AI-Assisted Learning, ITS, Knowledge Tracing, Metacognition*)** : `WWW`, `ACM CHI`, `CSCW / PACMHCI`, `ACM DIS`, `LAK`, `AIED`, `ACM L@S`.
   - **Axe 3 — Recommandation de Contenus d'Apprentissage, Estimation de Difficulté & SLM/LLM Sobres (*Educational Content Recommendation & On-Device Recommenders*)** : `ACM RecSys`, `SIGIR`, `ECIR`, `WWW`, `ECML PKDD`, `KDD`, `EDM`.
2. **Critères de conférence** : viser **`CORE A*` / `CORE A`** (ou `CORE B` stratégique `🚆 < 24h` en éducation IA comme `AIED`/`EDM`/`LAK`/`L@S` lorsqu'aligné avec la thématique), vérifier en ligne (`search_web`) la prochaine deadline, le lieu (`🚆 < 24h` / hybride / `✈️`), le rang ICORE et le discours communautaire actuel.

### Phase 2 — Exploration SOTA Intensive (MCP Consensus + APIs Académiques, Zéro RAG Local) & Lecture Intégrale
1. **Canal 1 prioritaire — MCP Consensus (`mcp-cli`)** *(cf. [`mcp-manager`](../mcp-manager/SKILL.md) & [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md))* : poser des questions de cadrage sur les verrous ouverts du thème, identifier les papiers récents (`2024–2026+`), puis vérifier l'absence de solution existante. En cas de jeton `mcp-remote-v1` absent/expiré (`401`), exécuter d'office la reconnexion OAuth furtive Playwright MCP sans solliciter Henri (JSON toujours pipé via `stdin` sous PowerShell 5.1).
2. **Canal 2 complémentaire — APIs Académiques en Ligne (`OpenReview API v2`, `OpenAlex`, `arXiv`, `DBLP / ACL Anthology`, ❌ zéro RAG local)** : balayer les actes récents (`2025–2026+`) et les reviews publiques pour repérer les verrous mécanistiques qui décrochent `Novelty >= 3.5`.
3. **Lecture intégrale obligatoire (`2–3` papiers clés)** : télécharger les PDF complets dans `<appDataDir>/brain/<id>/scratch/` (jamais dans `VoiceNotes/`) et lire intégralement texte, équations, limitations et code public. **Interdiction absolue de travailler sur des abstracts seuls** (`zero-trust.md`).

### Phase 3 — Idéation Originale Constructive & Filtre Anti-Redondance Précoce
1. **Concevoir une idée véritablement originale et constructive** répondant à une cause racine précise identifiée dans les articles lus (mécanisme simple selon Ockham, règle de l'idée unique, cible `Novelty >= 3.5/4` et `Soundness >= 3.5/4` en `<= 6 mois`, sans forcer d'étude utilisateur si inutile). **Interdiction** de proposer un simple papier négatif de reproduction isolée ou un assemblage cosmétique *X + Y*.
2. **Contrôle hostile anti-redondance (MCP Consensus + `search_web` + OpenAlex)** : lancer `3–5` requêtes hostiles pour vérifier que cette idée exacte n'existe pas déjà (constituer la **Kill Table des `3–5` concurrents les plus proches**). Si l'idée échoue au *Squint Test*, pivoter immédiatement vers une autre piste avant d'écrire une ligne de code.

### Phase 4 — Implémentation & Expérimentation Autonome *Autoresearch* (`~/Documents/code/auto-research/<slug>/`)
Exécuter la boucle complète de [`autoresearch`](../autoresearch/SKILL.md) en autonomie dans un sandbox dédié hors coffre (`~/Documents/code/auto-research/<slug>/`, **coût strict `0 CHF`**, zéro API commerciale payante, zéro modification d'un dépôt de projet existant d'Henri) :
1. **Banc de test immuable (`prepare.py`) & baselines sérieuses** : utiliser un benchmark public réaliste et léger (ex. datasets publics de notation automatique / ASAP / Mohler / SciEntsBank / Beetle / éducation / recommandation) avec splits propres sans fuite, graine fixée, et baselines fortes non-hommes de paille (incluant contrôles simples d'Ockham).
2. **Itérations *ceteris paribus* & journal `results.tsv`** : isoler un facteur à la fois, calculer des tests statistiques appariés (Bootstrap / Wilcoxon / permutation) et appliquer sans pitié le Critère d'Ockham (`keep` / `discard`, zéro constante arbitraire).
3. **Critère de passage vers Phase 5** : ne passer à la contre-validation Claude que si la preuve de concept démontre un **gain substantiel, reproductible et statistiquement significatif** sur des baselines crédibles (sinon pivoter `1` fois ou archiver silencieusement en `discarded` dans `_agents/memory/sota_ideation_state.json`).

### Phase 5 — Contre-Validation Aveugle Impitoyable par Claude Opus (`idea-evaluator` / 5 Critères ECIR)
1. Préparer un dossier factuel neutre et complet : synopsis `1` page recto-verso (les 8 blocs de [`idea-evaluator`](../idea-evaluator/SKILL.md)), Kill Table des `3–5` concurrents vérifiés, résultats chiffrés complets du PoC (`results.tsv`, tests statistiques, ablations, limites honnêtes).
2. Vérifier le quota Claude (`python "_agents\scripts-for-skills\claude_subagent.py" --quota-only`) et invoquer **Claude Opus** via `claude_subagent.py` en mode **strictement aveugle et anti-complaisance** (sans révéler aucun score Gemini ni attachement), en exigeant la notation sur :
   - les axes couperets Yash (`1.0–4.0`) : `Novelty`, `Soundness`, `Feasibility <= 6 mois` ;
   - les **5 critères ECIR (`1–5`)** (`Originality`, `Technical soundness`, `Quality of presentation`, `Adequacy of Citations`, `Reproducibility`) + `Relevance` & `Overall` ;
   - un verdict unique (`🟢 GO` / `🟡 PIVOT` / `🟠 RE-ROUTE` / `🔴 NO-GO`) et un *Pre-Mortem* clinique.
3. **Décision de la Porte Claude (Zéro Bruit pour Henri)** :
   - **✅ VALIDÉ (`🟢 GO` Claude Opus)** : `Novelty >= 3.5/4` (`Originality >= 4/5`), `Soundness >= 3.5/4` (`Technical soundness >= 4/5`), `Overall >= 4/5`, PoC fortement positif et faisabilité `<= 6 mois` $\implies$ **passer en Phase 6 (soumission à Henri)**.
   - **🟡 PIVOT / 🟠 RE-ROUTE / 🔴 NO-GO** : si Claude identifie une faille corrigeable rapidement dans le PoC, autoriser au plus `1` itération corrective puis re-soumettre à Claude. Si le candidat n'atteint toujours pas `🟢 GO`, **NE PAS le soumettre à Henri** : consigner une entrée sobre d'archive (`status: discarded`) dans `_agents/memory/sota_ideation_state.json` (et une ligne discrète dans la section archive écartée de `notes/Veille SOTA et Ideation Recherche.md`) pour éviter toute redite.

### Phase 6 — Soumission Propre des Seuls Gagnants Validés à Henri (Solutions Visibles en Clair) & Mise à Jour d'État
1. **Uniquement pour un candidat validé `🟢 GO` par Claude Opus** : créer la fiche dédiée `notes/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.md` selon [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) (illustration originale unique via `image-generator` dans `_attachments/`, `coffre-obsidian.md` : titres `?`, zéro tableau Markdown, `Context-First`, **solutions proposées, résultats PoC et verdict aveugle Claude Opus affichés directement en clair — zéro `<details>`**), sans ajouter `#project` ni `#todo` (Henri décide après lecture s'il promeut le dossier en `#project`).
2. **Mettre à jour `notes/Veille SOTA et Ideation Recherche.md`** (en tête avec badge **`🏆 Validé Claude GO — Prêt pour Revue Henri`** si promu, ou simple ligne dans l'archive interne des pistes explorées & écartées si recalé) et **mettre à jour atomiquement `_agents/memory/sota_ideation_state.json`**.
3. **Clôture `project-memory`** : en cycle autonome (watcher SlideFlow), **NE PAS appeler `project_memory_cli.py feedback`** ; en session interactive ou `/one-shot` déclenchée par Henri, suivre normalement `/one-shot` ou `project-memory`.

---

## 🔄 Boucle d'Auto-Évolution (`/learn` — Rasoir d'Ockham à Taille Constante)

À chaque retour d'Henri, de Yash/Michalis ou de Claude Opus sur un cycle *Full Auto Research*, condenser et calibrer directement ce skill et [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) à taille constante, sans empiler d'annexes.
