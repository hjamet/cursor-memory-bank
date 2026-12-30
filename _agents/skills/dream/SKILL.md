---
name: dream
description: Consolidation mémorielle autonome, veille multi-sources, introspection méta-cognitive des conversations et entretien périodique du Digital Brain et du système d'agents.
aliases:
  - dream
---
# 🌙 Skill Dream — Consolidation Mémorielle, Veille & Introspection Méta-Cognitive

> [!TIP]
> **Pipeline Modulaire par Sources, Projets & Introspection Système** : Déclenché automatiquement une fois par jour par le **watcher SlideFlow `dream`** (`12h30 Europe/Zurich`, dédupliqué multi-PC via `morning_sync_state.json`, remplaçant l'ancienne automation cron `daily-dream` depuis le `09/12/2026`). Balayage structuré de 5 sources complémentaires (Emails Spark, Slack, Coffre Obsidian & Voicenotes, Fichiers/Code, et **Introspection Méta-Cognitive des Conversations & de `_agents/`**), réconciliation des Notes Maîtresses des projets impactés, audit global de portefeuille (`0 unreviewed`, `set-score`), polissage mémoriel (`memoire_principale.md`), amélioration continue des règles/skills et mise à jour de la Note Maîtresse de Dream (`Home.md`). *(Tant `Dream_Inbox` que `Left to Solve` sont gérés hors `/dream` par SlideFlow.)*
> **Règles transversales** : Ce skill applique [coffre-obsidian.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/coffre-obsidian.md), [task-tracking.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/task-tracking.md) et [zero-trust.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/zero-trust.md).

---

## 🧭 1. Philosophie & Deux Modes de Fonctionnement

Le skill **Dream** (en référence au processus biologique de consolidation nocturne et de restructuration synaptique) assure à la fois la **veille opérationnelle** sur les projets d'Henri Jamet et l'**introspection méta-cognitive** de l'agent (analyse des conversations récentes, amélioration continue des règles/skills/scripts/notes internes et conseils stratégiques). Sa propre **Note Maîtresse** est [`Home.md`](file:///c:/Users/Jamet/Documents/VoiceNotes/Home.md) (suivie nativement en diff dans SlideFlow via `_agents/unread_baselines.json`, zéro MCP `doc-version`).

1. **Mode Global / Périodique (`/dream` sans argument)** :
   - **Exemption de durée obligatoire & Découplage total de `Dream_Inbox`** *(décisions d'Henri des 28/10 & 30/11/2026)* : `/dream` (`Home.md`) n'a **aucune obligation de durer 45 minutes** — dès qu'il a terminé sa consolidation mémorielle, il s'arrête immédiatement. L'ancien système de consultation/nettoyage Google Drive `Dream_Inbox` (`dream_inbox_cli.py`) a été **complètement supprimé** de `/dream` : le Watcher Google Drive intégré à **SlideFlow** gère désormais automatiquement l'archivage hors coffre, la mise à la corbeille Drive et le lancement `/one-shot`.
   - **Balayage Multi-Sources (5 Axes)** : (1) Emails Spark filtrés, (2) Slack/Messagerie, (3) Coffre Obsidian & Voicenotes, (4) Fichiers externes & Dépôts de code, (5) **Introspection Méta-Cognitive (Transcripts des conversations récentes `brain/*` depuis le dernier Dream + Audit d'hygiène de `_agents/` : `rules/`, `skills/`, `scripts-for-skills/`, `memory/`)**.
   - **🛑 FRONTIÈRE ÉTANCHE `/dream` vs `/one-shot` & `/advance` (Zéro Diagnostic, Zéro Résolution de Bug, Zéro Exécution de Tâche)** *(décision d'Henri, 27/10/2026 ; retrait complet de Left to Solve le `08/12/2026`)* : Ce n'est **jamais** à `/dream` de trouver les réponses aux questions, d'investiguer/diagnostiquer la source des bugs ni d'exécuter les tâches ou piloter les planifications d'autres projets. `/dream` fait **uniquement la recherche minimale pour comprendre le contexte des nouvelles données entrantes** (courriels, Slack, notes quotidiennes `JJ-MM-AAAA.md`, voicenotes, commits, tirage du graphe), puis **consigne, organise, lie les éléments entre eux (`[[...]]`), met à jour les Notes Maîtresses de projets (`notes/<Projet>.md`) et leur section `## 🚀 Quelles Sont les Prochaines Étapes ?` (`- [ ] 🚨 / ⚠️ / 🔵` non cochées — diffs SlideFlow capturés automatiquement dans `_agents/unread_baselines.json`, zéro `doc-version`), et calibre les priorités (`set-score`)**. *(Tant `Dream_Inbox` que le réveil dynamique de `Left to Solve` sur quotas sont désormais gérés 100 % hors `/dream` par SlideFlow.)*
   - **Réconciliation des Notes par Projet Impacté** : Mise à jour pour chaque projet impacté de sa Note Maîtresse selon le format Question-Réponse de `coffre-obsidian.md` (capture des actifs 🔐, section `## 🚀 Quelles Sont les Prochaines Étapes ?` en items `- [ ]` non cochés avec wikilinks nus `[[...]]`, liens entre notes, calibrage `set-score`) — **sans jamais coder, diagnostiquer ni exécuter les tâches, et sans jamais appeler `doc-version`**.
   - **Consolidation & Note Maîtresse `Home.md`** : Garantie `0 unreviewed`, contrôle réaliste de la marge calendaire (buffer 20–30 %), polissage de `_agents/memory/memoire_principale.md`, mise à jour directe des `.md` de gouvernance perfectibles (`_agents/rules/*.md`, `_agents/skills/*/SKILL.md`), génération de `dream_report.md`, et mise à jour de `Home.md` comme Note Maîtresse de `/dream` selon les instructions générales sur les Notes Maîtresses ([coffre-obsidian.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/coffre-obsidian.md) et [task-tracking.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/task-tracking.md), diff natif SlideFlow capturé automatiquement).
2. **Mode Ciblé / Granulaire (`/dream <cible>`)** :
   - Ingestion chirurgicale d'une cible explicite (voicenote, note de projet, courriel, PDF) sans scanner global, réconciliation in-situ de la note maîtresse (avec illustration 16:9 si création/refonte), calibrage `set-score`, garantie `0 unreviewed`, et mise à jour de `memoire_principale.md` et de la Note Maîtresse `Home.md`.

> [!CAUTION]
> **🔐 VERROUILLAGE SÉCURITÉ & EXEMPTION FEEDBACK**
> - **Aucun envoi automatique d'email ou de message** (`spark action send` est STRICTEMENT INTERDIT ; seuls les brouillons sont permis).
> - **Zéro `ask_question` de ressenti** : Dream est un cycle de veille et de maintenance mémorielle ; il se clôture directement sans pop-up `ask_question` (cf. [pomodoro-projets.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/pomodoro-projets.md)).

---

## 🛡️ 2. Filtrage Anti-Bruit & Anti-Marketing Draconien (Email Scanner Spark)

> [!WARNING]
> **RÈGLE CARDINALE** : Si un courriel provient d'un expéditeur automatisé ET n'exige aucune action humaine directe et personnalisée d'Henri pour ses projets réels ⟹ **L'IGNORER TOTALEMENT** (zéro projet créé, zéro action inscrite). En cas de doute, ignorer (faux négatif toléré, faux positif interdit).

| Catégorie | Règle | Exemples Concrets |
| :--- | :--- | :--- |
| **🚫 Blacklist (Ignorer)** | Newsletters, marketing, notifications automatisées de plateformes tierces (y compris **notifications e-mail Microsoft Teams UNIL** — Henri consulte directement ses notifications dans Teams, *règle du 09/12/2026* — et **alertes automatisées Comet Backup UNIL `Marco` / erreurs récurrentes de rétention** — bénignes sans action requise selon Henri, *règle du 15/12/2026*), alertes OAuth de routine, reçus de transport quotidiens, rapports bancaires automatisés | Promotions SaaS, annonces de modèles (Regolo, OpenAI, Anthropic, AWS, Vercel, GitHub hors alerte sécurité vitale ou facture en échec), notifications e-mail Teams UNIL, alertes Comet Backup UNIL (`Marco`), reçus CFF quotidiens |
| **✅ Whitelist (Traiter)** | Personnes physiques identifiées, **auto-envois d'Henri à lui-même (`from:henri.* to:henri.*`, toujours lire intégralement les questions/notes ajoutées au-dessus d'un `Fwd:` et les pièces jointes)**, administrations officielles personnalisées, décisions éditoriales formelles | **Auto-envois Henri** (`henri.jamet.ch@gmail.com`, `henri.jamet@unil.ch`, `lopilopilo24@gmail.com`, `henri_jamet@yahoo.fr`) · **UNIL/HEC/EPFL** (Prof. Yash Raj Shrestha, Prof. Michalis Vlachos, Prof. Pamela Delgado, Yuanjun Feng, Leping Li, Johannes David, Elyes Benchaabane, Amir Bashardoust) · **Étudiants/TAs** (Vânia Pereira, Melvyn Huynh, Guillaume Grand, Gizay Ceylan, Ismael Ouarit Martínez, étudiants AIB) · **Admin & Conférences** (SPoMi, RH UNIL, Décanat HEC, SEPASE, DGFiP, Notaire, TheWebConf/WWW, OpenReview, DMKD, AAAI, ECIR, MSR, FAccT, AAMAS) · **Famille & Proches** (Frédéric, Élisabeth, Joséphine, Marguerite, Hortense, Julien, Annabelle) |

---

## 🎯 3. Règles d'Or de Réconciliation des Projets & d'Introspection Méta-Cognitive

### 3.1 Distinction Stricte `deadline:` vs `milestone:` vs Historique Passé
1. **`deadline: YYYY-MM-DD` (Date Limite Dure)** : Réservé aux échéances réelles et contraignantes (soumissions d'articles, dépôts de fonds de recherche, démarches légales/administratives, engagements contractuels). Aucun projet créatif ou personnel sans contrainte externe ne reçoit de deadline artificielle.
2. **`milestone:` (Jalon Synchrone avec un Tiers)** : Réservé **exclusivement** aux réunions, oraux ou synchronisations d'équipe planifiées (`YYYY-MM-DD`, `"mercredi"`, `"0 14 * * 3"`, `@weekly`), accompagné optionnellement de `next_milestone: "..."`. **Interdiction formelle** d'inventer un `milestone:` pour une étape interne de code/rédaction ou à partir d'une expression orale floue (« d'ici une semaine » ➔ simple élément dans les prochaines étapes).
3. **Zéro Échéance Passée** : Toute date antérieure ou révolue (< date/heure du jour) appartient à l'historique de la note et doit être purgée des champs frontmatter `deadline:` / `milestone:` et des tableaux d'échéances futures.

### 3.2 Réconciliation Non-Destructive, Section `## Skills`, Actifs Critiques 🔐 & Conventions du Coffre
Chaque projet impacté est mis à jour dans sa note maîtresse unique (`notes/<Nom du Projet>.md` ou racine) selon [coffre-obsidian.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/coffre-obsidian.md) et [task-tracking.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/task-tracking.md) :
- **Section `## Skills` en haut de note (Skills Intra-Projet à Chargement Paresseux)** : maintenir sous le H1 et l'illustration la section `## Skills` listant sous forme de puces `- [[skills/<nom>|Titre]] — <condition de lecture obligatoire en Lazy Loading>` les savoir-faire du projet stockés dans `skills/` (relation Many-to-Many, affinés via `/learn` à taille constante par Rasoir d'Ockham).
- **Accumulation non-destructive** : ne jamais supprimer d'informations de fond ou d'historique.
- **Style Question-Réponse sourcé** : titres en questions explicites (`## ... ?`), 1–2 phrases d'explication directe, puis `Source : <ancre>` et citation exacte en bloc.
- **Capture systématique des actifs critiques 🔐** : consigner immédiatement tout URL, portail, identifiant, code de réunion Teams/Zoom, numéro de dossier ou contact technique.

### 3.3 Calibrage Agent (`set-score`) vs Session Utilisateur (`feedback`) & Rigueur Anti-Biais
- **En cycle Dream / Veille, utiliser EXCLUSIVEMENT `set-score "<Projet>" <score_1_100>`** (ou `feedback "<Projet>" finished` / `non-projet`). Ne **jamais** appeler `feedback ok / less-often / more-often` lors d'un cycle Dream afin de ne pas simuler une fausse session de travail d'Henri ($K=0.0$ préservé).
- **Sanctuarisation des projets clos (`status: completed` / `#done`)** : ne jamais réactiver ni scorer un projet clos sans demande explicite d'Henri.
- **Grille de Rigueur Réaliste (Anti-Sycophantie & Buffer 20–30 %)** :
  - Évaluer le temps restant en jours ouvrés réels face aux dépendances séquentielles incompressibles (passations Prolific, calculs GPU, rédaction LaTeX, relecture des directeurs à J-14).
  - Marge résiduelle $< 20\text{–}30\,\%$ ou blocage critique non résolu ➔ **Urgence critique (`set-score` 85–100)** et signalement franc à Henri.
  - Marge confortable ($> 30\,\%$) ➔ **Rythme nominal (`set-score` 40–75)**.
  - Projet très en avance ou sans échéance proche ➔ **Espacement (`set-score` 10–35)**.

### 3.4 🧠 Introspection Méta-Cognitive & Auto-Amélioration (`_agents/` & Conversations)
À chaque cycle `/dream` global, l'agent analyse :
1. **Les conversations récentes (`<appDataDir>\brain\<conv-id>\`)** intervenues depuis le dernier `last_sync_timestamp` :
   - Quelles corrections, préférences ou remarques récurrentes Henri a-t-il formulées ?
   - Quels blocages techniques, erreurs d'outils ou pertes de temps ont eu lieu ?
   - Quelles tâches ou suivis implicites évoqués en conversation risquent d'être oubliés s'ils ne sont pas ancrés dans les notes de projet ?
2. **L'hygiène et la pertinence de `_agents/`** (`rules/*.md`, `skills/*/SKILL.md`, `scripts-for-skills/`, `memory/memoire_principale.md`, `memory/index_principal.md`) :
   - **Auto-correction immédiate des `.md` de gouvernance et de mémoire** : purge des règles dupliquées ou obsolètes dans `memoire_principale.md`, alignement DRY des skills avec `_agents/rules/` *(Note Multi-PC : Henri utilise deux postes Windows synchronisés, `C:\Users\hjamet\` à l'UNIL et `C:\Users\Jamet\` sur son PC personnel — aucun de ces deux chemins n'est une erreur)*.
   - **Propositions d'améliorations et conseils à Henri** : améliorations d'outils/scripts à lancer, bonnes pratiques de workflow à adopter, et angles morts détectés sur l'équilibre de son portefeuille de projets.

---

## 🌐 4. Pipeline d'Exécution du Mode Global (6 Étapes)

```mermaid
flowchart TD
    E1["Étape 1 : Contexte (memoire_principale.md, index_principal.md, Home.md, list --json)"] --> E2
    subgraph E2["Étape 2 : Balayage Multi-Sources (5 Axes)"]
        S1["📬 1. Emails Spark (Filtrage §2)"]
        S2["💬 2. Slack / Messagerie"]
        S3["📝 3. Vault Obsidian & Voicenotes"]
        S4["📁 4. Fichiers Externes & Dépôts Code"]
        S5["🧠 5. Introspection Conversations & _agents/"]
    end
    E2 --> E3["Étape 3 : Réconciliation des Notes par Projet Impacté"]
    E3 --> E4["Étape 4 : Audit Global Portefeuille (0 unreviewed, Buffer 20-30%, set-score)"]
    E4 --> E5["Étape 5 : Polissage memoire_principale.md, Règles/Skills & dream_report.md"]
    E5 --> E6["Étape 6 : Mise à jour de la Note Maîtresse Home.md (diff natif SlideFlow) & Restitution"]
```

### Étape 1 : Contexte Interne & État du Portefeuille
- Lire `_agents/memory/memoire_principale.md`, `_agents/memory/index_principal.md`, `🎯 Projets.md` et `Home.md`.
- Exécuter `python "_agents/scripts-for-skills/project_memory_cli.py" list --top 35` (et `list --unreviewed --json`).

### Étape 2 : Balayage Multi-Sources des 5 Axes
Balayer méthodiquement les 5 sources :
1. **Email Scanner Spark** : lire `morning_sync_state.json`, inspecter les courriels, brouillons et événements calendrier (`spark events` sur une fenêtre maximale de `<= 31` jours) via Spark CLI en appliquant le filtrage §2. Si l'application GUI `Spark Desktop` est fermée (`IPC socket non disponible`), ne jamais lancer `Spark Desktop.exe` (zéro ouverture de fenêtre ni vol de focus) : copier en lecture seule `%LOCALAPPDATA%\Spark Desktop\core-data\databases\{messages,cache,calendarsapi}.sqlite` et leurs `-wal` (en ignorant `-shm` si verrouillé par Windows en `WinError 33`) vers `%TEMP%` pour extraire les messages `PK > last_seen_spark_pk` et événements calendrier, puis supprimer les copies temporaires en fin de mission.
2. **Slack Scanner** : inspecter les échanges Slack récents (`#aib2026`, `#general`, DMs collègues/TAs).
3. **Vault, Voicenotes & Résurgence Contextualisée d'Idées/Lectures Scanner** : exécuter `scan_obsidian_notes.py` en **deux appels distincts** (1° `python "_agents/scripts-for-skills/scan_obsidian_notes.py" --json` pour les notes et voicenotes modifiées depuis `last_sync_timestamp` ; 2° `python "_agents/scripts-for-skills/scan_obsidian_notes.py" --least-connected 1 --random-notes 5 --resurface-ideas 1 --update-state --json` avec timeout `>= 180 s` pour l'exploration de graphe, l'avancement de `archaeology_visited` et la **résurgence LRU contextualisée des idées, réflexions et notes de lecture** taggées `carnet-idees` ou indexées dans `notes/Carnet d Idees Reflexions et Lectures.md`, car ces drapeaux court-circuitent `scan_notes()`). Traquer les deadlines/milestones passés dans les frontmatters, évaluer si le **nœud le moins connecté du coffre** ainsi que **5 notes tirées aléatoirement** peuvent être reliés à un projet existant et actif, vérifier que toute nouvelle note `carnet-idees` modifiée depuis le dernier cycle est bien recensée dans `notes/Carnet d Idees Reflexions et Lectures.md`, et — dès qu'une entrée est retournée par `resurfaced_ideas` — la relayer brièvement **avec tout son contexte et ses passerelles vers les projets vivants** dans `Home.md` (propagé sous `60 s` dans `_agents/Oral Positive Diffs.md` pour que Gemini puisse la ramener interactivement dans la conversation avec Henri). *(Ne plus consulter ni purger Google Drive `Dream_Inbox` : désormais géré 100 % automatiquement par le Watcher SlideFlow.)*
4. **External Files & Code Scanner** : inspecter `administratif/`, `~/Downloads/` et l'état Git (`git status`, derniers commits) des dépôts actifs de `~/Documents/code`.
5. **Meta-Cognitive, Telemetry & Conversations Scanner** : exécuter `python "_agents/scripts-for-skills/token_telemetry_cli.py" --days 7` (timeout `>= 180 s`) pour mesurer quantitativement la consommation de tokens et les sessions lourdes ; inspecter les conversations récentes dans `<appDataDir>\brain\*\` depuis `last_sync_timestamp` (demandes d'Henri, frictions, corrections) et auditer la propreté des fichiers de `_agents/`. *(La gestion des quotas et du réveil de `Left to Solve` a été retirée de `/dream` le `08/12/2026` : elle est désormais assurée de façon autonome par un script de réveil dynamique SlideFlow.)*

### Étape 3 : Réconciliation par Projet Impacté & Préparation sans Exécution Directe
- **Règle cardinale de `/dream` (« Simplement consigner, lier et organiser dans les notes de projets pour que `/one-shot` les traite ensuite — même pas de diagnostic ! »)** : `/dream` ne cherche **jamais** lui-même les réponses techniques, ne fait **aucun** diagnostic de bug et n'exécute **aucune** tâche ou modification de code/script. Il se contente de faire la recherche superficielle nécessaire pour comprendre le contexte des nouvelles informations (notes quotidiennes `JJ-MM-AAAA.md`, voicenotes, mails, Slack, tirages de notes), puis met à jour la note maîtresse du projet concerné (`notes/<Nom du Projet>.md` : consignation des faits/questions bruts sourcés en Question-Réponse, placement des sous-notes sous le titre des sections concernées, liaison des notes entre elles `[[...]]` **sans jamais entourer un wikilink de backticks ni écrire de chemins de fichiers bruts**, purge des dates passées, et mise à jour de la section `## 🚀 Quelles Sont les Prochaines Étapes ?` avec **chaque tâche sous forme `- [ ]` toujours non cochée, jamais `- [x]`, et de vrais wikilinks nus `[[...]]` vers les notes liées**, cf. `coffre-obsidian.md` — les diffs SlideFlow dans `_agents/unread_baselines.json` sont capturés automatiquement par hook, zéro appel `doc-version`).

### Étape 4 : Audit Global du Portefeuille & Calibrage `set-score`
- Vérifier `list --unreviewed --json` et qualifier toute note non révisée (`set-score` ou `feedback "<nom>" non-projet`) jusqu'à obtenir **`0 unreviewed`**.
- Évaluer la marge calendaire réelle (buffer 20–30 %) de tous les projets prioritaires et ajuster les scores via `set-score "<Projet>" <score>`.

### Étape 5 : Polissage de `memoire_principale.md`, Gouvernance `_agents/` & `dream_report.md`
1. **Horodatage & Rafraîchissement du Watcher SlideFlow `dream`** : mettre à jour `_agents/memory/morning_sync_state.json` au timestamp ISO 8601 courant (ce qui remet aussitôt le watcher `dream` à `exit 0` sur tous les PC après Obsidian Sync), puis rafraîchir le garde-fou anti-silence (`python "_agents/scripts-for-skills/slideflow_watcher_cli.py" upsert --key dream --safety-hours 48`, sans modifier l'intervalle par défaut `15 min` et sans jamais appeler `project_memory_cli.py feedback`).
2. **Polissage de `_agents/memory/memoire_principale.md`** :
   - Maintenir une note propre, sans redondance avec `_agents/rules/`, sans échéances passées dans la table des deadlines imminentes, et reflétant fidèlement les derniers avancements et priorités.
3. **Amélioration directe des `.md` de `_agents/`** : appliquer directement toute amélioration identifiée sur les règles (`_agents/rules/*.md`) ou les skills (`_agents/skills/*/SKILL.md`).
4. **Génération de `<appDataDir>\brain\<conversation-id>\dream_report.md`** (format §5 ci-dessous).

### Étape 6 : Mise à Jour de la Note Maîtresse (`Home.md`) & Restitution
- Mettre à jour `c:\Users\Jamet\Documents\VoiceNotes\Home.md` (ou `C:\Users\hjamet\...`) comme la **Note Maîtresse** de `/dream`, en suivant strictement les instructions générales sur les Notes Maîtresses ([coffre-obsidian.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/coffre-obsidian.md) et [task-tracking.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/task-tracking.md), cf. §6 ci-dessous ; diff natif SlideFlow capturé automatiquement dans `_agents/unread_baselines.json`, zéro `doc-version`).
- Restituer le bilan à Henri dans le chat avec le lien en tête vers `Home.md`, le lien vers `dream_report.md`, l'analyse franche de ses urgences et les propositions d'amélioration méta-cognitives.

---

## 🎨 5. Format Standardisé de `dream_report.md` (4 Sections)

Créer `<appDataDir>\brain\<conversation-id>\dream_report.md` avec :

1. **En-tête récapitulatif** : période scannée (`last_sync_timestamp` $\to$ `current_timestamp`), nombre d'éléments scannés, nombre d'emails marketing filtrés, statut `0 unreviewed`.
2. **📌 1. Tableau Synthétique Unifié des Projets, Actions & Découvertes** :
   `| Projet & Note Cible | Statut (➕/✨/🔴/🟢/🏁) | Date Détection | Information Découverte, Action & Actifs Critiques 🔐 | Échéance Future Réelle (Deadline / Milestone) | Source(s) |`
3. **🆕 2. Tableau des Nouveaux Projets Classifiés ou Requalifiés** (`set-score` / `non-projet`).
4. **🎯 3. Tableau des 10 Projets Actifs Prioritaires (Scores Actuels & Analyse de Marge 20–30 %)** :
   `| Rang | Projet & Note Cible | Score Effectif (Base + Rot. + Deadl. − Malus) | Échéances Futures Réelles & Marge Calendaire | Prochaine Action Concrète |`
5. **🧠 4. Introspection Méta-Cognitive, Améliorations Système (`_agents/`) & Conseils Stratégiques** :
   - *Analyse des sessions récentes* : tendances de travail, victoires, points de friction observés dans les conversations depuis le dernier Dream.
   - *Hygiène & Améliorations appliquées dans `_agents/`* : modifications effectuées sur `memoire_principale.md`, les règles et les skills.
   - *Propositions d'outils/workflows & Conseils stratégiques pour Henri* : recommandations concrètes pour optimiser son confort cognitif et sécuriser ses prochaines échéances.

---

## 🧭 6. Gouvernance de `Home.md` comme Note Maîtresse de `/dream`

Plutôt qu'un format de tableau de bord ad hoc, `c:\Users\Jamet\Documents\VoiceNotes\Home.md` est gérée comme la **Note Maîtresse** du skill `/dream` et suit intégralement les instructions générales sur les Notes Maîtresses définies dans [coffre-obsidian.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/coffre-obsidian.md) et [task-tracking.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/task-tracking.md) :
1. **En-tête de Note Maîtresse** : frontmatter YAML (`aliases: [Home, Cockpit, Dashboard, Accueil]`, `tags: [todo, project, home, dream]`, `status: active`, `updated: YYYY-MM-DD`, `Image: "[[...]]"`), titre H1 formulé en question (`# 🧭 ... ?`), et illustration originale sous le H1 avec légende en italique. Les sous-notes liées sont placées directement sous le titre de chaque section concernée, avant le texte de la section.
2. **Corps en Paradigme Question-Réponse Sourcé (Zéro Tableau)** : tous les titres H2–H4 sont des questions explicites (`## ... ?`, `### ... ?`), suivies des wikilinks des sous-notes liées, puis de 1 à 2 phrases d'explication directe, d'une ancre primaire `Source : <ancre>` et de la citation exacte en bloc (`>` ou ```` ``` ````), sans aucun tableau Markdown ni wikilink entouré de backticks. Y sont consignés les jalons synchrones et urgences à venir, le récapitulatif des consolidations `/dream` sur le portefeuille, la **résurgence contextualisée d'une idée ou note de lecture** issue de `notes/Carnet d Idees Reflexions et Lectures.md` (`resurfaced_ideas`, quand le carnet contient des entrées antérieures au dernier cycle), les réponses aux questions posées par Henri dans ses notes quotidiennes (`JJ-MM-AAAA.md`) et les observations méta-cognitives.
3. **Section `## 🚀 Quelles Sont les Prochaines Étapes ?` en bas de note** : chaque tâche ou action prioritaire est listée par urgence décroissante sous forme **`- [ ] 🚨 / ⚠️ / 🔵`** (toujours non cochée `- [ ]`, jamais `- [x]` ; les tâches achevées sont retirées ou intégrées au corps de la note), en mentionnant les notes et sous-notes importantes liées via des wikilinks Obsidian nus `[[...]]` (zéro chemin de fichier brut, cf. [coffre-obsidian.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/coffre-obsidian.md)).
4. **Diff Natif SlideFlow (`_agents/unread_baselines.json`)** : capturé automatiquement par `unread_baseline_hook.py` à chaque édition de `Home.md` sans aucun appel `doc-version` (MCP définitivement désinstallé le `28/11/2026`, cf. [task-tracking.md](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/rules/task-tracking.md)).
