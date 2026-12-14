---
name: autoresearch
description: "Protocole scientifique d'expérimentation en 4 étapes inspiré d'Andrej Karpathy et du Rasoir d'Ockham, sous validation humaine obligatoire d'Henri avant toute nouvelle méthode ou expérience supplémentaire : (1) diagnostic rationnel de la cause racine, (2) conception de la solution minimale d'Ockham puis PORTE DE VALIDATION obligatoire d'Henri, (3) test ceteris paribus strictement comparable uniquement après accord explicite, (4) décision Keep/Discard selon le rapport complexité/performance, avec documentation Note Maîtresse + sous-note dédiée. Trigger sur /autoresearch."
aliases:
  - autoresearch
  - auto-research
---

# 🪒 Skill Autoresearch — Expérimentation Scientifique *Ceteris Paribus* & Rasoir d'Ockham

> [!IMPORTANT]
> **Philosophie & Règle d'Or** :
> Face à un problème empirique ou une piste d'amélioration, les modèles de langage ont un biais d'addition : ils empilent des heuristiques, des hyperparamètres et des conditions `if/else` tout en modifiant plusieurs facteurs à la fois (ex. changer de modèle d'embeddings *et* ajouter une surcouche géométrique dans une même expérience), ce qui rend impossible d'identifier la source réelle d'un gain.
> Le skill `/autoresearch` impose une méthode expérimentale stricte en **4 étapes séquentielles** (séparées par une **porte de validation humaine obligatoire avant tout nouveau lancement expérimental**) suivies d'une **documentation systématique à deux niveaux (Note Maîtresse + Sous-Note)**, **que l'idée testée soit conservée (`keep`) ou rejetée (`discard`)**.

> [!CAUTION]
> **VERROU ABSOLU ANTI-EXPÉRIENCES NON VALIDÉES (Directive d'Henri Jamet du `09/12/2026`)** :
> - **Interdiction formelle d'expérimentation unilatérale** : un agent ne doit **JAMAIS** introduire, tester ni exécuter de sa propre initiative une **nouvelle méthode**, une **variante algorithmique**, une **ablation non demandée** ou une **expérience supplémentaire** (y compris pour tester une hypothèse née d'un diagnostic de résultats ou une combinaison `A + B` non actée), afin d'éviter que des résultats non validés ne se mélangent aux expériences décidées par Henri.
> - **Frontière explicite — Correction technique vs Nouvelle expérience** :
>   - **✅ Autorisé immédiatement** : corriger un **bug technique évident**, un **crash** ou un **problème immédiat d'entraînement** sur une expérience **déjà existante et validée par Henri** (sans inventer de nouvelle méthode ni dénaturer le protocole).
>   - **🛑 Validation préalable d'Henri obligatoire sur tout projet existant** : dès qu'il s'agit d'une **hypothèse**, d'une **nouvelle méthode**, de quelque chose de nouveau ou d'une **expérience différente/supplémentaire** sur un projet existant d'Henri, l'agent exécute **uniquement les Étapes 1 et 2** (diagnostic + proposition minimale d'Ockham), **en parle impérativement à Henri** (Note Maîtresse, `## 🚀 Quelles Sont les Prochaines Étapes ?` et réponse chat) et **attend sa validation explicite avant d'exécuter l'Étape 3**.
>   - **🧪 Unique exception explicitement autorisée par Henri (`14/12/2026`) — Sandbox isolé *Auto-Research* (`sota-ideation`, quota SlideFlow `> +5 %`, max `1` session/jour)** : pour explorer de **nouvelles idées de recherche entièrement cloisonnées hors des projets actifs d'Henri** dans `~/Documents/code/auto-research/<slug>/` (`0 CHF`, notes dans `notes/auto-research/` sans `#project`/`#todo`, toutes listées dans `notes/Veille SOTA et Ideation Recherche.md`), l'agent exécute les Étapes 1 $\to$ 4 en autonomie complète, rédige un fichier littéral `synopsis.md` passé **seul** à **Claude Opus** ([`idea-evaluator`](../idea-evaluator/SKILL.md)), **jette immédiatement** tout synopsis non validé `🟢 GO` sans jamais le raffiner, et **s'arrête immédiatement dès validation `🟢 GO`** pour soumettre le synopsis à Henri avant de poursuivre ensemble normalement.

---

## 🔬 Les 4 Étapes Obligatoires d'une Passe `/autoresearch`

### Étape 1 — Diagnostic Rationnel de la Cause Racine dans les Résultats
1. **Inspection médico-légale Entrées/Sorties à l'exécution** : dès que les performances déçoivent ou stagnent, ne jamais se fier à une moyenne agrégée — inspecter directement les **entrées exactes fournies au modèle** (prompts rendus, historiques, candidats, données brutes), les **sorties brutes générées** à l'exécution, les logs d'erreurs et les **cas d'échec stratifiés** par segment ou par dataset.
2. Identifier la **cause rationnelle et mécaniste** du problème observé (ex. effondrement vers des hubs, biais de tokenisation, troncature de contexte, sur-pondération de la loss de justification, doublons d'éditions, fuite de split, ou gain attribué à tort à une surcouche alors que la baseline a changé).
3. Formuler explicitement ce diagnostic sous forme d'hypothèse falsifiable avant d'écrire la moindre ligne de code.

### Étape 2 — Conception de la Solution Minimale selon le Critère d'Ockham & 🚦 Porte de Validation d'Henri
1. Imaginer la solution **la plus simple et épurée possible** répondant directement à la cause identifiée à l'Étape 1 ($\le 1$ opérateur ou paramètre réglé exclusivement sur `DEV`/`VAL`, zéro usine à gaz).
2. Définir simultanément le **contrôle négatif minimal sans surcouche** (ex. l'interpolation linéaire ou le modèle de base nu au même budget de calcul) que la solution devra battre pour prouver son utilité propre.
3. **🚦 Porte de Validation Humaine Obligatoire (`09/12/2026`, sauf sandbox isolé *Full Auto Research* `sota-ideation` autorisé le `14/12/2026`)** : sur tout projet existant d'Henri, si l'expérience n'a **pas encore été explicitement validée par Henri** (nouvelle hypothèse, nouvelle méthode, variante ou expérience supplémentaire — hors simple correction d'un bug évident/crash/problème immédiat d'entraînement sur une expérience existante), **S'ARRÊTER ICI** : soumettre le diagnostic (Étape 1) et le protocole minimal proposé (Étape 2) à Henri dans la Note Maîtresse (`## 🚀 Quelles Sont les Prochaines Étapes ?`) et le chat, et **ne jamais passer à l'Étape 3 sans son accord explicite**.

### Étape 3 — Test *Ceteris Paribus* Strictement Comparable (Un Seul Critère Modifié — Uniquement Après Validation d'Henri)
1. **Sanctuarisation de l'évaluation (`prepare.py` / banc de test immuable)** : utiliser exactement les mêmes jeux de données, les mêmes splits, les mêmes métriques et la même graine aléatoire que les résultats antérieurs.
2. **Isolation stricte d'une seule variable (*Ceteris Paribus*)** : ne modifier **QU'UN SEUL critère par expérience** afin d'avoir la certitude absolue que l'écart mesuré provient uniquement de ce critère. Si deux facteurs doivent être étudiés (ex. taille du modèle et méthode de reranking), exécuter la grille factorielle complète des ablations élémentaires.
3. Consigner chaque run dans un registre tabulaire reproductible (`results.tsv` : identifiant d'expérience, description, métriques par benchmark, moyenne, latence/coût et test statistique apparié face à la baseline).

### Étape 4 — Décision Keep / Discard selon Ockham & Vérification de Synergie des Combinaisons (`A + B`)
Appliquer froidement le **Critère de Simplicité d'Andrej Karpathy** et le **Critère Anti-Constantes Arbitraires** ([`zero-trust.md`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/rules/zero-trust.md)) :
- **Supprimer du code ou une surcouche** en obtenant un résultat égal ou supérieur est une victoire majeure (`keep` — *simplification win*).
- **Ajouter de la complexité** pour un gain marginal, statistiquement non significatif ($p \ge 0.05$) ou battu par un contrôle trivial plus rapide doit être **rejeté** (`discard` + `git reset` du code complexe sur la branche de travail, tout en conservant la trace dans `results.tsv`).
- Ne conserver (`keep`) une addition que si le gain net est substantiel, statistiquement prouvé sur le facteur isolé et largement supérieur au coût de complexité et de latence introduit.
- **Proposition obligatoire des combinaisons gagnantes (`A + B`, directives d'Henri des `01/12` & `09/12/2026`)** : si plusieurs améliorations testées isolément apportent chacune un gain net vérifié ($A > \text{base}$ et $B > \text{base}$), **ne pas s'arrêter à la meilleure isolée** — **proposer explicitement à Henri** l'expérience combinée ($A + B$) (et ne l'exécuter qu'après son feu vert, sauf si elle faisait déjà partie du plan validé) pour vérifier si leurs effets se cumulent en synergie, et ne retenir la combinaison que si $A + B$ surpasse significativement chaque variante plus simple (Ockham). De même, toute roadmap de projet (recherche ou ingénierie) s'organise en **vagues déterministes par dépendances** équilibrant parallélisme sûr et dépendances séquentielles, en appliquant Ockham à chaque étape achevée pour converger de manière monotone et maîtrisée vers le meilleur résultat sans rien oublier.

---

## 📓 Traçabilité Obligatoire dans le Coffre Obsidian (Dans Tous les Cas : `Keep` comme `Discard`)

Qu'une idée testée soit **conservée (`keep`) ou écartée (`discard`)**, un résultat négatif ou d'ablation propre a autant de valeur scientifique qu'un résultat positif et empêche de retester deux fois la même impasse :
1. **Dans la Sous-Note Dédiée (`notes/<Sous-Note Autoresearch Projet>.md`)** :
   - Documenter en détail l'état actuel des expérimentations : la question de recherche, la cause rationnelle testée, la formulation exacte de chaque variante, le protocole *ceteris paribus*, le tableau/extrait complet des métriques (`Source : <chemin results.tsv ou commande>`) et l'analyse du compromis complexité/performance.
2. **Dans la Note Maîtresse du Projet (`notes/<Titre>.md`, diff natif SlideFlow via `_agents/unread_baselines.json`)** :
   - Placer le wikilink `[[notes/<Sous-Note>|Titre]]` sous la section correspondante.
   - Expliquer en **1 à 2 phrases synthétiques** l'idée testée, la raison pour laquelle elle a été conservée ou rejetée selon le Critère d'Ockham, et le résultat chiffré clé suivi de son bloc `Source :` (le diff SlideFlow est capturé automatiquement par `unread_baseline_hook.py`, zéro appel `doc-version`).
