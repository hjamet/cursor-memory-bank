---
name: sota-ideation
description: "Veille critique SOTA et idéation scientifique hebdomadaire ou à la demande sur des conférences de haut niveau alignées avec les thèmes de recherche d'Henri : utilisation intensive du MCP Consensus (recherche d'articles pertinents, réponses à des questions générales de littérature avant téléchargement et lecture intégrale des PDF) et des APIs académiques en ligne (OpenReview, OpenAlex, arXiv, DBLP — zéro RAG local lourd, confirmé par Henri le 09/12/2026) sans jamais forcer d'étude utilisateur si non pertinent (arbitrage Yash 09/12/2026), lecture intégrale façon reviewer et mini-reproduction partielle gratuite, présentation très simple du problème dans Obsidian/SlideFlow (bloc <details> anti-spoiler), et Mode 2 à la demande pour évaluer sans complaisance les idées soumises par Henri puis les tester par un PoC très rapide après validation. Trigger sur /sota-ideation ou /veille-sota."
aliases:
  - sota-ideation
  - veille-sota
  - ideation-sota
  - paper-scout
---

# 🔭 Skill SOTA Ideation — Veille Critique SOTA (MCP Consensus & APIs Académiques), Vérification Empirique & Audit Critique d'Idées

> [!IMPORTANT]
> **Rôle Canonique dans le Cycle de Recherche (5 Skills Orthogonaux)** :
> 0. **`sota-ideation` (ÉTAPE 0 — EXPLORATION SOTA & TRIAGE CRITIQUE D'IDÉES)** : (Mode 1) scrute chaque semaine les actes récents de conférences de haut niveau via **MCP Consensus** et les **APIs académiques en ligne** (zéro RAG local lourd), dissèque un papier récent en mode reviewer, vérifie gratuitement une partie de ses résultats et expose le problème nu à Henri ; (Mode 2) évalue **sans complaisance** toute idée soumise par Henri visant un manque de la littérature ou l'amélioration d'un problème existant, puis propose un **PoC très rapide** (lancé après accord) pour mesurer si le gain est réellement significatif.
> 1. [`idea-evaluator`](../idea-evaluator/SKILL.md) *(AMONT — Go/No-Go)* : évalue la *Novelty*, la *Soundness* et la faisabilité `<= 6 mois` d'un synopsis 1 page recto-verso (Consensus + second avis aveugle Claude Opus).
> 2. [`autoresearch`](../autoresearch/SKILL.md) *(EXÉCUTION — strictement sur expériences validées par Henri)* : expérimentation itérative *ceteris paribus* + Rasoir d'Ockham.
> 3. [`scientific-writing`](../scientific-writing/SKILL.md) *(RÉDACTION)* : prose senior, tableaux, *Limitations* concises, workflow FR $\to$ EN fidèle.
> 4. [`reviewer`](../reviewer/SKILL.md) *(AVAL)* : red-team pré-soumission, relecture officielle et audit papier–code.

> [!CAUTION]
> **Les 4 Invariants Non Négociables (Directives d'Henri Jamet & Retour Yash du `09/12/2026`)** :
> 1. **MCP Consensus + APIs Académiques en Ligne — ❌ Zéro RAG Local Lourd (Anti-Effet Tunnel, confirmé par Henri le `09/12/2026`)** : ne jamais monter ni maintenir de système/index RAG local ; utiliser intensivement le **MCP Consensus** (`mcp-cli`, serveur `consensus`) et les **APIs académiques en ligne** (`OpenReview`, `OpenAlex`, `arXiv`, `DBLP`) sur des articles acceptés en conférences de premier rang (`2025–2026+`, type NeurIPS, ICLR, RecSys, WWW, CHI) pour trouver des articles pertinents, répondre à des questions générales de littérature, télécharger les PDF complets et les lire en détail. Ne jamais recycler un simple défaut de nos propres méthodes en papier autonome.
> 2. **Exigence `Novelty >= 3`, Profondeur Mécanistique & Zéro Étude Utilisateur Forcée** : ignorer les bricolages cosmétiques (*prompt tweaks*, *X + Y*) ; chercher un **verrou structurel, biais d'évaluation, hypothèse cachée ou amélioration vérifiable** ouvrant un papier publiable en `<= 6 mois` (calibré sur Yash/Michalis et l'étalon Ghosh et al. NeurIPS 2026). **Arbitrage Yash (`09/12/2026`)** : **ne jamais forcer une étude utilisateur si le sujet ne l'exige pas** (*« No need to combine user studies if not needed »*) ; une contribution théorique, diagnostique ou algorithmique solide se suffit à elle-même.
> 3. **Souveraineté Créative (Mode 1) & Avis Critique Anti-Complaisance (Mode 2)** : en veille hebdomadaire, exposer le problème **très simplement et sans spoiler** (`Context-First`, pistes de l'agent repliées dans `<details>`) ; lorsqu'Henri soumet une idée, livrer un **avis critique brutal et honnête** (prior = scepticisme, interdiction de valider par réflexe *« c'est une super bonne idée »*) appuyé sur la littérature réelle avant de proposer un PoC ultra-rapide.
> 4. **Sobriété & Verrou Humain Avant Tout PoC** : mini-reproduction et PoC de vérification strictement **gratuits (`0 CHF`, zéro API payante), locaux et rapides (`<= 15–30 min`)**, hors coffre dans `~/Documents/code/sota-repro/<slug>/` (jamais dans `VoiceNotes/`). **Zéro création de `#project` ni exécution de PoC/expérience nouvelle** avant validation explicite d'Henri (`09/12/2026`).

---

## 🧭 Quand Activer Ce Skill ? (2 Modes Complémentaires)

- **Mode 1 — Veille SOTA Hebdomadaire (MCP Consensus & APIs Académiques)** : déclenché automatiquement chaque semaine ISO par le watcher SlideFlow `sota-ideation` (**lundi `09h30 Europe/Zurich`**, sondage `15 min`, `reuse_conversation: false`, dédupliqué via `_agents/memory/sota_ideation_state.json`), ou à la demande (`/sota-ideation [conférence ou thème]`). Suit les **Phases 1 à 5** ci-dessous.
- **Mode 2 — Audit Critique Sans Complaisance & PoC Très Rapide sur une Idée d'Henri** : activé dès qu'Henri soumet une idée visant à combler un manque de la littérature ou améliorer un problème existant :
  1. **Vérification littérature via MCP Consensus + PDF complets** : poser des questions générales et hostiles dans le **MCP Consensus** (`mcp-cli`), recouper avec les actes récents (`2025–2026+` OpenReview/OpenAlex/arXiv), puis **télécharger et lire intégralement les `2–3` PDF les plus proches** (`<appDataDir>/brain/<id>/scratch/`).
  2. **Avis critique brutal (Zéro Complaisance)** : évaluer froidement l'idée selon la doctrine [`idea-evaluator`](../idea-evaluator/SKILL.md) (*est-ce déjà fait ? est-ce un gain réel ou cosmétique ? quels confounds ou hypothèses cachées peuvent la casser ?* — sans forcer d'étude utilisateur si hors sujet). Dire crûment si l'idée est faible, redondante ou fragile.
  3. **Proposition de PoC très rapide (Verrou Humain)** : si l'idée survit au filtre critique (ou si un doute empirique précis subsiste), concevoir un **PoC ultra-léger, gratuit et falsifiable** (`<= 15–30 min`, critère numérique net distinguant amélioration significative vs gain négligeable) et **attendre le feu vert explicite d'Henri** avant exécution.
  4. **Exécution du PoC & Verdict Factuel (après validation d'Henri)** : exécuter le test *ceteris paribus* (hors coffre), comparer les chiffres sans spin et trancher : amélioration réelle ($\to$ `/idea-evaluator` puis `/autoresearch`) ou gain marginal/nul ($\to$ pivot ou abandon immédiat).

---

## 🔬 Protocole du Mode 1 en 5 Phases Séquentielles

### Phase 1 — Sélection de la Conférence Cible & Rotation des Axes (Anti-Doublon)
Lire [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md), `notes/Veille SOTA et Ideation Recherche.md`, `_agents/memory/sota_ideation_state.json` et [`idea-evaluator/references/venue-rubrics-and-discourse.md`](../idea-evaluator/references/venue-rubrics-and-discourse.md).
1. **Rotation équilibrée sur les 4 axes de recherche d'Henri** (sauf cible imposée explicitement par Henri) :
   - **Axe 1 — Recommandation, IR & SLM/LLM** : `ACM RecSys`, `SIGIR`, `ECIR`, `WWW`, `ECML PKDD`, `KDD`, `WSDM`.
   - **Axe 2 — Interaction Humain–IA, Métacognition, Confiance & Systèmes Socio-Techniques** : `ACM CHI`, `CSCW / PACMHCI`, `ACM DIS`, `ICWSM`, `FAccT`.
   - **Axe 3 — Éducation Assistée par IA, Graphes de Connaissances & Évaluation** : `LAK`, `ACM L@S`, `AIED`, `EDM`, `EC-TEL`, `CHI/DIS`.
   - **Axe 4 — Fondations Empiriques LLM/SLM, Évaluation, Mémorisation, Calibration & Raisonnement Sobre** : `NeurIPS` (*Main* & *Evaluations/Datasets*), `ICLR`, `ACL / EMNLP (ARR)`, `AAAI`.
2. **Critères de choix** : privilégier **`CORE A*` / `CORE A`** (ou `CORE B` stratégique `🚆 < 24h`), non couverte dans les `3` dernières semaines. Vérifier en ligne (`search_web`) la **prochaine deadline**, le lieu (`🚆 < 24h` / hybride / `✈️`), le rang ICORE et le **discours actuel de la conférence**.

### Phase 2 — Exploration SOTA Intensive (MCP Consensus + APIs Académiques en Ligne, Zéro RAG Local) & Lecture Intégrale
1. **Canal 1 prioritaire — Utilisation intensive du MCP Consensus (`mcp-cli`)** *(cf. [`mcp-manager`](../mcp-manager/SKILL.md) & [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md))* :
   - Utiliser `consensus` (`$env:MCP_CONFIG_PATH = "$HOME\.config\mcp\mcp_servers.json"`, `mcp-cli info consensus` / `mcp-cli call consensus ...`) pour : (a) **poser des questions générales de cadrage** sur les verrous ouverts du thème ; (b) **identifier rapidement les articles récents les plus pertinents et les manques de la littérature** ; et (c) récupérer titres, DOIs et liens avant téléchargement des PDFs.
   - **Auto-reconnexion OAuth autonome via MCP Playwright (`Fail-Fast`)** : avant appel, vérifier `$HOME\.mcp-auth\mcp-remote-v1\*_tokens.json` (et piper tout JSON via stdin sous PowerShell 5.1 : `'{"query": "..."}' | mcp-cli call consensus search`). Si le jeton est absent, expiré ou refusé (`401`), **ne jamais solliciter Henri** : exécuter immédiatement la procédure de reconnexion OAuth furtive via MCP Playwright documentée dans [`mcp-manager`](../mcp-manager/SKILL.md) (`mcp_remote_no_browser.cjs` + clic `Connect` en onglet arrière-plan + fermeture d'onglet). Ne basculer en repli Playwright (`https://consensus.app/`) + Canal 2 + signalement `Fail-Fast` que si la session navigateur Consensus est elle-même déconnectée.
2. **Canal 2 complémentaire — Balayage Direct des Actes Acceptés via APIs Académiques (`2025–2026+`, ❌ zéro RAG local)** :
   - Compléter Consensus sans monter aucun index RAG local en interrogeant directement **OpenReview API v2** (papiers acceptés + **reviews publiques** de `NeurIPS`, `ICLR`, `WWW`, `ACL ARR`…), **OpenAlex**, **arXiv API** et **DBLP / ACL Anthology**, afin de repérer les familles d'idées qui décrochent `Novelty >= 3` et leurs angles morts transversaux.
3. **Présélection (`3–5` papiers) & Lecture intégrale obligatoire du meilleur candidat** :
   - Exclure tout papier déjà dans `covered_papers` (`sota_ideation_state.json`) ; privilégier les articles alignés avec nos axes, dotés si possible d'un **dépôt GitHub/HF public** et portant un claim fort ou une évaluation susceptible de cacher un point de rupture.
   - **Télécharger le PDF complet** (dans `<appDataDir>/brain/<id>/scratch/` — jamais dans `VoiceNotes/`) et le **lire intégralement** (plus le code et les reviews OpenReview si disponibles). **Interdiction absolue de se limiter à l'abstract** (`zero-trust.md`).

### Phase 3 — Audit Critique de Reviewer (Failles, Limitations & Anti-Redondance Consensus)
Examiner l'article avec le regard clinique de [`reviewer`](../reviewer/SKILL.md) (Mode 2/3, ancrage obligatoire `[§x]`, `[Table y]`, `[Eq. z]`, zéro critique inventée) :
1. **Déconstruction du mécanisme** : quelle hypothèse centrale doit tenir pour que le résultat reste vrai ?
2. **Traque des points limitants à fort potentiel scientifique** :
   - *Limitations avouées* masquant un verrou conceptuel réel (pas « plus de datasets ») ;
   - *Failles de validité ou d'évaluation* : confounds (calcul, longueur, position, popularité, familiarité), métrique proxy inversée (type Ghosh et al.), baselines mal calibrées, fuite de données, ou **absence de test humain uniquement lorsque l'article revendique une utilité humaine** (ne jamais reprocher ni forcer d'étude utilisateur sur un papier purement théorique ou algorithmique — arbitrage Yash `09/12/2026`) ;
   - *Points de rupture d'échelle ou de sobriété* : échec sur SLM local, hors distribution ou en régime réaliste.
3. **Contrôle anti-redondance obligatoire via MCP Consensus** (complété par `search_web` / OpenAlex) : vérifier qu'un papier récent n'a pas déjà résolu cette faille exacte. Si le problème est déjà clos ou trop incrémental (`Novelty <= 2`), basculer sur le candidat #2.

### Phase 4 — Mini-Reproduction / Sonde Empirique Gratuite & Rapide (Optionnelle, Bornée)
Vérifier **5 critères cumulatifs obligatoires** avant de lancer le moindre code : (1) code officiel public ou algorithme non ambigu ; (2) données ouvertes légères (`< 2 Go`) ou cas synthétique fidèle ; (3) **coût `0 CHF`** (zéro API payante, zéro job cluster) ; (4) **budget temps `<= 15 min`** en local ; (5) **isolement hors coffre** dans `~/Documents/code/sota-repro/<slug>/`.
- **Si les 5 critères sont remplis** : exécuter une tranche représentative du code officiel (comparaison **chiffre pour chiffre** au tableau publié), puis, si le budget le permet, **1 micro-sonde diagnostique** exposant la limite de Phase 3. **Règle Fail-Fast** : ne jamais masquer un crash du dépôt officiel ; documenter l'erreur exacte comme constat de reproductibilité.
- **Si un critère échoue** : écrire explicitement `Reproduction partielle non exécutée` avec la raison factuelle précise, sans simuler.

### Phase 5 — Présentation Très Simple et Propre dans Obsidian (SlideFlow) & Mise à Jour d'État
1. **Créer la fiche dédiée** : `notes/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.md` (espaces uniquement, illustration originale unique via `image-generator` dans `_attachments/`, strict respect de `coffre-obsidian.md` : titres `?`, zéro tableau Markdown, `Context-First`, sources primaires) selon [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) :
   - **Bloc 1 — En 30 secondes** : conférence, rang CORE, deadline, mobilité train, lien PDF + code, résumé limpide en 3 phrases sans jargon nu.
   - **Bloc 2 — Le Problème Nu** : ce que font les auteurs, où ça coince concrètement (exemple simple ou schéma Mermaid sobre), citations exactes `[§x]`/`[Table y]`, vérification MCP Consensus et bilan factuel de la mini-reproduction. **Zéro spoiler de solution ici.**
   - **Bloc 3 — Pour Ta Propre Réflexion** : `2–3` questions d'amorce ouvertes pour qu'Henri forge sa propre intuition ou son protocole.
   - **Bloc 4 — `<details><summary>💡 Premières intuitions et pistes de l'agent (ouvrir après ta propre réflexion)</summary>`** : `1–2` pistes candidates (mécanisme en 1 phrase, barrière à l'entrée, pré-estimation `Novelty` / `Soundness` / `<= 6 mois`, sans imposer d'étude utilisateur si inutile, suite possible : avis critique + mini-PoC rapide puis `/idea-evaluator`).
2. **Mettre à jour `notes/Veille SOTA et Ideation Recherche.md`** (entrée en tête avec wikilink, résumé `1–2` phrases, statut repro et badge `🆕 À lire`, sans jamais ajouter `#project` ni `#todo`) et **mettre à jour atomiquement `_agents/memory/sota_ideation_state.json`**.
3. **Clôture `project-memory`** : en veille autonome (watcher SlideFlow), **NE PAS appeler `project_memory_cli.py feedback`** ; en session interactive ou `/one-shot` déclenchée par Henri, suivre normalement `/one-shot` ou `project-memory`.

---

## 🔄 Boucle d'Auto-Évolution (`/learn` — Rasoir d'Ockham à Taille Constante)

À chaque commentaire ou arbitrage d'Henri (ou de Yash/Michalis) sur une fiche SOTA ou un audit d'idée, condenser et ajuster directement ce skill et [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) à taille constante, sans empiler d'annexes.
