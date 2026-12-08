# 🏛️ Grilles Officielles, Discours & Stratégie de Venues Cibles (`2025–2026+`)

Ce référentiel cartographie les **grilles réelles de relecture**, le **discours implicite des comités**, les **motifs de rejet mortels** et les **pistes alternatives à fort rendement** (Demo tracks, sous-pistes ciblées, CORE B, revues) pour les conférences et journaux pertinents dans le portefeuille d'Henri.

> [!NOTE]
> **Règle de Fraîcheur (`zero-trust.md`)** : lors de chaque évaluation réelle, vérifier en ligne (`search_web` sur le site officiel de l'édition visée) la date limite exacte et toute mise à jour récente du formulaire de review de la conférence cible.

---

## 1. Conférences CORE A* / A Principales

### 1.1 ACM RecSys *(Recommender Systems — CORE A, soumission typique ~avril)*
- **Grille & Critères clés** : Novelty/Originality (`1–4`/`1–5`), Technical Quality/Soundness, Evaluation Rigor, Relevance to RecSys, Clarity, Reproducibility & Artifact availability.
- **Ce que le comité exige absolument** :
  * **Hygiène d'évaluation stricte** : splits respectant la causalité temporelle (zéro fuite future), baselines modernes **réellement réglées** (ex. `SASRec`, `LightGCN`, `BPR`, jamais de vieux strawmen non tunés), métriques de ranking standards (`NDCG@K`, `Recall@K`, pas de sélection arbitraire).
  * **Compréhension mécaniste** : expliquer *pourquoi* une méthode bat une autre (ex. biais de position, longueur, popularité, *explainability tax*), pas seulement afficher un tableau de scores.
  * **Reproductibilité** : code, hyperparamètres et jeux de données publics multi-domaines (`>= 3` datasets typiques en offline ; `1–2+` domaines bien contrôlés en user study).
- **Tueurs spécifiques** :
  * **Sujet saturé** : *« LLM + explication sur MovieLens »* ou *« comparaison d'explications pré-hoc/post-hoc »* sans mécanisme nouveau $\implies$ plafonne à `Novelty = 2` (calibrage direct de Yash & Michalis `08/12/2026`).
  * Combinaison incrémentale d'un retriever existant + prompt LLM sans méthode propre.
- **Sous-pistes stratégiques** : **Demo Track** (ex. application mobile locale SLM fonctionnelle), **Late-Breaking Results (LBR)**, **Resource / Reproducibility / Industry Track**.

### 1.2 TheWebConf / WWW *(CORE A\*, soumission typique ~octobre ; sous-pistes parfois décalées)*
- **Grille officielle constatée (`WWW 2027` sur OpenReview)** : `Summary`, `Strengths`, `Weaknesses`, `Questions for Authors`, `Final Rating`, `Confidence` (plus `Soundness`/`Novelty`/fit Web dans l'argumentation). Politique stricte anti-review-IA (watermarks/injections anti-LLM dans les PDFs).
- **Ce que le comité exige** :
  * **Ancrage Web explicite** : impact sur l'infrastructure Web, les plateformes en ligne, la recommandation Web, le comportement humain sur le Web ou l'éducation en ligne. Un papier purement ML/NLP sans lien fort au Web est rejeté pour *Out of Scope*.
  * **Échelle et robustesse** : évaluation multi-jeux de données ou déploiement/étude humaine rigoureuse avec contrôles statistiques propres.
- **Sous-pistes stratégiques** : **Resource Track** (datasets/benchmarks), **Web4Good / Special Tracks**, **Demo Track** (taux d'acceptation souvent plus accessibles et plus ciblés que le Main Research Track).

### 1.3 ACL Rolling Review — ARR *(ACL, EMNLP, NAACL — CORE A\*, cycles tous les ~2 mois)*
- **Grille officielle** : `Summary`, `Strengths`, `Weaknesses`, `Questions`, `Soundness` (`1–5` avec demi-points), `Excitement / Impact` (`1–5`, orthogonal à *Soundness*), `Reproducibility`, `Ethics`, `Confidence` (`1–5`), Recommandation (`Award` / `Main Conference` / `Findings` / `Resubmit`).
- **Pare-feu officiel `H1–H17`** : interdit de rejeter sans citer de concurrent (`H3`), pour absence de SOTA (`H5`), pour résultat négatif (`H6`), pour simplicité (`H7`) ou pour limitations honnêtes (`H16`).
- **Discours & réalité** :
  * Très favorable aux **contributions d'évaluation rigoureuse**, aux **méthodes mathématiquement propres (Ockham)**, aux **résultats négatifs mécanistes** et aux **analyses d'alignement / LLM-as-a-Judge** — à condition que les contrôles anti-contamination et les baselines fortes soient irréprochables.
  * Filet intégré : **Findings** absorbe les papiers très solides (`Soundness >= 3.5`) à *Excitement* modéré (`2.5–3.0`).

### 1.4 NeurIPS / ICLR / ICML *(CORE A\* — ML généraliste)*
- **Grilles récentes (`2025–2026`)** :
  * **NeurIPS** : *Contribution Type* obligatoire (*General, Theory, Use-Inspired, Concept & Feasibility, Negative Results*), sous-scores `1–4` (*Quality/Soundness*, *Clarity*, *Significance*, *Originality/Novelty*), *Overall* `1–6`, *Confidence* `1–5`.
  * **ICLR** : échelle compressée `1–4` (*Clear Reject* $\to$ *Clear Accept*), sous-scores `1–3` (*Soundness*, *Presentation*, *Informativeness/Contribution*), *Confidence* `1–4`, 4 questions cardinales (dont *« claims supported? »* sans exiger SOTA).
- **Discours & tueurs empiriques (ICLR `n = 2 956`)** :
  * Barrière de nouveauté **extrême** sur les sujets à la mode (agents LLM, prompt engineering, RAG basique).
  * Ce qui tue le plus vite : **portée étroite (`-0.77`)**, **sur-promesse (`-0.68`)**, **nouveauté incrémentale (`-0.60`)**, **related work incomplet (`-0.50`)**.
  * Exige des **garanties théoriques ou une analyse mécaniste profonde** + ablations complètes multi-graines + contrôle à budget de calcul égal.

### 1.5 ACM KDD *(CORE A\*, 2 cycles/an — ~février & ~août)*
- **Grille** : `Novelty`, `Technical Quality / Soundness`, `Significance / Impact`, `Reproducibility`, `Clarity`.
- **Discours** : très compétitif (`Research Track` exige rupture méthodologique + passage à l'échelle). Le **`Applied Data Science (ADS) Track`** valorise le déploiement réel et l'impact mesurable sur utilisateurs réels (mais rejette les prototypes purement académiques sans validation terrain).

### 1.6 ACM CHI / ACM CSCW (`PACMHCI`) / ACM DIS *(HCI — CORE A\* / A)*
- **Différence fondamentale de discours (Yash `26/10/2026`)** :
  * *« WWW/ML reviewers ask whether arm X beats arm Y. CHI, CSCW and DIS reviewers ask **how humans actually worked with the system, why they believed what they believed, and what a designer should do differently**. »*
- **Spécificités par venue** :
  * **CHI (CORE A\*, ~septembre)** : exigence de contribution HCI claire (phénomène métacognitif, étude empirique mixte quanti+quali, artefact de design), éthique/IRB béton, révision *Revise & Resubmit*.
  * **CSCW / PACMHCI (CORE A, soumissions continues/cycles)** : modèle journal avec **Revise & Resubmit** (idéal pour les études mixtes riches collaboration humain–IA, pratiques de travail et évaluation par les pairs).
  * **DIS (CORE A, ~janvier)** : met au premier plan l'**interface**, la **rationale de design** et l'interaction créative/pédagogique.
- **Tueurs spécifiques HCI** : étude purement quantitative sans compréhension des usages/mécanismes, confusion entre qualité et **familiarité d'interface** (ex. chat linéaire vs canvas), abandon massif des participants, ou recrutement irréaliste dans la fenêtre `<= 6 mois`.

---

## 2. Stratégies de Re-Routage à Haut Rendement (`🟠 RE-ROUTE`)

Avant de jeter une idée solide (`Soundness >= 3.0`) mais insuffisamment disruptive (`Novelty ~ 2.0–2.5`) pour un *Main Track CORE A/A\**, évaluer systématiquement ces **5 voies validées par Yash & Michalis (`08/12/2026`)** :

| Voie de Re-Routage | Profil d'Idée Adapté | Avantage Stratégique |
| :--- | :--- | :--- |
| **1. Demo Track (en conférence CORE A/A\*)** | Système déjà fonctionnel et démontrable (ex. app mobile SLM locale, plateforme interactive enseignants) adossé à une brique recherche | Taux d'acceptation souvent **`40–50 %`** dans une conférence prestigieuse (`WWW`, `RecSys`, `SIGIR`, `AAAI`, `IJCAI`, `KDD`, `CHI Interactivity`) ; faible coût marginal de rédaction. |
| **2. Sous-Piste Ciblée / Resource / Benchmark** | Nouveau jeu de données propre, banc d'essai reproductible, étude négative ou application ciblée | Moins encombrée que les tracks LLM/MAS généralistes ; critères alignés sur l'utilité communautaire. |
| **3. Conférence CORE B Solide** | Combinaison propre et bien évaluée d'approches existantes (`Novelty ~ 2.5`, `Soundness >= 3.5`), étude empirique ciblée | **Acceptation rapide en `<= 6 mois`** pour fermer un chapitre de thèse (`ECML-PKDD`, `ECIR`, `CIKM`, `ECAI`, `UMAP`, `AIED`, `EDM`, `ACM L@S`). |
| **4. Revue Rapide / Extension Journal** | Travail déjà riche, étude utilisateur complémentaire, ou extension `+30 %` d'un papier de conférence | **`Scientific Reports`** (*Nature Portfolio*, revue en `2–3 mois`, APC financés par UNIL, barrière d'entrée focalisée sur la *Soundness* technique plutôt que la *Novelty* spectaculaire — Yash `08/12/2026`), ou **`ACM TOIS` / `ACM TIST` / `DMKD`**. |
| **5. Composant Secondaire d'un Papier Plus Fort** | Étude humaine de validation (ex. perception des explications SLM) dont la thèse seule est trop saturée | Renforce la *Soundness* d'un papier principal centré sur un **nouveau mécanisme algorithmique**, sans porter seul la charge de la *Novelty*. |
