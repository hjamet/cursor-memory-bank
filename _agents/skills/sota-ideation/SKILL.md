---
name: sota-ideation
description: "Mode Auto-Research autonome inspiré d'Andrej Karpathy & piloté par excédent de quota SlideFlow (> +5 % d'avance hebdomadaire, max 1 session/jour, sur le modèle de Left to Solve), strictement cloisonné et centré sur la thèse d'Henri (priorité #1 notation automatique, #2 apprentissage assisté par IA, #3 recommandation éducative & LLM/SLM) : fouille MCP Consensus + APIs en ligne (zéro RAG local), idée constructive originale, PoC autonome 0 CHF dans ~/Documents/code/auto-research/<slug>/, rédaction d'un fichier synopsis.md passé SEUL à Claude Opus (idea-evaluator / 5 critères ECIR), règle couperet ZÉRO-RAFFINEMENT (si Claude ne valide pas GO -> synopsis jeté, passer à une nouvelle idée) et ARRÊT IMMÉDIAT dès validation GO pour remise à Henri (solutions en clair sans <details>, tous les projets listés en liens dans notes/Veille SOTA et Ideation Recherche.md). Inclut Mode 2 d'audit critique. Trigger sur /sota-ideation ou /veille-sota."
aliases:
  - sota-ideation
  - veille-sota
  - ideation-sota
  - paper-scout
  - full-auto-research
---

# 🔭 Skill SOTA Ideation — Mode Auto-Research Autonome (Quota SlideFlow `> +5 %`, Porte `synopsis.md` Claude Opus & Cloisonnement)

> [!IMPORTANT]
> **Rôle Canonique dans le Cycle de Recherche (5 Skills Orthogonaux)** :
> 0. **`sota-ideation` (ÉTAPE 0 — MODE AUTO-RESEARCH AUTONOME CLOISONNÉ & AUDIT CRITIQUE)** :
>    - **Mode 1 — Auto-Research Autonome (Pivot complet du `14/12/2026`)** : déclenché au maximum **1 fois par jour (`Europe/Zurich`)** par le watcher SlideFlow `sota-ideation` **uniquement si l'avance sur le budget hebdomadaire Gemini dépasse `+5 %`** ($\Delta_{\text{budget}} = f_{\text{quota\_rem}} - f_{\text{time\_rem}} > 0.05$, modèle `Left to Solve`). Explore la littérature alignée sur la thèse d'Henri (**#1 Notation automatique**, **#2 Apprentissage assisté par IA**, **#3 Recommandation éducative & LLM/SLM**), crée un PoC `0 CHF` dans le bac à sable isolé `~/Documents/code/auto-research/<slug>/`, rédige un fichier littéral `synopsis.md` et passe **UNIQUEMENT ce fichier `synopsis.md`** à **Claude Opus** (`idea-evaluator` + `5` critères ECIR). **Règle couperet anti-dérive** : si Claude ne valide pas `🟢 GO` $\implies$ **synopsis JETÉ immédiatement (zéro raffinement, passer à une nouvelle idée)** ; dès qu'un synopsis est validé `🟢 GO` $\implies$ **ARRÊT IMMÉDIAT** et remise à Henri (solutions visibles en clair, zéro `<details>`) avant de creuser ensemble comme un projet normal.
>    - **Mode 2 — Audit Critique d'une Idée d'Henri** : évalue sans complaisance toute idée soumise par Henri, puis propose un PoC rapide après accord.
> 1. [`idea-evaluator`](../idea-evaluator/SKILL.md) *(PORTE AVEUGLE CLAUDE OPUS — Go / Discard)* : évalue uniquement le fichier `synopsis.md` sur *Novelty*, *Soundness*, faisabilité `<= 6 mois` et les **5 critères ECIR**.
> 2. [`autoresearch`](../autoresearch/SKILL.md) *(EXÉCUTION)* : expérimentation *ceteris paribus* + Rasoir d'Ockham (**verrou humain strict du `09/12` maintenu sur tous les projets actifs d'Henri** ; autonomie autorisée exclusivement dans le bac à sable isolé `~/Documents/code/auto-research/<slug>/` du Mode 1).
> 3. [`scientific-writing`](../scientific-writing/SKILL.md) *(RÉDACTION)* : prose senior, tableaux, *Limitations* concises, workflow FR $\to$ EN fidèle.
> 4. [`reviewer`](../reviewer/SKILL.md) *(AVAL)* : red-team pré-soumission, relecture officielle et audit papier–code.

> [!CAUTION]
> **Les 6 Invariants Non Négociables (Directives d'Henri Jamet des `09/12` & `14/12/2026` + Retour Yash `09/12/2026`)** :
> 1. **Déclenchement Quota SlideFlow (`> +5 %` d'avance, Max `1` Session/Jour) & Cloisonnement Total (`14/12/2026`)** : le watcher SlideFlow `sota-ideation` vérifie via `agy.exe --output-format json -p /usage` que l'avance budgétaire hebdomadaire $\Delta_{\text{budget}} = f_{\text{quota\_rem}} - \text{clamp}(h_{\text{rem}}/168, 0, 1) > 0.05$ (`gemini-5h > 20 %` si actif, aucune session Auto-Research ou `Left to Solve` déjà active, max `1` session/jour `Europe/Zurich`). Tout le code vit exclusivement dans `~/Documents/code/auto-research/<slug>/` (`0 CHF`, zéro API payante, zéro modification d'un dépôt actif d'Henri) ; toutes les notes vivent dans `notes/auto-research/` (**strictement zéro tag `#project` / `#todo`** pour rester hors `project-memory`) et **CHAQUE projet/piste lancé (validé OU jeté) doit être listé en wikilink dans la note Auto-Research principale `notes/Veille SOTA et Ideation Recherche.md`**.
> 2. **Cohérence Stricte Thèse & Priorité #1 Notation Automatique (`14/12/2026`)** : **Priorité #1 : Notation automatique (*Automated Grading / Scoring / Rubric LLM-as-a-Judge / Budgeted HITL Grading*)** ; **Priorité #2 : Apprentissage assisté par IA, tuteurs, métacognition & graphes de connaissances** ; **Priorité #3 : Recommandation de contenus d'apprentissage, estimation de difficulté & LLM/SLM sobres**. Écarter les sujets hors-thèse.
> 3. **Idée Originale Constructive (`Novelty >= 3.5` & `Soundness >= 3.5`) — ❌ Jamais une Simple Critique/Reproduction Négative Isolée** : partir d'articles récents (`2025–2026+`) via **MCP Consensus** et APIs académiques (❌ zéro RAG local lourd) pour concevoir un **mécanisme nouveau et constructif** (jamais un papier agressif démontant un article isolé, jamais un simple *prompt tweak* ou *X + Y*, et **jamais d'étude utilisateur forcée** — arbitrage Yash `09/12/2026`).
> 4. **Passage STRICT du Seul Fichier `synopsis.md` à Claude Opus & Règle Couperet ZÉRO-RAFFINEMENT (`1-Shot Discard`, `14/12/2026`)** : après le PoC, rédiger littéralement `~/Documents/code/auto-research/<slug>/synopsis.md` (`1` page recto-verso factuelle incluant résultats du PoC et *Kill Table*) et **ne transmettre QUE ce fichier `synopsis.md`** à Claude Opus (`claude_subagent.py` + `idea-evaluator` — *Novelty*, *Soundness*, *Feasibility <= 6m* + **5 critères ECIR `/5`**). **SI CLAUDE NE VALIDE PAS `🟢 GO` : JETER IMMÉDIATEMENT LE SYNOPSIS ET L'IDÉE — INTERDICTION ABSOLUE DE LE RAFFINER, PATCHER OU RE-SOUMETTRE À CLAUDE** (anti-Goodhart). Journaliser la trace dans `notes/auto-research/` (liée dans le hub principal) puis **passer à une idée complètement nouvelle**.
> 5. **Arrêt Immédiat dès Validation `🟢 GO` par Claude Opus (`Stop on GO`, `14/12/2026`)** : dès qu'un synopsis obtient **`🟢 GO`** de Claude Opus (`Novelty >= 3.5/4`, `Soundness >= 3.5/4`, `Originality >= 4/5`, `Technical soundness >= 4/5`, `Overall >= 4/5`), **S'ARRÊTER IMMÉDIATEMENT** — ne PAS continuer à creuser, étendre les expériences ou rédiger un papier. Enregistrer la note validée dans `notes/auto-research/`, ajouter son lien en tête de `notes/Veille SOTA et Ideation Recherche.md` et **la soumettre à Henri** afin qu'il relise le synopsis et reprenne le travail ensemble comme un projet normal (sous le verrou humain du `09/12/2026`).
> 6. **Transparence Directe des Solutions (`14/12/2026`) — ❌ Fin du Masquage `<details>`** : afficher directement en clair l'idée proposée, le synopsis, les résultats du PoC et le verdict complet de Claude Opus — **zéro bloc `<details>` anti-spoiler**.

---

## 🧭 Quand Activer Ce Skill ? (2 Modes Complémentaires)

- **Mode 1 — Auto-Research Autonome sur Excédent de Quota (Par Défaut)** : déclenché par le watcher SlideFlow `sota-ideation` (sondage `15 min`, `reuse_conversation: false`, **max `1` session/jour `Europe/Zurich`** uniquement si $\Delta_{\text{budget}} > +5\,\%$, balise inter-PC `_agents/memory/auto_research_active_lease.json`), ou à la demande (`/sota-ideation [thème]`). Suit les **Phases 1 à 6** ci-dessous.
- **Mode 2 — Audit Critique Sans Complaisance sur une Idée Soumise par Henri** : activé dès qu'Henri soumet une idée personnelle — fouille hostile **MCP Consensus** + lecture intégrale des `2–3` PDF concurrents les plus proches, avis critique honnête en clair (zéro `<details>`), proposition d'un PoC falsifiable `0 CHF` (après accord sur projet existant) puis passage par [`idea-evaluator`](../idea-evaluator/SKILL.md) (Claude Opus aveugle).

---

## 🔬 Protocole du Mode 1 (*Auto-Research Autonome*) en 6 Phases Séquentielles

### Phase 0 — Verrou Journalier & Balise Inter-PC (Obligatoire au Démarrage de Session)
1. En réveil autonome SlideFlow : écrire immédiatement la balise `_agents/memory/auto_research_active_lease.json` (`host`, `updatedAt` UTC, `intervalMin`, `detail`) **et** enregistrer `last_run_date = YYYY-MM-DD` (`Europe/Zurich`) dans `_agents/memory/sota_ideation_state.json` afin de garantir le plafond strict d'**au plus 1 session par jour** sur les deux PC.
2. Vérifier en début de session que $\Delta_{\text{budget}} > 0.05$ via `agy.exe --output-format json -p /usage` (sauf déclenchement manuel explicite `▶` ou demande directe d'Henri).

### Phase 1 — Sélection Thématique Alignée Thèse & Conférence Cible (Anti-Doublon)
Lire [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md), `notes/Veille SOTA et Ideation Recherche.md`, `_agents/memory/sota_ideation_state.json` et [`idea-evaluator/references/venue-rubrics-and-discourse.md`](../idea-evaluator/references/venue-rubrics-and-discourse.md).
1. **Axes strictement cohérents avec la thèse et les compétences d'Henri** (priorité renforcée sur l'Axe 1) :
   - **Axe 1 (PRIORITAIRE) — Notation Automatique & Évaluation Assistée par IA (*Automated Grading / Scoring / Rubric LLM-as-a-Judge / Budgeted HITL Grading*)** : calibration, routage sélectif humain–IA, feedback formatif vérifiable, robustesse aux biais et équité — `ACL / EMNLP (ARR)`, `AAAI`, `NeurIPS / ICLR (Eval)`, `EDM`, `AIED`, `LAK`, `ACM L@S`.
   - **Axe 2 — Apprentissage Assisté par IA, Tuteurs & Graphes de Connaissances (*AI-Assisted Learning, ITS, Knowledge Tracing, Metacognition*)** : `WWW`, `ACM CHI`, `CSCW / PACMHCI`, `ACM DIS`, `LAK`, `AIED`, `ACM L@S`.
   - **Axe 3 — Recommandation de Contenus d'Apprentissage, Estimation de Difficulté & SLM/LLM Sobres** : `ACM RecSys`, `SIGIR`, `ECIR`, `WWW`, `ECML PKDD`, `KDD`, `EDM`.
2. **Critères de conférence** : viser **`CORE A*` / `CORE A`** (ou `CORE B` stratégique `🚆 < 24h` en éducation IA comme `AIED`/`EDM`/`LAK`/`L@S`), vérifier en ligne (`search_web`) la prochaine deadline, le lieu et le discours communautaire actuel.

### Phase 2 — Exploration SOTA Intensive (MCP Consensus + APIs Académiques, Zéro RAG Local) & Lecture Intégrale
1. **Canal 1 prioritaire — MCP Consensus (`mcp-cli`)** *(cf. [`mcp-manager`](../mcp-manager/SKILL.md) & [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md))* : questions de cadrage, repérage de papiers récents (`2024–2026+`) et contrôle anti-redondance. Si le jeton `mcp-remote-v1` est absent/expiré (`401`), exécuter d'office la reconnexion OAuth furtive Playwright MCP sans solliciter Henri (JSON toujours pipé via `stdin` sous PowerShell 5.1).
2. **Canal 2 complémentaire — APIs Académiques en Ligne (`OpenReview API v2`, `OpenAlex`, `arXiv`, `DBLP / ACL Anthology`, ❌ zéro RAG local)** : balayer les actes récents (`2025–2026+`) et reviews publiques.
3. **Lecture intégrale obligatoire (`2–3` papiers clés)** : télécharger les PDF complets dans `<appDataDir>/brain/<id>/scratch/` (jamais dans `VoiceNotes/`) et lire texte, équations, limitations et code public. **Zéro travail sur abstracts seuls** (`zero-trust.md`).

### Phase 3 — Idéation Originale Constructive & Filtre Anti-Redondance Précoce
1. **Concevoir une idée véritablement originale et constructive** répondant à une cause racine précise (mécanisme simple selon Ockham, règle de l'idée unique, cible `Novelty >= 3.5/4` et `Soundness >= 3.5/4` en `<= 6 mois`, sans forcer d'étude utilisateur). **Interdiction** de proposer une simple reproduction négative isolée ou un assemblage cosmétique *X + Y*.
2. **Contrôle hostile anti-redondance (MCP Consensus + `search_web` + OpenAlex)** : lancer `3–5` requêtes hostiles pour constituer la **Kill Table des `3–5` concurrents les plus proches**. Si l'idée échoue au *Squint Test*, passer immédiatement à une autre idée avant de coder.

### Phase 4 — Implémentation & PoC Autonome *Autoresearch* (`~/Documents/code/auto-research/<slug>/`)
Exécuter la boucle de [`autoresearch`](../autoresearch/SKILL.md) en autonomie dans le bac à sable isolé (`~/Documents/code/auto-research/<slug>/`, **coût strict `0 CHF`**, zéro API commerciale payante, zéro modification d'un dépôt actif d'Henri) :
1. **Banc de test immuable (`prepare.py`) & baselines sérieuses** : benchmark public réaliste et léger (ex. datasets publics de notation automatique / ASAP / Mohler / SciEntsBank / Beetle / éducation / recommandation), splits sans fuite, graine fixée, baselines non-hommes de paille et contrôle simple d'Ockham.
2. **Itérations *ceteris paribus* & journal `results.tsv`** : isoler un facteur à la fois, calculer des tests statistiques appariés (Bootstrap / Wilcoxon / permutation) et appliquer sans pitié le Critère d'Ockham (zéro constante arbitraire).
3. **Critère de rédaction du synopsis** : ne rédiger `synopsis.md` que si le PoC démontre un **gain substantiel, reproductible et statistiquement significatif** sur des baselines crédibles (sinon classer directement en `discarded`, créer sa trace cloisonnée dans `notes/auto-research/`, ajouter son lien dans `notes/Veille SOTA et Ideation Recherche.md`, et passer à une idée neuve si la session vient de démarrer ou clore la session du jour).

### Phase 5 — Fichier `synopsis.md` Seul vers Claude Opus & Couperet `1-Shot Discard` / `Stop on GO`
1. **Rédiger littéralement le fichier `~/Documents/code/auto-research/<slug>/synopsis.md`** (`1` page recto-verso stricte suivant [`idea-evaluator/references/synopsis-template.md`](../idea-evaluator/references/synopsis-template.md) : les 8 blocs obligatoires, la *Kill Table* des `3–5` concurrents vérifiés, et les résultats factuels complets du PoC issu de `results.tsv` + tests statistiques + limites honnêtes).
2. **Passer UNIQUEMENT `synopsis.md` à Claude Opus (Zéro Contexte Persuasif)** :
   - Vérifier le quota Claude (`python "_agents\scripts-for-skills\claude_subagent.py" --quota-only`).
   - Invoquer **Claude Opus** via `claude_subagent.py` en mode **strictement aveugle** en lui fournissant **uniquement** : (a) le contenu littéral de `synopsis.md`, et (b) la consigne critique d'[`idea-evaluator`](../idea-evaluator/SKILL.md) (axes Yash `1–4` `Novelty`, `Soundness`, `Feasibility <= 6 mois`, les **5 critères ECIR `/5`** : `Originality`, `Technical soundness`, `Quality of presentation`, `Adequacy of Citations`, `Reproducibility` + `Relevance` & `Overall`, verdict unique `🟢 GO` / `🟡 PIVOT` / `🟠 RE-ROUTE` / `🔴 NO-GO` et *Pre-Mortem*). **Ne jamais transmettre aucun score Gemini, aucun historique de session ni aucune justification externe.**
3. **Couperet Binaire Strict (Zéro Raffinement)** :
   - **✅ VALIDÉ (`🟢 GO` Claude Opus)** : `Novelty >= 3.5/4` (`Originality >= 4/5`), `Soundness >= 3.5/4` (`Technical soundness >= 4/5`), `Overall >= 4/5`, faisabilité `<= 6 mois` $\implies$ **STOP IMMÉDIAT** : ne plus rien creuser ni étendre, passer directement en Phase 6 pour soumettre la note et le synopsis à Henri.
   - **❌ NON VALIDÉ (`🟡 PIVOT` / `🟠 RE-ROUTE` / `🔴 NO-GO` ou scores insuffisants)** : **JETER IMMÉDIATEMENT LE SYNOPSIS ET L'IDÉE**. **INTERDICTION ABSOLUE** de modifier, raffiner, réécrire ou re-soumettre ce synopsis à Claude ! Créer sa note de trace cloisonnée `status: discarded` dans `notes/auto-research/` et l'ajouter en lien dans `notes/Veille SOTA et Ideation Recherche.md` (section Jetés). Ne lancer une idée totalement nouvelle dans la même session que si la session est encore courte et le quota toujours en avance `> +5 %`, sinon clore proprement la session du jour (une nouvelle idée sera explorée lors du prochain réveil quotidien).

### Phase 6 — Traçabilité Cloisonnée Obsidian, Remise à Henri (Si `🟢 GO`) & Clôture Propre
1. **Traçabilité systématique de CHAQUE projet lancé dans `notes/auto-research/` + lien obligatoire dans `notes/Veille SOTA et Ideation Recherche.md`** :
   - **Si validé `🟢 GO` par Claude Opus** : créer `notes/auto-research/Auto-Research YYYY MM DD <Conf> <Sujet Court>.md` selon [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) (illustration unique via `image-generator` dans `_attachments/`, zéro `#project`/`#todo`, zéro tableau Markdown, **synopsis complet, solution proposée, résultats PoC et verdict intégral de Claude Opus visibles en clair sans `<details>`**), l'ajouter **en tête** de la section **🏆 Projets Validés `🟢 GO` par Claude Opus (Prêts pour Revue Henri)** de `notes/Veille SOTA et Ideation Recherche.md` ainsi qu'une action `- [ ] 🚨` de relecture dans `## 🚀 Quelles Sont les Prochaines Étapes ?` pour qu'Henri prenne le relais.
   - **Si jeté (`status: discarded` après PoC ou rejet Claude)** : créer la fiche de trace sobre (sans `image-generator`) `notes/auto-research/Auto-Research YYYY MM DD <Sujet Court>.md` (zéro `#project`/`#todo`) et l'ajouter en wikilink dans la section **🗂️ Projets Lancés puis Jetés** de `notes/Veille SOTA et Ideation Recherche.md`.
2. **Mise à jour d'état & libération de la balise inter-PC** :
   - Mettre à jour atomiquement `_agents/memory/sota_ideation_state.json` (`last_run_date`, `last_run_timestamp`, `total_runs`, `last_axis_index`, `covered_venues`, `covered_papers`, `last_fiche_path`, `projects_history`).
   - Supprimer `_agents/memory/auto_research_active_lease.json` si elle appartient à l'hôte courant, rafraîchir `--safety-hours 192` sur `sota-ideation`, et vérifier localement que le script embarqué du watcher retourne **`exit 0` (`SLEEP`)**.
3. **Clôture `project-memory`** : en cycle autonome (watcher SlideFlow), **NE PAS appeler `project_memory_cli.py feedback`** ; en session interactive ou `/one-shot` déclenchée par Henri, suivre normalement `/one-shot` ou `project-memory`.

---

## 🔄 Boucle d'Auto-Évolution (`/learn` — Rasoir d'Ockham à Taille Constante)

À chaque retour d'Henri, de Yash/Michalis ou de Claude Opus sur un cycle *Auto-Research*, condenser et calibrer directement ce skill et [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) à taille constante, sans empiler d'annexes.
