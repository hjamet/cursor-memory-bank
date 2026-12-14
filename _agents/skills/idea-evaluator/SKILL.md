---
name: idea-evaluator
description: "Évaluation critique, honnête et anti-complaisance d'idées scientifiques et de synopsis 1 page recto-verso avant de lancer un projet de recherche : audit de nouveauté (Novelty) et de solidité (Soundness) calibré sur les grilles réelles des conférences (RecSys, WWW, ACL ARR, NeurIPS, ICLR, KDD, CHI, CSCW, DIS), comparaison approfondie avec l'état de l'art via Consensus et les actes des 2 dernières années, second avis aveugle indépendant via Claude Opus, test de faisabilité <= 6 mois, pre-mortem de rejet et arbitrage stratégique (GO CORE A / PIVOT / RE-ROUTE Demo·Sub-track·CORE B·Journal·Composant / NO-GO). Trigger sur /idea-evaluator, /novelty-soundness ou /eval-idea."
aliases:
  - idea-evaluator
  - novelty-soundness
  - eval-idea
  - go-no-go
---

# ⚖️ Skill Idea Evaluator — Audit Critique Novelty, Soundness & Faisabilité (`<= 6 mois`) Avant Lancement

> [!IMPORTANT]
> **Rôle Canonique dans le Cycle de Recherche (5 Skills Orthogonaux)** :
> 0. [`sota-ideation`](../sota-ideation/SKILL.md) *(MODE AUTO-RESEARCH CLOISONNÉ — QUOTA `> +5 %`, MAX 1/JOUR)* : explore en autonomie les papiers SOTA alignés avec la thèse d'Henri (#1 notation automatique, #2 apprentissage IA, #3 recommandation éducative & LLM/SLM), crée un PoC `0 CHF` dans `~/Documents/code/auto-research/<slug>/`, rédige un fichier littéral `synopsis.md` et le passe **seul** à **`idea-evaluator` (Claude Opus aveugle)** : tout synopsis non `🟢 GO` est **jeté immédiatement sans jamais être raffiné**, et toute validation `🟢 GO` entraîne un **arrêt immédiat** pour remise à Henri.
> 1. **`idea-evaluator` (AMONT — Go / No-Go)** : évalue une idée brute ou un synopsis **1 page recto-verso** *avant* d'investir des mois, afin d'éliminer les projets à faible nouveauté ou non publiables en `<= 6 mois`.
> 2. [`autoresearch`](../autoresearch/SKILL.md) *(EXÉCUTION — strictement sur expériences validées par Henri)* : expérimentation itérative *ceteris paribus* & Rasoir d'Ockham.
> 3. [`scientific-writing`](../scientific-writing/SKILL.md) *(RÉDACTION)* : prose senior, chiffres en tableaux, *Limitations* concises, *Related Work* affirmé.
> 4. [`reviewer`](../reviewer/SKILL.md) *(AVAL)* : red-team d'un manuscrit complet rédigé (`Mode 2.A`), relecture officielle (`Mode 2.B`) et audit papier-code (`Mode 3`).

> [!CAUTION]
> **Doctrine Anti-Sycophantie (Yash Raj Shrestha & Michalis Vlachos, `08/12/2026` ; Si et al., Stanford 2024–2026)** :
> - **Prior par défaut = REJET** : dans une conférence CORE A/A* (`~15–25 %` d'acceptation), `75–85 %` des soumissions sont rejetées. Ton métier est de **protéger 6 mois de doctorat**, jamais de rassurer l'auteur.
> - **Zéro vocabulaire complaisant** : bannir *« idée prometteuse »*, *« fort potentiel »*, *« contribution solide »* ou *« publication garantie »* sans preuve empirique face à la littérature la plus proche.
> - **Seuil couperet CORE A/A\*** : **`Novelty < 3.0/4` (ou `< 3.0/5`) OU `Soundness < 3.0` $\implies$ MORT en main track CORE A/A\*** (*« If you get less than 3 in novelty, the paper is dead »*, Yash `08/12/2026`). Une combinaison d'approches existantes ou un sujet saturé plafonne à `2.0–2.5` (CORE B au mieux).
> - **Règle des `<= 6 mois` (« The Game Has Changed »)** : un *working paper* arXiv seul ne vaut plus rien ; si un projet ne peut pas atteindre une **soumission peer-reviewed complète en `<= 6 mois`** (voire moins), il doit être redécoupé, rerouté ou abandonné.

---

## 🧭 Quand Activer Ce Skill ?

- Avant de démarrer un nouveau projet de thèse, un chapitre d'article, une étude utilisateur Prolific ou un dépôt d'amendement éthique / OSF.
- Lorsqu'Henri soumet un **synopsis 1 page recto-verso** (`.pdf`, `.tex`, `.md`) ou une idée brute à calibrer avant de la présenter à **Yash** ou **Michalis**.
- Pour comparer plusieurs idées candidates en **tournoi par paires** (*pairwise ranking*, plus fiable que la notation absolue) et choisir la seule digne d'un créneau de `<= 6 mois`.
- Pour servir de **porte couperet aveugle `1-Shot` obligatoire (Claude Opus)** en fin de boucle autonome **Auto-Research** ([`sota-ideation`](../sota-ideation/SKILL.md), `14/12/2026`) : Antigravity ne transmet **que** le fichier littéral `synopsis.md` à Claude Opus (`Novelty`, `Soundness`, `Feasibility <= 6m` + **5 critères ECIR `/5`**). Si Claude ne valide pas **`🟢 GO`** (`Novelty >= 3.5/4`, `Soundness >= 3.5/4`, critères ECIR `>= 4/5`), le synopsis est **jeté définitivement sans aucun raffinement** ; dès `🟢 GO`, l'agent **s'arrête immédiatement** et remet le synopsis à Henri.
- Pour réévaluer un projet en cours après un rejet ou un signal froid des superviseurs et décider entre **pivot mécaniste**, **re-routage** (Demo track, sous-piste ciblée, CORE B, extension journal, composant secondaire) ou **arrêt net**.

---

## 🔬 Protocole d'Évaluation en 5 Phases Séquentielles

### Phase 0 — Cadrage & Normalisation en Synopsis 1 Page Recto-Verso (`2 pages max`)
Lire [`references/synopsis-template.md`](references/synopsis-template.md).
1. **Si l'entrée est un synopsis existant** (PDF, LaTeX, note Obsidian) : vérifier immédiatement la présence des **8 blocs obligatoires** (Question falsifiable, Gap chiffré de littérature, Mécanisme central unique — *Single-Idea Rule* de Simon Peyton Jones —, Fondations mathématiques/conceptuelles, Datasets/Baselines/Ablations, Critères explicites de falsification, Limites concises, Plan jalonné `<= 6 mois`). Tout bloc manquant ou flou est marqué `[⚠ MISSING]` et pénalise `Soundness` et `Feasibility` (ne jamais combler les trous par complaisance).
2. **Si l'entrée est une idée brute / vocale** : commencer par **formaliser un brouillon honnête de synopsis 1 page recto-verso** en suivant strictement [`references/synopsis-template.md`](references/synopsis-template.md) (zéro métrique inventée, zéro sur-promesse, style neutre `/briefing` + `scientific-writing`), puis soumettre ce synopsis aux Phases 1 à 4.
3. **Test de la Phrase Unique (*Heilmeier Q1*)** : résumer en **1 phrase sans jargon** *(a) le problème exact*, *(b) pourquoi l'état de l'art échoue (mécanisme)*, et *(c) le mécanisme unique proposé*. Si la phrase enchaîne 3+ idées collées par des « et », signaler le risque *« stone soup / combinaison d'existant »*.

### Phase 1 — Fouille Hostile de l'État de l'Art via **Consensus** & Actes des 2 Dernières Années
Lire le playbook de fouille dans [`references/novelty-soundness-calibration.md`](references/novelty-soundness-calibration.md). **Interdiction absolue de noter la nouveauté de mémoire avant d'avoir interrogé Consensus et la littérature récente.**
1. **Interrogation obligatoire de Consensus (`consensus.app`)** — formuler **3 à 5 requêtes hostiles** visant à *démontrer que l'idée existe déjà* (et non à la confirmer) :
   - *Canal 1 (prioritaire)* : serveur MCP officiel Consensus (`mcp-cli`, `https://mcp.consensus.app/mcp` — en cas de jeton OAuth `mcp-remote-v1` absent/expiré, reconnecter en autonomie via MCP Playwright selon [`mcp-manager`](../mcp-manager/SKILL.md) sans solliciter Henri) ou API REST (`https://api.consensus.app/v1/search` / `/v1/threads`).
   - *Canal 2 (défaut navigateur)* : onglet furtif d'arrière-plan via **MCP Playwright** (`web-playwright.md`, zéro vol de focus, fermeture de l'onglet en fin de passe) sur `https://consensus.app/` (Pro Search ou Deep Search, avec filtres d'années récentes), ou exploitation directe d'un rapport Consensus déjà exporté par Henri dans `notes/`.
2. **Contrôle des 2 dernières années de la conférence cible (`2025–2026+`)** : Consensus indexant certains actes récents ou preprints avec latence, recouper impérativement via `search_web` et APIs publiques sans clé (**OpenReview API** `api2.openreview.net`, **OpenAlex** `api.openalex.org`, **DBLP** / **ACM DL** / **arXiv**) les papiers acceptés des **2 dernières éditions** de la conférence cible (recommandation directe de Yash `08/12/2026`).
3. **Table des 3 à 5 Concurrents les Plus Proches (*Kill Table*)** :
   - Pour chaque papier concurrent (vérifié, zéro citation hallucinée) : `Auteurs (Année, Venue)`, `Ce qu'il fait déjà`, `Différence exacte en 2 phrases max`.
   - **Test du Plissement des Yeux (*Squint Test*)** : s'il faut plisser les yeux pour distinguer l'idée des 3 papiers les plus proches, ou si l'idée applique simplement un modèle/LLM connu à un domaine/dataset connu sans insight structurel nouveau, plafonner immédiatement `Novelty <= 2.0`.
4. **Audit d'Encombrement & de Timing (*Crowdedness Check*)** :
   - Le sous-domaine est-il saturé (ex. *explications LLM de recommandations*, *wrappers multi-agents génériques*, *prompt tweaks*) ?
   - **Test Temporel de Yash** : *« Cette idée aurait-elle eu 3,5 en 2022 mais 2,0 en 2026–2027 ? »*
   - **Test de Barrière à l'Entrée (« Weekend-Reproducible Check »)** : une équipe externe équipée d'un LLM peut-elle répliquer un *working paper* équivalent en un week-end ? Si oui, quel actif difficilement réplicable (données propriétaires, étude humaine originale sur un phénomène non saturé, preuve formelle, infrastructure réelle) protège le papier ?

### Phase 2 — Alignement avec la Conférence Cible, son Discours & sa Grille Officielle
Lire [`references/venue-rubrics-and-discourse.md`](references/venue-rubrics-and-discourse.md).
1. **Charger la grille officielle exacte** de la conférence cible (RecSys, WWW, ACL ARR, NeurIPS, ICLR, KDD, CHI, CSCW/PACMHCI, DIS, ou CORE B / revue) et vérifier en ligne si le formulaire de l'édition en cours a changé.
2. **Audit de Fit & Discours Communautaire** :
   - Le problème correspond-il au **type de contribution** valorisé par cette communauté (ex. *RecSys* = validité temporelle + baselines récentes réglées type `SASRec` ; *CHI/CSCW/DIS* = phénomène sociotechnique/métacognitif + design rationale, pas simple victoire `X > Y` ; *WWW* = lien explicite au Web ; *ACL ARR* = *Soundness* + *Excitement* + *H1–H17* ; *NeurIPS/ICLR* = *Contribution Type* déclaré + compréhension mécaniste) ?
3. **Simulation « Reviewer Assisté par LLM » (Yash `08/12/2026`)** :
   - Vérifier les **4 tueurs empiriques** mesurés sur `2 956` reviews ICLR 2024 ([`reviewer/references/data/iclr2024-weakness-analysis.md`](../reviewer/references/data/iclr2024-weakness-analysis.md)) : portée trop étroite (`-0.77`), sur-promesse / claim non soutenu (`-0.68`), nouveauté incrémentale (`-0.60`), *Related Work* incomplet ou défensif (`-0.50`).
   - Signaler tout angle mort que les relecteurs humains **et** les LLMs de relecture attaqueront instantanément.

### Phase 3 — Notation Calibrée, Second Avis Aveugle **Claude Opus** & Test `<= 6 Mois`
Lire [`references/novelty-soundness-calibration.md`](references/novelty-soundness-calibration.md).
1. **Grille de Notation Double (Auto-Audit Calibré)** sur l'échelle harmonisée `1.0–4.0` de Yash (`1 = Poor / Dead`, `2 = Fair / CORE B`, `3 = Good / Seuil CORE A`, `4 = Excellent / CORE A*`) **ET** sur les **5 critères structurels ECIR (`1–5`) intégrés par Henri (`spark #67102`, plus `Relevance` & `Overall`, adaptés à la rubrique exacte de la conférence/piste cible selon Yash `spark #67081`)** :
   - **Axes couperets Yash (`1.0–4.0`)** : **Novelty / Originality** (*Mécanisme nouveau CORE A vs combinaison d'existant CORE B*), **Soundness / Methodological Rigor** (*Baselines non-hommes de paille, zéro confound, puissance, critère de falsification, zéro constante magique*), **Feasibility `<= 6 mois`** (*délais incompressibles, CER-HEC/OSF, calcul GPU, J-14 Michalis, Spike MVP 2–3 sem.*) + **Ideation-Execution Gap Check** *(Si et al., ICLR 2026 : 2 à 3 hypothèses cachées qui cassent dès l'implémentation)*.
   - **5 Critères ECIR (`1–5` : `1 poor`, `2 fair-low`, `3 fair/borderline`, `4 good`, `5 excellent`) + `Relevance` (`1–5`) & `Overall` (`1–5`)** :
     1. **`Originality of the work`** (`1–5`) : delta conceptuel/mécanistique réel face aux 3–5 concurrents les plus proches ;
     2. **`Technical soundness`** (`1–5`) : validité du protocole, baselines, tests statistiques, absence de sur-promesse ;
     3. **`Quality of presentation`** (`1–5`) : focus unique (zéro *conceptual mess*), clarté structurelle et adéquation au gabarit (ex. 3 pages Demo AAAI) ;
     4. **`Adequacy of Citations`** (`1–5`) : couverture complète et juste des concurrents `2024–2026` et des baselines récentes (zéro omission majeure) ;
     5. **`Reproducibility`** (`1–5`) : code/données/prompts/APK/démonstrateur publiables, scripts déterministes, télémétrie réelle reproductible.
2. **Second Avis Aveugle Indépendant via Claude Opus (Anti-Biais d'Auto-Préférence — Yash `08/12/2026`)** :
   - Vérifier les quotas via `python "_agents\scripts-for-skills\claude_subagent.py" --quota-only` (cf. `claude-code/SKILL.md`).
   - Si quota disponible, invoquer `claude_subagent.py` avec le prompt aveugle de [`references/novelty-soundness-calibration.md`](references/novelty-soundness-calibration.md) en transmettant **uniquement** (a) le synopsis / dossier factuel brut, (b) la grille officielle exacte de la conférence/piste cible + les **5 critères ECIR (`1–5`)**, et (c) la table brute des concurrents Consensus / papiers récents de la venue — **sans jamais révéler ta propre note ni l'attachement d'Henri**.
   - **Règle de réconciliation conservatrice** : afficher les deux évaluations côte à côte (`Gemini` vs `Claude Opus`) sur `Novelty`, `Soundness`, `Feasibility` et les **5 critères ECIR**. En cas d'écart `>= 0.5 pt`, retenir par défaut **la note la plus sévère**, sauf preuve factuelle irréfutable montrant une erreur de lecture du second modèle.
3. **Pre-Mortem Brutal (« Rejet dans 6 mois »)** : rédiger en **1 paragraphe clinique** la méta-review exacte d'Area Chair expliquant pourquoi le papier vient d'être rejeté avec `Novelty = 2` ou `Soundness = 2` si rien n'est changé.

### Phase 4 — Verdict, Probabilité de Publication & Routage Stratégique du Portefeuille
Attribuer **un unique verdict principal** sans ambiguïté, accompagné d'une fourchette réaliste de probabilité d'acceptation (`< 10 %`, `10–25 %`, `25–45 %`, `> 45 %`) et d'une matrice d'options concrètes :

| Verdict | Critères Objectifs | Action Recommandée |
| :--- | :--- | :--- |
| **`🟢 GO (CORE A* / A Main Track)`** | `Novelty >= 3.5`, `Soundness >= 3.5`, délai `<= 6 mois`, delta net vs top-3 Consensus, spike 2–3 sem. défini | Proposer à Henri le lancement du **Spike MVP de 2–3 semaines** (`autoresearch` — exécution uniquement après feu vert explicite d'Henri) avant d'engager le reste du budget / éthique. |
| **`🟡 PIVOT AVANT LANCEMENT`** | `Soundness >= 3.0`, mais `Novelty ∈ [2.5, 3.0[` ou confusion méthodologique corrigeable | **Ne pas lancer en l'état.** Proposer **2 à 3 pivots mécanistes précis** capables de faire passer `Novelty >= 3.5` (ex. passer d'une évaluation comparative à un nouveau mécanisme ciblant la cause racine d'échec), puis ré-évaluer. |
| **`🟠 RE-ROUTE (Sous-piste / Demo / CORE B / Journal / Composant)`** | `Soundness >= 3.0`, `Novelty ∈ [2.0, 2.5]` ou avantage applicatif/extension plutôt que rupture algorithmique | Évaluer explicitement : **(1) Demo Track** en conférence CORE A (outil fonctionnel, `~40–50 %` d'acceptation), **(2) Sous-piste ciblée / Resource / Benchmark**, **(3) Conférence CORE B** (`ECML-PKDD`, `ECIR`, `CIKM`, `ECAI`, `UMAP`, `EDM`, `L@S`), **(4) Extension Journal** (`Scientific Reports`, `TOIS`, `TIST`, `CSCW/PACMHCI`), ou **(5) Composant secondaire** intégré dans un papier plus fort. |
| **`🔴 NO-GO / KILL`** | `Novelty <= 2.0` sans pivot crédible, faille fatale de validité, ou horizon `> 6 mois` bloqué | **Stopper immédiatement** avant tout coût irrécupérable (éthique, Prolific, mois de calcul). Archiver le diagnostic en 1 note pour éviter de retester la même impasse. |

*Si plusieurs idées sont soumises simultanément* : exécuter en plus un **tournoi comparatif par paires (`A vs B`)** sur `(Novelty, Soundness, Vitesse <= 6 mois, Barrière à l'entrée)` pour classer les candidats sans inflation de scores absolus.

---

## 📄 Format du Livrable & Persistance Obsidian

1. **En session interactive ou `/one-shot`** : produire un rapport structuré dans une sous-note Obsidian dédiée (ex. `notes/Evaluation Novelty Soundness <Sujet>.md` selon `coffre-obsidian.md` — ou directement dans le chat + mise à jour de la Note Maîtresse si le projet existe déjà ; diffs capturés automatiquement dans SlideFlow, zéro `ask_question`).
2. **Structure minimale du rapport d'évaluation** :
   - **Verdict en tête** (`🟢 GO` / `🟡 PIVOT` / `🟠 RE-ROUTE` / `🔴 NO-GO`) + Synthèse des scores (`Gemini` vs `Claude Opus` : `Novelty /4`, `Soundness /4`, `Feasibility <= 6m /4`, les **5 critères ECIR `/5`** [`Originality`, `Technical soundness`, `Quality of presentation`, `Adequacy of Citations`, `Reproducibility`] + `Relevance /5` & `Overall /5`, `Probabilité d'acceptation`, `Meilleure venue / piste`).
   - **Synthèse Heilmeier (1 phrase) & Audit du Synopsis 1 Page Recto-Verso** (points manquants `[⚠ MISSING]`).
   - **Comparaison État de l'Art (Consensus + 2 Dernières Années de la Venue)** : requêtes exécutées + **Kill Table des 3–5 concurrents les plus proches** + diagnostic d'encombrement.
   - **Évaluation sur la Grille Officielle de la Venue Cible** (Forces réelles, Faiblesses fatales `🔴`, Risques de mauvaise lecture `🟡`, Risques *Ideation-Execution Gap*).
   - **Rétroplanning `<= 6 mois`, Spike MVP `2–3 semaines` & Critère de Falsification**.
   - **Pre-Mortem (Méta-Review de Rejet Probable)** & **Pivots / Re-routages Concrets**.
3. **Boucle `/learn` (Rasoir d'Ockham à taille constante)** : après chaque retour de **Yash**, **Michalis** ou de vrais **reviewers** confirmant ou contredisant une prédiction de ce skill, ajuster les ancres de [`references/novelty-soundness-calibration.md`](references/novelty-soundness-calibration.md) et [`references/venue-rubrics-and-discourse.md`](references/venue-rubrics-and-discourse.md) sans jamais empiler d'annexes redondantes.
