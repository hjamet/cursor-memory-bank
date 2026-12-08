# 📄 Gabarit Canonique — Synopsis de Projet Scientifique 1 Page Recto-Verso (`2 pages max`)

Ce gabarit formalise le format **1 page recto-verso (`2 pages` strictes)** exigé par **Prof. Yash Raj Shrestha** et utilisé avec succès par Henri (calibré sur `notes/Synopsis P5 Budgeted HITL Automated Grading.pdf`, le Catéchisme de Heilmeier et la *Single-Idea Rule* de Simon Peyton Jones).

> [!IMPORTANT]
> **Règle d'Honnêteté Absolue** : un synopsis pré-projet ne contient **jamais** de résultats fabriqués ni de promesses garanties (*« guarantees »*, *« yields a publishable finding »*). Il adopte le ton neutre, factuel et sobre de `briefing` + `scientific-writing` (`I` / `my`, zéro tiret cadratin, zéro cliché IA).

---

## 1. Architecture Obligatoire en 8 Blocs (Page 1 = Problème & Méthode · Page 2 = Évaluation & Exécution)

### En-Tête (4 lignes max)
- **Titre précis et falsifiable** (zéro adjectif infalsifiable type *« Bias-Free »*, *« Optimal »*, *« Accurate and Explainable »*).
- **Target 1** : Conférence / journal principal (`Rang CORE`, deadline réelle ou attendue, dates de conférence).
- **Target 2** : Plans de repli réalistes (`CORE A` / `CORE B` / `Demo Track` / `Journal`, deadlines).
- **Budget & Ressources** : Coût financier exact (`CHF 0` vs Prolific/API) + matériel requis (GPU départementaux, données publiques/privées) + date explicite (`YYYY-MM-DD`).

### Bloc 1 — Encadré *Research Problem* (3–4 lignes, Page 1)
- **Une seule question de recherche falsifiable** répondant à **Heilmeier Q1** en langage clair :
  *« Given [setting & constraints], how can [single core mechanism] solve [specific failure mode of prior art] to improve [exact metric / trade-off] without [ad-hoc heuristics / confounds]? »*
- **Test de Simon Peyton Jones** : si l'encadré nécessite 3 mécanismes indépendants collés ensemble, scinder ou éliminer le superflu avant d'évaluer.

### Bloc 2 — *1. Thesis Fit, Motivation, and Open Literature Gaps* (Page 1)
- **Positionnement thèse (2–3 phrases)** : lien logique avec le pipeline doctoral existant (sans réciter l'historique personnel).
- **État de l'art chiffré (1 paragraphe)** : pourquoi les approches actuelles échouent **avec des chiffres vérifiés issus de papiers réels** (zéro affirmation vague *« LLMs struggle with X »*).
- **2 à 3 Lacunes Ouvertes Précises** : nommer les **3 concurrents les plus proches** (auteurs, année, venue) et le **verrou mécaniste exact** que chacun laisse ouvert.

### Bloc 3 — *2. Proposed Approach and Prior Mathematical / Conceptual Foundations* (Page 1)
- **Briques fondatrices sourcées** : identifier honnêtement ce qui vient de la littérature vs **ce qui constitue le delta original unique** (pour éviter l'étiquette fatale *« simple combinaison X + Y »*).
- **Formulation formelle / mécanisme exact** : 1 équation centrale ou 1 protocole causal/expérimental précis, **sans constante magique arbitraire** (principe anti-constantes arbitraires / Ockham).
- **Pourquoi ce mécanisme répond exactement au verrou du Bloc 2** (lien cause $\to$ remède).

### Bloc 4 — *Figure 1* (Schéma d'Architecture ou de Protocole, Haut de Page 2)
- 1 schéma vectoriel/TikZ ou Mermaid ultra-lisible à taille d'impression illustrant le flux exact entrée $\to$ mécanisme $\to$ sortie (Yash juge la clarté conceptuelle en 30 secondes sur Figure 1).

### Bloc 5 — *3. Benchmarks / Participants, Baselines, and Ablations* (Page 2)
- **Table 1 (Datasets / Protocole Humain)** : jeux de données publics ou plan de recrutement, échelle ($N$), contrôles anti-contamination / anti-biais, rôle exact de chaque corpus.
- **Table 2 (Baselines Publiées vs Méthode Proposée & Ablations)** :
  * Inclure impérativement **le plancher naïf fort** (ex. régression longueur/embeddings, baseline séquentielle récente réglée comme `SASRec`, contrôle à budget de calcul égal) et **le concurrent direct le plus fort** (`2024–2026`).
  * Lister les **ablations chirurgicales** isolant chaque composante du delta revendiqué (*ceteris paribus*).
  * Spécifier les **métriques phares exactes** et le test statistique prévu (sans promesse de significativité).

### Bloc 6 — *4. Falsification Criteria & Concise Limitations* (Page 2)
- **Critère explicite de falsification (2–3 phrases)** : définir à l'avance le résultat négatif précis qui invalide l'hypothèse (*« I will treat the approach as falsified if... »*). Indispensable pour éviter les projets infalsifiables (*« gain insight into... »*).
- **Limitations strictement concises (2 points max, 2–3 phrases)** : conformément à la directive de Yash & Michalis (`08/12/2026`), cibler **1 à 2 limites de périmètre nettes** sans dresser une liste auto-destructrice.

### Bloc 7 — *Gated Execution Plan (`<= 6 Months`)* (Page 2)
- Découper en **3 étapes jalonnées avec portes Go/No-Go** tenant en **`<= 6 mois`** (idéalement `3–5 mois` jusqu'à la soumission) :
  * **Stage 1 (Semaines 1–3 — MVP Spike)** : réimplémentation/baseline la plus simple sur le plus petit dataset + test de l'hypothèse la plus risquée. Si le spike échoue $\to$ arrêt ou pivot immédiat.
  * **Stage 2 (Mois 2–3 — Mécanisme & Ablations / Éthique & Collecte)** : implémentation du mécanisme, ablations *ceteris paribus* (ou approbation CER-HEC + OSF + collecte Prolific).
  * **Stage 3 (Mois 4–5/6 — Passage à l'échelle, Rédaction & J-14 Michalis)** : multi-datasets, rédaction Overleaf, red-team `reviewer Mode 2.A`, soumission.

### Bloc 8 — *Key References* (Pied de Page 2, compact)
- `12 à 20` références réelles, vérifiées (DOI/arXiv/venue exacte), couvrant obligatoirement les **3–5 concurrents les plus proches (`2024–2026`)** et les fondations théoriques.

---

## 2. Grille de Contrôle Rapide Avant Notation (`Phase 0`)

Tout élément absent de la liste ci-dessous doit être marqué `[⚠ MISSING]` avant de lancer la notation :

| # | Contrôle | Question de Vérification |
| :---: | :--- | :--- |
| 1 | **Format 2 pages** | Le synopsis tient-il sur 1 page recto-verso (`~900–1 300` mots + 1 figure + 2 tables) sans noyer l'idée ? |
| 2 | **Unicité de l'idée** | Le cœur du projet tient-il en **1 insight mécaniste réutilisable** plutôt qu'une juxtaposition de 3 idées ? |
| 3 | **Concurrents réels** | Les 3 papiers les plus proches (`2024–2026`) sont-ils nommés avec leur différence exacte ? |
| 4 | **Baseline impitoyable** | Inclut-il la baseline simple mais redoutable qui pourrait tuer l'idée (calcul égal, heuristique, `SASRec`, longueur) ? |
| 5 | **Falsifiabilité** | Sait-on précisément quel résultat empirique oblige à abandonner l'idée dès le premier mois ? |
| 6 | **Goulots `<= 6 mois`** | Les délais incompressibles (CER-HEC/éthique, OSF, Prolific, calcul GPU, J-14 Michalis) tiennent-ils avant la deadline ? |
| 7 | **Zéro constante magique** | Les paramètres clés sont-ils dérivés/appris/ablés plutôt que fixés arbitrairement ? |
| 8 | **Style neutre** | Zéro promesse assurée à 100 %, zéro jargon creux, zéro chiffre fabriqué ? |
