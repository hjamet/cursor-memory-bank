---
name: sota-ideation
description: "Veille critique SOTA et idéation scientifique hebdomadaire ou à la demande sur des conférences de haut niveau alignées avec les thèmes de recherche d'Henri : sélection de conférence ciblée (rotation des axes, CORE A*/A, discours et prochaine deadline), lecture intégrale façon reviewer d'un article récent (limites, hypothèses fragiles, angles morts structurels), mini-reproduction partielle gratuite et rapide si faisable pour vérifier les résultats, puis présentation très simple et propre du problème dans Obsidian/SlideFlow pour permettre à Henri de forger sa propre intuition (pistes de l'agent repliées dans un bloc <details> anti-spoiler) avant discussion, /idea-evaluator et PoC. Trigger sur /sota-ideation ou /veille-sota."
aliases:
  - sota-ideation
  - veille-sota
  - ideation-sota
  - paper-scout
---

# 🔭 Skill SOTA Ideation — Veille Critique des Conférences de Haut Niveau, Vérification Empirique & Idéation Centrée sur l'Intuition d'Henri

> [!IMPORTANT]
> **Rôle Canonique dans le Cycle de Recherche (5 Skills Orthogonaux)** :
> 0. **`sota-ideation` (ÉTAPE 0 — EXPLORATION & PROBLÉMATISATION SOTA)** : scrute chaque semaine (ou à la demande) l'état de l'art récent d'une conférence de haut niveau, dissèque un papier récent en mode reviewer, vérifie gratuitement une partie de ses résultats si faisable et expose le problème nu à Henri pour déclencher son intuition.
> 1. [`idea-evaluator`](../idea-evaluator/SKILL.md) *(AMONT — Go/No-Go)* : évalue la *Novelty*, la *Soundness* et la faisabilité `<= 6 mois` d'un synopsis 1 page recto-verso issu de la discussion.
> 2. [`autoresearch`](../autoresearch/SKILL.md) *(EXÉCUTION — strictement sur expériences validées par Henri)* : premiers PoC et expérimentation itérative *ceteris paribus* + Rasoir d'Ockham.
> 3. [`scientific-writing`](../scientific-writing/SKILL.md) *(RÉDACTION)* : prose senior, tableaux, *Limitations* concises, workflow FR $\to$ EN fidèle.
> 4. [`reviewer`](../reviewer/SKILL.md) *(AVAL)* : red-team pré-soumission, relecture officielle et audit papier–code.

> [!CAUTION]
> **Les 4 Invariants Non Négociables (Directive d'Henri Jamet du `09/12/2026`)** :
> 1. **Regard Tourné vers l'Extérieur (Anti-Effet Tunnel)** : ne jamais recycler un défaut de nos propres méthodes en projet autonome ; partir d'une **conférence de haut niveau** et de son **état de l'art externe récent (`2025–2026+`)**.
> 2. **Exigence `Novelty >= 3` & Profondeur Mécanistique** : ignorer les bricolages cosmétiques (*prompt tweaks*, *X + Y*) ; chercher un **verrou structurel, biais d'évaluation, hypothèse cachée ou point de rupture humain–IA** (calibré sur la boussole Yash/Michalis et l'étalon Ghosh et al. NeurIPS 2026) ouvrant potentiellement un papier publiable en `<= 6 mois`.
> 3. **Souveraineté Créative d'Henri (Problème Nu Sans Spoiler)** : exposer le problème **très simplement, proprement et de manière auto-suffisante** (`Context-First`, zéro jargon nu) pour qu'Henri puisse imaginer sa propre intuition ou son propre protocole ; **replier impérativement les premières pistes/intuitions de l'agent dans un bloc `<details>` anti-spoiler** en bas de fiche.
> 4. **Sobriété & Zéro Démarrage Anticipé** : mini-reproduction strictement **gratuite (`0 CHF`, zéro appel API payant), locale et rapide (`<= 15 min`)**, hors coffre dans `~/Documents/code/sota-repro/<slug>/` (jamais dans `VoiceNotes/`). **Zéro création de projet `#project` ni lancement de PoC** avant discussion et feu vert explicite d'Henri.

---

## 🧭 Quand Activer Ce Skill ?

- **En mode automatique hebdomadaire** : déclenché une fois par semaine ISO par le watcher SlideFlow `sota-ideation` (par défaut **lundi `09h30 Europe/Zurich`**, avec rattrapage automatique en cas d'absence, intervalle de sondage SlideFlow standard `15 min`, conversation fraîche `reuse_conversation: false`, dédupliqué multi-PC via `_agents/memory/sota_ideation_state.json`).
- **À la demande (`/sota-ideation [conférence ou thème]`)** : lorsqu'Henri souhaite explorer une conférence précise (ex. `RecSys`, `CHI`, `DIS`, `WWW`, `NeurIPS`, `ECML PKDD`, `ICWSM`, `LAK`, `ACL ARR`) ou un axe thématique particulier pour chercher de nouvelles idées de papiers.

---

## 🔬 Protocole d'Exécution en 5 Phases Séquentielles

### Phase 1 — Sélection de la Conférence Cible & Rotation des Axes (Anti-Doublon)
Lire [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md), `notes/Veille SOTA et Ideation Recherche.md`, `_agents/memory/sota_ideation_state.json` et [`idea-evaluator/references/venue-rubrics-and-discourse.md`](../idea-evaluator/references/venue-rubrics-and-discourse.md).
1. **Rotation équilibrée sur les 4 axes de recherche d'Henri** (sauf cible imposée explicitement par Henri) :
   - **Axe 1 — Recommandation, IR & SLM/LLM** : `ACM RecSys`, `SIGIR`, `ECIR`, `WWW`, `ECML PKDD`, `KDD`, `WSDM`.
   - **Axe 2 — Interaction Humain–IA, Métacognition, Confiance & Systèmes Socio-Techniques** : `ACM CHI`, `CSCW / PACMHCI`, `ACM DIS`, `ICWSM`, `FAccT`.
   - **Axe 3 — Éducation Assistée par IA, Graphes de Connaissances & Évaluation** : `LAK`, `ACM L@S`, `AIED`, `EDM`, `EC-TEL`, `CHI/DIS`.
   - **Axe 4 — Fondations Empiriques LLM/SLM, Évaluation, Mémorisation, Calibration & Raisonnement Sobre** : `NeurIPS` (*Main* & *Evaluations/Datasets*), `ICLR`, `ACL / EMNLP (ARR)`, `AAAI`.
2. **Critères de choix de la conférence de la semaine** :
   - Privilégier **`CORE A*` / `CORE A`** (ou `CORE B` stratégique si accès train `< 24h` et fenêtre courte pertinente), non couverte dans les `3` dernières semaines.
   - Vérifier en ligne (`search_web`) la **prochaine date limite de soumission**, le lieu et l'accessibilité mobilité (`🚆 < 24h` / hybride / `✈️`), le rang ICORE/CORE et le **discours actuel de la conférence** (appels à papiers, thèmes mis en avant, attentes des reviewers).

### Phase 2 — Exploration SOTA & Lecture Intégrale d'un Article Récent Ciblé
1. **Fouille des actes récents (`2025–2026+`)** via les sources publiques gratuites documentées dans [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) (**OpenReview API v2**, **OpenAlex**, **arXiv API**, **DBLP / ACL Anthology / ACM DL**, `search_web`).
2. **Présélection de `3` à `5` articles récents acceptés** dans la conférence cible (jamais un article déjà présent dans `covered_papers` de `_agents/memory/sota_ideation_state.json`), en favorisant les papiers :
   - directement pertinents pour les thèmes d'Henri et représentatifs du discours actuel de la venue ;
   - disposant idéalement d'un **dépôt GitHub / HuggingFace public** et de données accessibles permettant une vérification empirique légère ;
   - portant un claim fort, un protocole d'évaluation ambitieux ou une promesse centrée utilisateur susceptible de cacher un point de rupture non trivial.
3. **Sélection du `1` meilleur candidat & Lecture intégrale obligatoire** :
   - Télécharger le **PDF complet** (dans `<appDataDir>/brain/<id>/scratch/` — jamais dans `VoiceNotes/`) ou lire la version texte intégrale (arXiv HTML/PDF + code public + reviews OpenReview si disponibles).
   - **Interdiction absolue de se limiter à l'abstract ou à un résumé tiers** (`zero-trust.md`).

### Phase 3 — Audit Critique de Reviewer (Failles, Limitations & Vérification d'Originalité)
Examiner l'article avec le regard clinique de [`reviewer`](../reviewer/SKILL.md) (Mode 2/3, ancrage textuel obligatoire `[§x]`, `[Table y]`, `[Eq. z]`, zéro critique inventée) :
1. **Déconstruction du mécanisme et des hypothèses** : quelle est l'hypothèse centrale qui doit tenir pour que le résultat reste vrai ?
2. **Traque des points limitants à fort potentiel scientifique** :
   - *Limitations avouées par les auteurs* qui cachent en réalité un verrou conceptuel (et pas seulement « plus de datasets »).
   - *Failles de validité ou d'évaluation* : confounds (budget de calcul, longueur, position, popularité, familiarité d'interface), métrique proxy qui inverse la réalité (type Ghosh et al.), baselines mal calibrées, fuite de données, absence de test humain sur une promesse d'utilité humaine.
   - *Points de rupture d'échelle ou de sobriété* : méthode coûteuse/fragile qui échoue sur SLM local, hors distribution ou en régime réaliste.
3. **Contrôle rapide anti-redondance** : vérifier via `search_web` / OpenAlex / Consensus qu'un papier récent n'a pas déjà proprement résolu cette faille exacte. Si le problème est déjà clos ou trop trivial (`Novelty <= 2`), basculer sur le candidat #2 avant de rédiger.

### Phase 4 — Mini-Reproduction / Sonde Empirique Gratuite & Rapide (Optionnelle, Bornée)
Vérifier **5 critères cumulatifs obligatoires** avant de lancer le moindre code :
1. **Code officiel public** (GitHub / HuggingFace) ou algorithme minimalement spécifié sans ambiguïté ;
2. **Données ouvertes légères (`< 2 Go`)** ou cas synthétique contrôlé fidèle ;
3. **Coût strictement nul (`0 CHF`)** : zéro appel API commerciale payante, zéro job cluster ;
4. **Budget temps `<= 15 min`** sur CPU ou GPU local du poste courant ;
5. **Isolement strict hors coffre** dans `~/Documents/code/sota-repro/<slug>/` (zéro fichier temporaire ou clone dans `VoiceNotes/`).

- **Si les 5 critères sont remplis** :
  1. **Vérification de reproductibilité** : exécuter une tranche représentative du code officiel et comparer **chiffre pour chiffre** au tableau publié (confirmer si le résultat tient, ou documenter un écart/effondrement reproductible).
  2. **Sonde diagnostique ciblée (1 test simple)** : si faisable dans le même budget, exécuter un micro-test propre exposant empiriquement la limite identifiée en Phase 3 (ex. contrôle manquant, permutation, cas limite, variance multi-graines).
  3. **Règle Fail-Fast** : ne jamais tricher ni masquer un crash du dépôt officiel ; si le dépôt est cassé ou non reproductible, consigner l'erreur exacte comme constat factuel de reproductibilité !
- **Si un critère échoue** (code privé, dataset massif/payant, calcul GPU multi-heures, étude humaine non publique) : **ne pas forcer ni simuler** — écrire explicitement `Reproduction partielle non exécutée` avec la raison factuelle précise et fonder l'audit sur les preuves sourcées de l'article.

### Phase 5 — Présentation Très Simple et Propre dans Obsidian (SlideFlow) & Mise à Jour d'État
1. **Créer la fiche hebdomadaire dédiée** : `notes/Ideation SOTA YYYY MM DD <Conf> <Sujet Court>.md` (nom de fichier avec espaces uniquement, sans `-` ni `_`, illustration originale générée via `image-generator` dans `_attachments/`, strict respect de `coffre-obsidian.md` : titres H1–H4 en questions `?`, zéro tableau Markdown dans les notes Obsidian, `Context-First`, sources primaires complètes) en suivant [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) :
   - **Bloc 1 — En 30 secondes** : conférence, rang CORE, prochaine deadline, mobilité train, lien PDF + code, et résumé ultra-limpide de l'article en 3 phrases sans jargon nu.
   - **Bloc 2 — Le Problème Nu (Expliqué Simplement et Proprement)** : ce que font les auteurs, où ça coince concrètement (exemple simple ou schéma Mermaid sobre), citations exactes `[§x]`/`[Table y]` et bilan factuel de la mini-reproduction (exécutée ou motif d'abstention). **Zéro spoiler de solution ici.**
   - **Bloc 3 — Pour Ta Propre Réflexion** : `2` à `3` questions d'amorce ouvertes et concrètes pour qu'Henri cherche lui-même une intuition, un protocole ou une idée novatrice.
   - **Bloc 4 — `<details><summary>💡 Premières intuitions et pistes de l'agent (ouvrir après ta propre réflexion)</summary>`** : `1` à `2` premières intuitions de piste de solution (mécanisme candidat en 1 phrase, barrière à l'entrée anti-« week-end working paper », pré-estimation lucide `Novelty` / `Soundness` / faisabilité `<= 6 mois`, suite possible après discussion : `/idea-evaluator` $\to$ Spike MVP `/autoresearch`).
2. **Mettre à jour le hub `notes/Veille SOTA et Ideation Recherche.md`** :
   - Ajouter la nouvelle entrée en tête de la section des fiches avec le wikilink `[[notes/Ideation SOTA ...|Titre]]`, `1–2` phrases résumant conférence + problème nu + statut de la mini-reproduction (`✅ Reproduit` / `⚠️ Écart constaté` / `⏭️ Non reproduit (raison)`), et le badge `🆕 À lire`.
   - Mettre à jour `## 🚀 Quelles Sont les Prochaines Étapes ?` uniquement si une fiche attend la lecture/réflexion d'Henri (sans jamais ajouter de `#project` ni `#todo` au hub).
   - *(Les diffs du hub et de la nouvelle fiche sont automatiquement capturés par `unread_baseline_hook.py` pour lecture et commentaires dans SlideFlow.)*
3. **Mettre à jour atomiquement `_agents/memory/sota_ideation_state.json`** :
   - Renseigner `last_run_timestamp` (ISO avec fuseau `Europe/Zurich`), `last_run_date`, `last_iso_week` (`YYYY-Www`), incrémenter `total_runs`, ajouter l'identifiant/titre exact du papier dans `covered_papers`, la conférence dans `covered_venues`, et le chemin relatif dans `last_fiche_path`.
4. **Règle de Clôture `project-memory` (Identique à `dream`)** :
   - **En exécution hebdomadaire autonome (watcher SlideFlow)** : **NE PAS appeler `project_memory_cli.py feedback`** (veille proactive sans session humaine d'Henri ; évite tout faux temps Pomodoro et malus $K$).
   - **En session interactive ou `/one-shot` déclenchée par un commentaire d'Henri** : suivre normalement `/one-shot` ou `project-memory` sur le projet concerné si Henri décide de poursuivre une idée.

---

## 🔄 Boucle d'Auto-Évolution (`/learn` — Rasoir d'Ockham à Taille Constante)

À chaque commentaire d'Henri dans SlideFlow sur une fiche hebdomadaire (conférence trop éloignée, explication encore trop technique, angle trop incrémental, type de mini-reproduction particulièrement utile ou au contraire trop lourd), condenser et ajuster directement ce skill et [`references/ideation-fiche-template.md`](references/ideation-fiche-template.md) à taille constante, sans empiler d'annexes en bas de fichier.
