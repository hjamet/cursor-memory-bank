# 🎯 Calibration Novelty & Soundness, Playbook Consensus & Protocole Anti-Sycophantie

Ce document ancre l'évaluation du skill `idea-evaluator` sur la littérature empirique (`2024–2026`), les pratiques communautaires et les calibrages réels de **Yash Raj Shrestha** et **Michalis Vlachos**.

---

## 1. Synthèse Empirique : Pourquoi les Évaluations LLM Naïves Échouent

1. **The Ideation-Execution Gap (Si, Yang & Hashimoto — Stanford, 2024 & ICLR 2026)** :
   - À l'étape d'idéation seule, les chercheurs jugent les idées LLM *plus nouvelles* mais *moins faisables* que les idées humaines.
   - Une fois réellement implémentées (`> 100 h` par projet), **les scores des idées LLM s'effondrent bien plus fortement** sur toutes les dimensions (*Novelty*, *Soundness*, *Effectiveness*) : les hypothèses cachées et les failles de validité n'apparaissent qu'au contact du code et des données.
   - *Conséquence opérationnelle* : toute évaluation d'idée DOIT exiger un **test de failles cachées (*Ideation-Execution Gap*)** et un **Spike MVP de `2–3 semaines`** avant tout investissement lourd.
2. **Instabilité & Biais des Juges LLM (Ai2 *Novelty-Judge-Bench*, *SchNovel*, *IdeaBench*, *ResearchAgent*)** :
   - Les notes absolues sur échelle de Likert souffrent de **sycophantie** (flatterie RLHF), de **biais d'auto-préférence** (récompenser le jargon académique fluide) et d'une forte **sensibilité au prompt**.
   - *4 contre-mesures obligatoires* :
     1. **Grounding bibliographique hostile AVANT toute notation** (Consensus + 2 dernières années de la conférence cible).
     2. **Ancres concrètes calibrées** (ci-dessous) plutôt que des adjectifs abstraits.
     3. **Second avis aveugle cross-modèle** via **Claude Opus** (`claude_subagent.py`) pour casser la chambre d'écho Gemini.
     4. **Comparaison par paires (`A vs B`)** dès qu'Henri hésite entre plusieurs idées.
3. **Hiérarchie Empirique des Motifs de Rejet (ICLR 2024, `n = 2 956` reviews OpenReview)** :
   - Les défauts de **positionnement** tuent un papier bien plus sûrement que l'absence d'une expérience secondaire :
     * *Portée / datasets trop étroits* : **`-0.77 pt`**
     * *Sur-promesse / claim non soutenu* : **`-0.68 pt`**
     * *Nouveauté insuffisante / incrémentale* : **`-0.60 pt`**
     * *Related Work incomplet ou faible* : **`-0.50 pt`**
     * *Absence de barres d'erreur / significativité* : `-0.34 pt`
     * *Demande d'expérience supplémentaire X* : `-0.02 pt`

---

## 2. Échelle Calibrée `1.0 – 4.0` avec Ancres Réelles (Anti-Inflation)

*(Convertir ensuite vers le barème natif de la conférence cible : ex. `1–5` pour ACL ARR, `1–3` pour ICLR.)*

### A. Novelty / Originality (`1.0 – 4.0`) — **Seuil Couperet CORE A = `3.0`**

| Note | Niveau | Définition & Archétype Calibré | Issue Typique |
| :---: | :--- | :--- | :--- |
| **`1.0`** | **Déjà fait / Redondant** | Un papier récent (`2023–2026`) résout déjà la même question avec le même protocole/mécanisme, ou simple changement de dataset/modèle sans insight. | `🔴 Desk/Strong Reject` partout |
| **`2.0`** | **Incrémental / Saturé** | Combine des briques existantes sans nouveau mécanisme (*« X + Y »*, *« rat race »* de modèles), ou traite une question déjà largement couverte. **Ancre réelle Yash/Michalis (`08/12/2026`)** : *étude humaine comparant explications pré-hoc vs post-hoc d'un SLM vs CF sur RecSys* (`3.5` en 2022 $\to$ **`2.0`** en 2026–2027). | `🔴 Reject` en CORE A/A* ; `🟠` CORE B, Demo, Journal ou composant secondaire |
| **`2.5`** | **Borderline / Delta Flou** | Angle intéressant ou combinaison soignée, mais le *Squint Test* échoue face au concurrent le plus proche ou le delta repose surtout sur du prompt engineering / tuning. | `🟡 Pivot mécaniste requis` avant CORE A ; jouable en CORE B / Findings |
| **`3.0`** | **Seuil CORE A (Bon)** | Identifie un **mécanisme d'échec précis** de l'état de l'art et propose une solution ciblée, propre et non triviale (ou un phénomène empirique humain/système véritablement neuf et surprenant, difficilement réplicable en un week-end). | `🟢/🟡` Compétitif en CORE A (ex. RecSys, DIS, CSCW, AIED) si `Soundness >= 3.5` |
| **`3.5–4.0`** | **Fort / Rupture CORE A\*** | Reformulation nette d'un verrou ouvert, unification théorique/algorithmique élégante sans constantes magiques (ex. résolution adaptative des cycles SCC par HodgeRank + Plackett-Luce bayésien + ancres aveugles dans `Synopsis P5`) ou découverte empirique contre-intuitive majeure (ex. *Creator's Illusion* en HCI). | `🟢 GO` en CORE A* (`EMNLP`, `WWW`, `CHI`, `NeurIPS`, `ICLR`, `KDD`) |

### B. Soundness / Methodological Rigor (`1.0 – 4.0`) — **Seuil Couperet = `3.0`**

| Note | Niveau | Définition & Signaux d'Alarme |
| :---: | :--- | :--- |
| **`1.0`** | **Faille Fatale** | Fuite de données, confusion de variables non contrôlée, baseline homme de paille, hypothèse infalsifiable, ou arithmétique/statistique brisée (pseudo-réplication). |
| **`2.0`** | **Fragile / Trous Majeurs** | Manque une baseline forte évidente (`SASRec`, contrôle à calcul égal, régression longueur), pas de test statistique/puissance, pas d'ablation isolant le mécanisme, ou trop de constantes arbitraires. |
| **`3.0`** | **Solide (Seuil CORE A)** | Protocole propre, baselines fortes et équitables, ablations *ceteris paribus*, contrôle des facteurs de confusion majeurs, critère de falsification clair. |
| **`3.5–4.0`** | **Exemplaire** | Pré-enregistrement / contrôles anti-contamination post-2024, analyse par rater/utilisateur individuel, zéro constante magique, protocole aveugle rigoureux (CONSORT / BIBD / effets aléatoires croisés). |

### C. Feasibility `<= 6 Mois` (`1.0 – 4.0`) — **Règle Yash & Michalis (`08/12/2026`)**

| Note | Horizon Réel | Conditions |
| :---: | :--- | :--- |
| **`1.0`** | **`> 9 mois` / Bloqué** | Dépend d'un accès données non sécurisé, d'une étude longitudinale multi-semestres, d'un pré-entraînement massif hors budget GPU, ou d'un recrutement massif irréaliste. |
| **`2.0`** | **`6–9 mois` (Risqué)** | Goulots séquentiels lourds non dérisqués (éthique CER-HEC non déposée + plateforme à coder de zéro + collecte lourde) avec marge `< 20 %` avant la deadline cible. |
| **`3.0`** | **`4–6 mois` (Réaliste)** | Données/codebases déjà accessibles ou spike MVP vérifiable en `2–3 semaines`, budget/GPU disponibles, marge `>= 20–30 %` incluant **J-14 Michalis**. |
| **`3.5–4.0`** | **`2–4 mois` (Rapide & Propre)** | Infrastructure/données prêtes, coût `CHF 0` ou budget déjà approuvé, pipeline DVC direct ou demo déjà fonctionnelle. |

---

## 3. Playbook de Fouille Hostile sur **Consensus** & Actes Récents (`Phase 1`)

**Règle d'or** : ne jamais poser une requête flatteuse (*« benefits of my method X »*). Formuler des requêtes destinées à **trouver le papier qui tue la nouveauté**.

### A. 4 Requêtes Hostiles Types à Lancer sur Consensus (`https://consensus.app/`)
1. **Attaque Frontale (Existence exacte)** : *« Does [Mechanism X] improve [Metric/Task Y] compared to [Strong Baseline Z]? »*
2. **Attaque Saturation (Encombrement)** : *« Systematic review OR survey of [Core Topic] in [Domain] 2024 2025 2026 »*
3. **Attaque Mécanisme Alternatif (Simpler Baseline)** : *« Does [Simple Baseline / Compute Scaling / Heuristic] outperform [Proposed Paradigm] on [Task Y]? »*
4. **Attaque Confound / Limite** : *« Failure modes, biases, or limitations of [Core Assumption] in [Domain] »*

### B. Modes d'Accès à Consensus (par ordre de préférence)
1. **MCP Consensus (`mcp-cli`, serveur `consensus` $\to$ `https://mcp.consensus.app/mcp`)** : si le jeton OAuth `mcp-remote-v1` est absent/expiré, exécuter la reconnexion OAuth furtive autonome via MCP Playwright documentée dans [`../../mcp-manager/SKILL.md`](../../mcp-manager/SKILL.md) sans solliciter Henri (ou API REST `GET https://api.consensus.app/v1/search` / `POST /v1/threads`).
2. **Navigateur Furtif via MCP Playwright (`web-playwright.md`)** : ouvrir `https://consensus.app/` dans l'onglet d'arrière-plan (`--no-tab-group --background`, zéro vol de focus, fermer l'onglet à la fin), exécuter `Pro Search` (ou `Deep Search` pour un Go/No-Go majeur de thèse) et extraire les titres, années, venues, DOIs et conclusions clés.
3. **Export Consensus fourni par Henri** : lire directement le rapport Markdown Consensus si Henri l'a déjà généré dans `notes/`.

### C. Recoupement Obligatoire des 2 Dernières Années de la Conférence Cible
Compléter Consensus par `search_web` et/ou requêtes publiques JSON sans clé :
- **OpenReview (`ICLR`, `NeurIPS`, `ICML`, `ACL ARR`, `WWW`)** : `https://api2.openreview.net/notes/search?query=<mots-clés>&limit=20`
- **OpenAlex (toutes disciplines + ACM/IEEE/arXiv)** : `https://api.openalex.org/works?search=<mots-clés>&filter=from_publication_date:2024-01-01&sort=cited_by_count:desc&per-page=20`
- **Recherche ciblée venue** : `search_web` avec `"<Nom Conférence>" 2025 OR 2026 "<concept clé>"` (ex. `"RecSys" 2025 OR 2026 "LLM" "explanation" "user study"`).

---

## 4. Prompt Canonique du Second Avis Aveugle **Claude Opus** (`Phase 3.2`)

Pour casser tout biais de complaisance ou d'auto-préférence, invoquer `claude_subagent.py` (après contrôle `--quota-only`) avec un brief strictement neutre, **sans révéler ni l'auteur ni notre propre verdict** :

```text
You are a senior, brutally honest Area Chair and Reviewer 2 for <TARGET_VENUE> (<YEAR>).
Default prior: 80% of submissions are rejected. Your sole job is to prevent a PhD student from wasting 6 months on a project that will be rejected.
Do NOT flatter, encourage, or hedge. Do NOT invent citations.

Below are:
1) A 1-page recto-verso research project synopsis;
2) The official review criteria of <TARGET_VENUE>;
3) The 3-5 closest prior papers retrieved from Consensus and recent venue proceedings.

Evaluate this proposal strictly on:
- Novelty / Originality (1.0-4.0 + native venue scale): Is this a genuinely new mechanism/insight (>= 3.0, CORE A) or a combination of existing methods / saturated topic (<= 2.5, CORE B or reject)? Compare explicitly against the listed closest papers.
- Soundness / Methodological Rigor (1.0-4.0 + native venue scale): Expose hidden confounds, weak baselines, statistical/causal flaws, and Ideation-Execution Gap failure modes.
- Feasibility in <= 6 months (1.0-4.0): Identify incompressible bottlenecks (ethics/IRB, data, compute, recruitment).
- Acceptance probability at <TARGET_VENUE> (<10% / 10-25% / 25-45% / >45%) and exact verdict (GO / PIVOT / RE-ROUTE / KILL).
- 1-paragraph Pre-Mortem: the exact Meta-Review rejecting this paper 6 months from now if unchanged.
- Concrete mechanism-level pivots (if salvageable) or best alternative venue/track (Demo, Resource, CORE B, Journal, Supporting component).

[SYNOPSIS]
<coller le synopsis brut>

[VENUE CRITERIA]
<coller la grille de la venue>

[CLOSEST PRIOR ART FROM CONSENSUS & RECENT PROCEEDINGS]
<coller la table des 3-5 concurrents>
```
