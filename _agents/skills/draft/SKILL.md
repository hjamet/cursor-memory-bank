---
name: draft
description: "Relecture chirurgicale, complétion de balises <XXX>, polissage fidèle au style d'Henri et contrat Antigravity du workflow collaboratif oral Gemini (base factuelle parallèle + exécution sans réécriture d'un texte validé avec Gemini)."
---
# ✍️ Comment le Skill /draft Assure-t-il la Relecture, la Complétion et la Retouche Chirurgicale sans Altérer la Voix d'Henri ?

Ce skill formalise le **protocole obligatoire de rédaction, relecture, correction et retouche chirurgicale** de **tout texte destiné à un humain particulier ou visant à être publié en ligne** (courriels, messages Moodle/Slack/Teams, lettres aux éditeurs/reviewers, prose de papiers de recherche, documents officiels, mais aussi **pages et notes publiques Obsidian Publish / `henri-jamet.com`, articles de blog, billets LinkedIn/Medium, profils et `README.md` publics GitHub `hjamet/hjamet`**) pour **Henri Jamet**. Dès qu'un agent (en session interactive ou `/one-shot`) doit rédiger, modifier ou polir un texte adressé à un humain ou destiné à être publié, il **DOIT obligatoirement passer par `/draft`** (et conjointement par [`/email-style`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/email-style/SKILL.md) pour tout courriel ou message, ou le skill général [`/scientific-writing`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/scientific-writing/SKILL.md) pour tout manuscrit académique, demande de fonds ou réponse aux reviewers). **Garde-fou de publication en 2 temps** : l'agent écrit ou modifie d'abord le brouillon dans sa note Obsidian dédiée (ou convertit le `.tex` via `latex_to_markdown.py` en `notes/Manuscrit <Nom>.md`) afin que son diff soit capturé automatiquement dans SlideFlow (`_agents/unread_baselines.json`, zéro `doc-version`), et ne procède à la mise en ligne ou publication effective qu'une fois qu'Henri a explicitement validé le texte (*« OK, publie-le »*). Il garantit une élimination sans faille des coquilles et des maladresses institutionnelles tout en érigeant un rempart infranchissable contre la dérive « LLM-like » et la réécriture intégrale courante des LLM.

```mermaid
flowchart TD
    A["📝 Brouillon Soumis par Henri (Mémoire, Note Obsidian ou .tex)"] --> B["🔒 Capture Automatique Baseline SlideFlow (unread_baseline_hook.py / latex_to_markdown.py)"]
    B --> C["🔍 Étape 1 : Audit de Surface, Balises <XXX> & Pièges Diplomatiques"]
    C --> D["✂️ Étape 2 : Retouche Chirurgicale Scalpel & Contrôle Rétention >= 90%"]
    D --> E["📊 Étape 3 : Diff Natif SlideFlow (_agents/unread_baselines.json — Zéro doc-version)"]
    E --> F{"📂 Nature du Support Source ?"}
    F -->|Mémoire / Chat| G["📋 Note Brouillon Dédiée ou Restitution Concise dans le Chat (sans ask_question)"]
    F -->|Note / Manuscrit Disque| H["💾 Édition In-Situ (+ latex_to_markdown.py si .tex) + Lien Cliquable dans le Chat"]
```

---

> [!IMPORTANT]
> **MISE À JOUR ARCHITECTURALE (`28/11/2026` — Zéro MCP `doc-version`, 100 % SlideFlow + `latex_to_markdown.py`)** :
> Le serveur MCP `doc-version` est désinstallé. Tous les diffs sur les notes et brouillons Obsidian sont désormais capturés automatiquement par [`unread_baseline_hook.py`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/unread_baseline_hook.py) dans `_agents/unread_baselines.json` et consultés/commentés nativement dans **SlideFlow**. Pour les manuscrits LaTeX (`.tex`), utiliser [`latex_to_markdown.py`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/latex_to_markdown.py) (`--baseline-git <rev> -o "notes/Manuscrit <Nom>.md"`) pour générer la note miroir diffable dans SlideFlow.

## 0. 🎯 Quelle Est la Règle Canonique de Restitution Arbitrée par Henri ?

> [!IMPORTANT]
> **RÈGLE FORMELLE D'ARBITRAGE DE RESTITUTION D'HENRI (100 % SLIDEFLOW) :**
> - **Suivi Diff Natif SlideFlow & Zéro Artéfact `🤖` Manuel** : Toute note Obsidian ou sous-note brouillon modifiée sur disque est automatiquement tracée dans `_agents/unread_baselines.json` par `unread_baseline_hook.py` (et tout manuscrit `.tex` est synchronisé dans `notes/Manuscrit <Nom>.md` via `latex_to_markdown.py`). **Interdiction absolue d'appeler `doc-version` ou de créer un fichier `_agents/project_diffs/🤖 <Nom>.md`.**
> - **Restitution Sobre par Lien Cliquable, Zéro `ask_question` & Inscription Systématique dans la Roadmap** :
>   Partager le **lien cliquable** vers la note brouillon Obsidian (ou la Note Maîtresse / note miroir modifiée) **sans jamais appeler l'outil `ask_question`** (formellement banni depuis le `18/11/2026`).
>   * **📋 En `/one-shot` (Double Persistance Roadmap + Task-List finale)** : inscrire chaque brouillon `/draft` à envoyer (`[[notes/<Brouillon>|Brouillon ...]]` + destinataire/URL directe d'envoi) sous forme `- [ ] 🚨 / ⚠️` à la fois dans `## 🚀 Quelles Sont les Prochaines Étapes ?` de la Note Maîtresse concernée (ainsi que dans `Traitement des Mails et Inbox Zero.md` s'il s'agit d'un courriel/message en attente) et dans la **task list `- [ ]` finale** affichée juste sous l'évolution du score en clôture de `/one-shot` (cf. [`one-shot/SKILL.md`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/one-shot/SKILL.md)).
>   * **Pas de Recopie Intégrale Superflue** : Pour un fichier modifié sur disque (note Obsidian ou manuscrit `.tex`), modifier chirurgicalement **in-situ** sans recopier le texte entier dans le fil de discussion.
> - **🌐 Interopérabilité dès la Phase de Planification (`/plan`)** :
>   Lorsqu'Henri demande de rédiger ou polir un texte avant ou pendant la formalisation d'un plan d'implémentation (`implementation_plan.md`), rédiger le `/draft` dans sa note cible (suivie par SlideFlow) pour arbitrage explicite d'Henri avant toute publication ou envoi.

---

## 🎯 Quelle Est la Philosophie et la Raison d'Être du Skill /draft ?

### 🛡️ Pourquoi Sanctuariser la Voix et l'Authenticité d'Henri ?
- **Respect du temps et de l'énergie** : Henri sait exactement ce qu'il veut dire, à qui il s'adresse et quel impact il vise. Le rôle de l'assistant n'est pas de réinventer sa pensée, mais de polir ses mots avec le tranchant d'un scalpel.
- **Préservation de l'authenticité** : La force de conviction d'Henri réside dans son ton direct, incarné, humain, percutant et sincère. Tout lissage aseptisé détruit cette signature personnelle et dépersonnalise ses échanges.
- **Rejet de la complaisance IA (Sycophancy & Corpo-Wash)** : Les modèles de langage ont un biais systématique les poussant à substituer un texte personnel par un jargon d'entreprise impersonnel, verbeux et artificiellement obséquieux (*"I hope this email finds you well"*, *"Permettez-moi de revenir vers vous..."*, *"N'hésitez pas si vous avez des questions"*). Le skill `/draft` agit comme un antidote strict à ce réflexe.

| Dimension | Voix Authentique d'Henri | Dérive IA / Corpo-Wash (Bannie) |
| :--- | :--- | :--- |
| **Attaque** | Directe, va droit au but dès la 1ère phrase | Préambules creux et salutations boursouflées |
| **Structure (Courriels & Messages)** | **Paragraphes continus fluides** (1 à 3 paragraphes courts), zéro gras Markdown, smileys textuels naturels (`:)`, `:D`, `^^`) — cf. [`email-style`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/email-style/SKILL.md) | Listes à puces ou numérotées avec titres en gras (`1. **Titre** : ...`), sous-titres artificiels, émojis Unicode |
| **Ton** | Concret, vif, dynamique, accessible, chaleureux | Formel, pompeux, distancé, passif |
| **Vocabulaire** | Mots justes, précis, simples et efficaces | Superlatifs automatiques, jargon administratif lourd |
| **Posture** | Égale, confiante, orientée solution et action | Auto-dépréciative, sur-excusite, hésitation |
| **Rythme** | Phrases courtes et enchaînements naturels | Périodes longues alourdies de propositions subordonnées |

> [!IMPORTANT]
> **COURRIELS (SPARK) & MESSAGES (MOODLE, TEAMS, SLACK)** : Lorsqu'il s'agit de rédiger ou de retoucher un courriel ou un message, l'agent **DOIT** lire et appliquer conjointement la charte [`email-style/SKILL.md`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/email-style/SKILL.md) (ligne d'objet `Subject: ...` / `Objet : ...` systématique en tête de tout courriel, paragraphes continus courts $\le 6\text{–}8$ lignes sans listes à titres en gras ni déballage de métriques, formules d'appel et de clôture calibrées selon l'interlocuteur).

---

## 🛑 Quelle Est la Règle d'Or : Fidélité aux Formulations Principales & Élagage des Répétitions ?

> [!IMPORTANT]
> **RÈGLE D'OR : PRÉSERVER LES FORMULATIONS PRINCIPALES D'HENRI TOUT EN ÉLIMINANT LES RÉPÉTITIONS ET EN STRUCTURANT LE PROPOS.**
> - **Ancrage dans les formulations d'Henri** : Toujours rester très proche des tournures clés, du vocabulaire, de l'énergie et des images choisis par Henri. Interdiction absolue de substituer un jargon générique ou corporatif ("corpo-wash") à ses mots.
> - **Distinction Brouillon Écrit vs Transcript Oral Dicté** :
>   * **Brouillon écrit déjà structuré** : Principe de subsidiarité chirurgicale ($\ge 90\%$ de préservation mot à mot). Si une phrase écrite est correcte, fluide et sans piège diplomatique, on ne la réécrit pas.
>   * **Transcript oral ou dictée à la volée** *(décision d'Henri, 19/10/2026)* : À l'oral, la pensée se construit en marchant et comporte naturellement des redites. L'agent **doit** supprimer sans hésiter les répétitions (ex. un même syntagme répété 3 ou 4 fois), condenser les longueurs et **réorganiser l'ordre des idées** pour regrouper logiquement les arguments en paragraphes continus percutants, tout en conservant les formulations principales d'Henri (le diff SlideFlow capturé par `unread_baseline_hook.py` reflète ensuite toute retouche chirurgicale ultérieure).
> - **Bannissement du "mieux disant" subjectif & Zéro paraphrase du message reçu** *(directive d'Henri, 29/10/2026)* : Hors élagage des répétitions orales et regroupement logique, ne jamais remplacer un mot précis d'Henri par un synonyme arbitraire. Lors de la rédaction d'une réponse à un courriel ou message, **ne jamais écrire plusieurs lignes pour répéter ou paraphraser ce qu'a dit l'interlocuteur** : chaque phrase doit apporter une information nouvelle, sans jamais se répéter.

> [!CAUTION]
> **🚫 SUIVI NATIF SLIDEFLOW (ZÉRO `doc-version` MCP — DÉSINSTALLÉ LE 28/11/2026) :**
> - Le serveur MCP `doc-version` est définitivement désinstallé et purgé au profit du **diff natif SlideFlow (`_agents/unread_baselines.json`, capturé automatiquement par `unread_baseline_hook.py`)** et de **`latex_to_markdown.py`** pour les manuscrits `.tex` (cf. [task-tracking.md](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/rules/task-tracking.md)).
> - **Fichier Obsidian existant (`.md`)** : éditer directement le fichier sur disque (la baseline avant retouche est capturée automatiquement dans `_agents/unread_baselines.json` pour relecture slide par slide dans SlideFlow).
> - **Manuscrit LaTeX (`.tex`)** : éditer directement le `.tex` source sur disque, puis exécuter `latex_to_markdown.py` pour synchroniser sa note miroir Obsidian et ses diffs dans SlideFlow.
> - **Message ou brouillon ad hoc en mémoire (courriel, Slack, Teams)** : rédiger le brouillon dans la Note Maîtresse du projet concerné (callout `> [!tip]` ou bloc `<details><summary>📋 Texte Final Prêt à Copier</summary>`) ou dans un artéfact dédié sous `<appDataDir>/brain/<conversation-id>/` sans jamais polluer `VoiceNotes/` avec des fichiers brouillons orphelins.

---

## 🧭 Quel Est le Protocole d'Exécution de `/draft` (Diff Natif SlideFlow) ?

Le cycle `/draft` garantit l'intégrité de la voix d'Henri et la traçabilité chirurgicale des retouches :

```mermaid
graph TD
    S0["0. Capture Baseline Automatique<br/>(unread_baseline_hook.py / latex_to_markdown.py)"] --> S1["1. Audit de Surface & Balises <XXX><br/>(Orthographe, Sur-Excusite, Chevrons, Zéro Tiret Cadratin)"]
    S1 --> S2["2. Retouche Chirurgicale Minimale<br/>(Scalpel ponctuel, Maintien >= 90-95% du texte)"]
    S2 --> S3["3. Diff Natif SlideFlow ou Artéfact Brain<br/>(unread_baselines.json / Bloc Prêt à Copier)"]
    S3 --> S4["4. Restitution par Lien Cliquable<br/>(Note Obsidian / Artéfact Brain en 1ère Ligne)"]
```

### 🔒 0. Comment Sanctuariser la Baseline Avant Toute Intervention ?

- **Note Obsidian (`.md`)** : aucune action manuelle requise — `unread_baseline_hook.py` enregistre automatiquement l'état initial dans `_agents/unread_baselines.json` avant le premier `edit_file`.
- **Manuscrit LaTeX (`.tex`)** : conserver la révision Git d'origine (`--baseline-git <rev>`) puis synchroniser la note miroir Obsidian via `latex_to_markdown.py`.
- **Brouillon ad hoc soumis en mémoire (chat)** : consigner le brouillon poli (avec bloc `<details><summary>📋 Texte Final Prêt à Copier</summary>` et tableau synthétique des retouches / balises `<XXX>`) dans un artéfact `<appDataDir>/brain/<conversation-id>/draft_<sujet>.md` ou dans la Note Maîtresse du projet concerné.

---

### 🔍 1. Comment Réaliser l'Audit de Surface et Détecter les Pièges ?

L'analyse initiale scanne le texte sur deux plans complémentaires :

#### 📝 Comment Corriger Formellement l'Orthographe, la Typographie et les Accords ?
- **Orthographe & Typographie** : Coquilles, fautes de frappe, accents manquants, cédilles, apostrophes typographiques.
- **Accords & Syntaxe** : Accords sujet-verbe, participes passés, accords en genre et en nombre, cohérence des temps.
- **Ponctuation** : Virgules mal placées brisant le souffle, espaces insécables avant ponctuation double en français (`:`, `;`, `!`, `?`).

#### 🛡️ Comment Traquer la Sur-Excusite et les Formulations Négatives ?
- **Élimination de la sur-excusite (Over-apologizing)** :
  * ❌ *« Je suis sincèrement désolé de vous déranger avec cela... »* ➔ ✅ Supprimé ou remplacé par une formule d'action directe.
  * ❌ *« Excuse my English, I hope I'm clear... »* ➔ ✅ Supprimé purement et simplement.
  * ❌ *« Je m'excuse d'avance pour le retard de ma réponse... »* ➔ ✅ *« Merci pour ta patience ! »* ou traitement immédiat de la question.
- **Remplacement des mots négatifs ou défensifs non intentionnels** :
  * Transformer les formulations passives ou culpabilisantes en constat factuel et tourné vers l'avenir.
  * ❌ *« Il y a eu un problème / une erreur de ma part »* ➔ ✅ Constat factuel neutre : *« Le fichier n'était pas attaché, le voici : ... »*.
- **Éradication des marqueurs IA et tics académiques creux** :
  * Purge absolue des tirets cadratins (`—`) ou tirets d'incise (`–`) au profit de virgules, parenthèses sobres ou points.
  * Bannissement des adverbes d'enrobage (*"fondamentalement"*, *"naturellement"*, *"incontestablement"*).

---

## 🧩 Comment Résoudre Chirurgicalement les Balises d'Hésitation & Données Manquantes <XXX> ?

Lorsque Henri insère des balises délimitées par des chevrons `<...>` dans son texte brut :

### 1. Règle des Deux Typologies de Balises `<XXX>`
1. **Cas A — Hésitation Lexicale ou Synonyme** (ex: `<protocole>`, `<dispositif>`, `<amicalement>`) :
   - L'agent remplace la balise par le terme le plus naturel, précis et institutionnellement adapté au contexte.
   - Respect strict du registre relationnel et de la voix d'Henri, sans extrapolation ni jargon boursouflé.

2. **Cas B — Donnée Factuelle Manquante ou Indice Intégré** (ex: `<5h ? Mais un classique d'après l'UNIL>`, `<chiffre CA>`, `<date limite>`) :
   - **Prendre en compte les indices d'Henri** : Analyser les réflexions, approximations ou pistes textuelles fournies à l'intérieur des chevrons.
   - **Interdiction formelle d'inventer** : L'agent ne devine jamais une métrique au hasard. Il déclenche une recherche active (notes du coffre, syllabus, e-mails Spark, règlements officiels, MCPs) pour identifier la donnée exacte et sourcée.
   - **Substitution fluide** : Remplacer l'intégralité du tag `<XXX>` par la valeur vérifiée intégrée harmonieusement dans la phrase.

### 2. Traçabilité dans le Tableau de Diff
Toute résolution de balise `<XXX>` fait l'objet d'une ligne dédiée dans le tableau de diff :
| Balise Originale (Avant) | Remplacement Validé (Après) | Justification & Source Vérifiée |
| :--- | :--- | :--- |
| *`<protocole>`* | *« dispositif d'évaluation continue »* | Qualification juridique conforme au règlement RBHEC art. 10. |
| *`<5h ? Mais classique...>`* | *« environ 15 heures de préparation »* | Standard ECTS du cours AIB (soutenance de 30 min en équipe). |

---

### ✂️ 2. Comment Appliquer la Retouche Chirurgicale et l'Élagage des Redondances ?

- **Opérer au mot près sur les formulations clés** : Conserver les tournures signatures d'Henri et ne retoucher que le mot fautif, l'oralité brute ou la locution boiteuse.
- **Élaguer les répétitions et structurer les dictées orales** : Lorsque l'entrée est un transcript oral, fusionner les redites, condenser les périphrases et réorganiser les phrases pour que chaque idée ne soit exprimée qu'une seule fois de manière directe et limpide.
- **Audit de rétention $\ge 90\%$ sur la baseline structurée** : Vérifier que le ratio de préservation textuelle entre la baseline structurée `v0` et la version polie `v1` respecte le seuil contractuel ($\ge 90\%$).
- **Préserver le registre relationnel** :
  * Si Henri tutoie : conserver le tutoiement sans basculer au vouvoiement.
  * Si Henri utilise un smiley textuel (`:)`, `:D`, `^^`), le laisser exactement là où il l'a placé.
  * Ne jamais ajouter de formule de politesse pompeuse en fin de message si Henri a simplement signé *"Henri"* ou *"Joyeusement,"*.

### 🛡️ 2bis. Comment Préserver une Voix Humaine Authentique (Zéro Reformulation LLM, Zéro `stealth_rewriter.py`) ?

- **Exclusivité GPTZero & suppressions définitives (`20/12` & `26/12/2026`)** : aucun paraphraseur local (`stealth_rewriter.py` supprimé) ni aucun script local de détection anti-IA (`avoid-ai-writing` définitivement supprimé). **Seul GPTZero (`https://app.gptzero.me/` via `gptzero_prepare_scan.py`)** doit être utilisé pour tout contrôle anti-IA.
- **Seul rempart fiable contre les faux positifs de détection IA (`26/12/2026`)** : Henri rédige lui-même son texte (en français ou directement en anglais), et l'agent se limite strictement aux **corrections orthographiques, grammaticales et factuelles chirurgicales**. Pour toute traduction vers l'anglais, **passer obligatoirement par Google Traduction en mode « Classique »** (`gtranslate_classic_prepare.py`, **interdiction absolue de traduire soi-même en anglais via LLM**), puis vérifier uniquement l'absence de contresens et corriger très chirurgicalement les seuls éventuels contresens (cf. Section 4 ci-dessous et [[_agents/skills/reformulate-human/SKILL|reformulate-human]]).
- Zéro tiret cadratin (`—`) et zéro double tiret (`--`).

---

### 📊 3. Comment Restituer le Brouillon et Ses Diffs (SlideFlow & Artéfact Brain) ?

- **Option A — Texte soumis en mémoire (courriel, Slack, Teams, message ad hoc)** : créer un artéfact `<appDataDir>/brain/<conversation-id>/draft_<sujet>.md` (ou une section dédiée dans la Note Maîtresse du projet concerné) contenant en tête le bloc prêt à copier `<details><summary>📋 Texte Final Prêt à Copier</summary>` suivi du tableau concis des retouches et résolutions de balises `<XXX>`, puis partager le lien cliquable en première ligne du chat.
- **Option B — Fichier disque existant (`.md` ou `.tex`)** : appliquer les retouches chirurgicales in-situ (`edit_file`). Pour un fichier Obsidian `.md`, le diff mot-à-mot est aussitôt consultable dans **SlideFlow** (`unread_baselines.json`) ; pour un fichier `.tex`, exécuter `latex_to_markdown.py` pour synchroniser sa note miroir Obsidian et compiler le `.pdf` associé. Pour tout livrable mis en page destiné à la validation visuelle d'Henri (CV, PDF compilé, rapport, synopsis, diapositives), le publier également en place dans **`Mon Drive / Documents à Valider`** via `_agents/scripts-for-skills/gdoc_companion_cli.py publish-review` (et noter son lien `webViewLink` dans la note du projet afin que Gemini puisse le partager sur le téléphone d'Henri, cf. [`one-shot/SKILL.md`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/one-shot/SKILL.md)). Restituer en première ligne le lien cliquable vers la note modifiée (et le PDF compilé le cas échéant) sans recopier le texte intégral dans le chat.

---

### 🌐 4. Comment Assurer une Traduction vers l'Anglais sans Réécrire le Style d'Henri (Règle Permanente Google Traduction Classique, `26/12/2026`) ?

Lorsque Henri demande de traduire un texte qu'il a rédigé (notamment du français vers l'anglais, en bloc ou progressivement commentaire par commentaire dans SlideFlow), la discipline suivante est **absolue et permanente** :
- **Brouillons présentés à l'oral ou dans Gemini toujours en français (`15/12/2026`)** : tout brouillon de message (y compris en bloc de code) soumis à Henri dans Gemini ou en mode vocal doit être rédigé **en français** même si le destinataire final est anglophone (pour une lecture vocale fluide sans rupture TTS FR/EN) ; la traduction anglaise est exécutée exclusivement par Antigravity après validation d'Henri.
- **Correction orthographique/grammaticale préalable en français** : **avant de traduire**, corriger systématiquement les fautes d'orthographe, de grammaire, d'accords ou les mots erronés/en trop présents dans le brouillon français d'Henri, sans toucher à son intention ni à la structure de ses phrases.
- **RÈGLE PERMANENTE OBLIGATOIRE — Google Traduction en mode « Classique » exclusivement (Zéro traduction LLM en anglais, `26/12/2026`)** : **Antigravity doit TOUJOURS utiliser Google Traduction en mode « Classique »** (`_agents/scripts-for-skills/gtranslate_classic_prepare.py` via MCP Playwright sur `translate.google.com`, jamais le mode « Avancé » Gemini) pour traduire un texte d'Henri en anglais, et **ne doit JAMAIS traduire lui-même en anglais via un LLM**.
- **Vérification post-traduction strictement limitée aux seuls contresens** : après la traduction par Google Traduction Classique, **vérifier uniquement qu'aucun contresens n'a été introduit** et **corriger très chirurgicalement les seuls contresens réels** (faux-amis techniques ou mots erronés, plus suppression d'éventuels tirets cadratins), sans jamais réécrire, lisser ni « améliorer » le style à la façon LLM (*"Furthermore"*, *"Moreover"*, *"Nevertheless"*, *"Indeed"* bannis).
- **Sanctuarisation des passages déjà réécrits par Henri** : tout passage rédigé par Henri (ou marqué `% [HUMAN-AUTHORED: DO NOT REWRITE]` dans un `.tex`) est **verrouillé en style** — aucune passe ultérieure d'agent ne doit le réécrire ou le lisser sans demande explicite d'Henri.

---

### 🎙️ 5. Quel Est le Contrat Antigravity dans le Workflow Collaboratif Oral Gemini ↔ Antigravity (`22/12/2026`) ?

Dans le flux de rédaction orale entre **Gemini** (dialogue vocal rapide et itératif avec Henri) et **Antigravity** (vérification factuelle en arrière-plan et exécution technique en aval), la répartition des rôles arbitrée par Henri le `22/12/2026` est strictement étanche : **Gemini rédige et itère le texte avec Henri** (sans grille rigide d'adaptation de ton par destinataire, car Henri module déjà naturellement son registre à l'oral selon la personne), tandis qu'Antigravity intervient uniquement sur **deux modes dédiés** :
- **Mode A — Base factuelle en arrière-plan (`Grounding` parallèle pour Gemini)** : lorsqu'un document `Dream_Inbox` demande de rassembler ou vérifier des faits pour préparer un message qu'Henri élabore à l'oral avec Gemini, Antigravity **ne rédige pas le message à la place de Gemini**. Il interroge les sources primaires (courriels Spark, Moodle, Slack, notes Obsidian, PDF, dépôts ou pages web) et consigne dans la note Obsidian du projet concerné une synthèse factuelle concise, exacte et sourcée (dates, noms, chiffres, engagements antérieurs, liens, pièces jointes disponibles et écarts factuels éventuels). Cette mise à jour alimente automatiquement `_agents/Oral Positive Diffs.md` (synchronisé vers Google Drive par `Gemini Sync` sous une minute, complété si utile par `Compagnon Visuel Gemini` via `gdoc_companion_cli.py`) afin que Gemini bâtisse la rédaction finale sur des faits vérifiés sans hallucination.
- **Mode B — Exécution stricte d'un texte final rédigé et validé avec Gemini (Verrou Zéro-Réécriture)** : lorsqu'un document `Dream_Inbox` transmet un texte final déjà rédigé et validé à l'oral par Henri avec Gemini, **Antigravity ne doit ni le réécrire, ni le reformuler, ni le lisser à la façon LLM** :
  1. **Sanctuarisation du texte validé** : préserver intégralement la formulation et la structure validées par Henri avec Gemini (seule la correction d'une coquille orthographique ou de transcription manifeste reste permise).
  2. **Garde-fou factuel non silencieux** : si un contrôle rapide des sources primaires détecte une erreur factuelle objective (date inexacte, mauvais montant, destinataire erroné, pièce jointe manquante), ne jamais corriger en silence ni envoyer un texte fautif ; signaler explicitement l'écart factuel exact et la retouche minimale requise.
  3. **Traduction FR $\to$ EN exclusivement via Google Traduction en mode « Classique » uniquement si destinataire anglophone** : lorsque Gemini transmet le texte validé en français (conformément à la règle orale du `15/12/2026`) pour un envoi en anglais, appliquer strictement la Section 4 ci-dessus et [`reformulate-human`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/reformulate-human/SKILL.md) (**obligatoirement Google Traduction en mode « Classique » via `gtranslate_classic_prepare.py`, jamais de traduction LLM par Antigravity**, suivie uniquement d'une vérification/correction très chirurgicale des seuls contresens éventuels, zéro tiret cadratin).
  4. **Exécution mécanique selon les capacités disponibles, Rattachement natif aux fils (`v1.2.2`) & Règle permanente « Brouillon Unique / Zéro Empilement » (`26/12/2026`)** : préparer le brouillon dans le canal cible — pour un courriel sur l'une des six boîtes connectées au relais silencieux Thunderbird ESR `153.9.0` (extension `v1.2.2`, zéro permission d'envoi `compose.send`, zéro SMTP), utiliser en priorité la CLI `_agents/scripts-for-skills/tb_draft.py` (`create --account <email> --to <dest> --subject <objet> --body-file <fichier> [--reply-spark-id <id>] [--attach <chemin>]`). **Rattachement obligatoire aux fils de discussion** : dès qu'il s'agit d'une réponse à un fil existant, **toujours passer `--reply-spark-id <id>`** (et `tb_draft.py` effectue également une recherche automatique sur tout objet `Re:`). Le relais `draftRelay` enregistre un `.eml` RFC 5322 complet avec drapeau IMAP `\Draft` portant `In-Reply-To`, `References`, `Thread-Topic` et le `Thread-Index` enfant Exchange (y compris pour les messages parent archivés via synchronisation d'en-têtes à la demande), rattachant le brouillon à la conversation d'origine dans Gmail, Exchange Online et Spark Desktop. **Invariant absolu anti-empilement (directive permanente d'Henri du `26/12/2026`)** : (a) **ne jamais déposer de brouillon prématuré** dans Thunderbird tant que le texte ou les destinataires sont encore en cours de discussion ou d'itération ; n'écrire dans Thunderbird qu'après accord d'Henri ; (b) **ne conserver qu'une seule version par brouillon (la dernière validée)** : `tb_draft.py create` étiquette automatiquement chaque brouillon (`X-Antigravity-Draft: 1`, `X-Antigravity-Draft-Key`), enregistre d'abord la nouvelle version puis supprime automatiquement les versions antérieures remplacées (et `tb_draft.py delete --account <email> --id <id> [--allow-untagged]` permet de nettoyer explicitement un ancien brouillon antérieur à la `v1.1.0`, la suppression restant strictement verrouillée par code au seul dossier IMAP Brouillons sans jamais pouvoir toucher aux e-mails reçus, envoyés, archivés ni aux brouillons manuels d'Henri). Si le compte cible n'est pas connecté ou si le relais est indisponible, fournir le bloc prêt à copier-coller accompagné de la ligne d'objet et des pièces jointes copiées dans `Downloads/<Dossier>/` selon [`email-style`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/email-style/SKILL.md) — et n'exécuter un envoi définitif que lorsqu'il est techniquement disponible et explicitement autorisé par Henri (jamais via Thunderbird, toujours relu et envoyé par Henri dans Spark).

---

## 💡 Quels Sont les Exemples Concrets et les Anti-Patterns ?

### 📧 Exemple 1 : Comment Traiter un Courriel Professionnel ou Universitaire ?

**Texte Brut Soumis par Henri :**
> Bonjour Thomas, désolé de te déranger avec ça mais est-ce que tu as eu le temps de jeter un oeil sur le draft ? J'ai modifier la section 3 comme convenu avec Yash. Tiens moi au courant si tu as des remarques. Joyeusement, Henri

**Restitution du Skill /draft :**
> Bonjour Thomas, est-ce que tu as eu le temps de jeter un œil sur le draft ? J'ai modifié la section 3 comme convenu avec Yash. Tiens-moi au courant si tu as des remarques. Joyeusement, Henri

**Diff Commenté :**
| Avant | Après | Justification |
| :--- | :--- | :--- |
| *« désolé de te déranger avec ça mais est-ce que »* | *« est-ce que »* | Suppression de la sur-excusite ; attaque directe et chaleureuse. |
| *« un oeil »* | *« un œil »* | Typographie (ligature). |
| *« J'ai modifier »* | *« J'ai modifié »* | Participe passé avec l'auxiliaire avoir. |
| *« Tiens moi »* | *« Tiens-moi »* | Trait d'union impératif. |

---

### 💬 Exemple 2 : Comment Traiter un Message Court de Messagerie Instantanée ?

**Texte Brut Soumis par Henri :**
> Hello, c'est bon pour moi pour la réunion de 14h, désolé pour le délais de réponse j'étais en conf. A toute !

**Restitution du Skill /draft :**
> Hello, c'est bon pour moi pour la réunion de 14h, désolé pour le délai de réponse j'étais en conf. À toute !

**Diff Commenté :**
| Avant | Après | Justification |
| :--- | :--- | :--- |
| *« délais »* | *« délai »* | Orthographe (singulier). |
| *« A toute ! »* | *« À toute ! »* | Accentuation de la préposition majuscule. |

---

### 🚫 Anti-Pattern 1 : Comment Identifier et Bannir la Réécriture Complète Corporative ("Corpo-Wash") ?

**Ce Que l'IA Trompeuse Proposerait à Tort (STRICTEMENT INTERDIT) :**
> *« Cher Thomas, j'espère que tu vas bien et que ta semaine se déroule au mieux. Je me permets de revenir vers toi concernant notre manuscrit commun. Aurais-tu eu l'opportunité de prendre connaissance des dernières révisions ? Pour faire suite à nos échanges avec le Professeur Yash, j'ai pris l'initiative de remanier en profondeur la troisième section. Je reste à ton entière disposition pour tout échange complémentaire. Bien chaleureusement, Henri »*

> [!CAUTION]
> **Pourquoi c'est un échec critique** : Le texte a été dénaturé à 85%, transformé en bouillie corporative, rallongé inutilement et privé de son énergie d'origine. C'est une violation flagrante du skill `/draft`.

---

### 🚫 Anti-Pattern 2 : Comment Neutraliser la Sur-Excusite et l'Auto-Dépréciation Diplomatique ?

**Texte Soumis par Henri :**
> *« Désolé pour le retard, j'ai eu une semaine compliquée. Voici mon retour sur ton papier. Désolé d'avance si certaines remarques sont directes. »*

**Correction Chirurgicale Validée :**
> *« Merci pour ta patience ! Voici mon retour sur ton papier. Mes remarques se veulent directes et constructives pour faire avancer le projet :) »*

**Diff Commenté :**
| Avant | Après | Justification |
| :--- | :--- | :--- |
| *« Désolé pour le retard, j'ai eu une semaine compliquée. »* | *« Merci pour ta patience ! »* | Recadrage positif (gratitude vs culpabilité). |
| *« Désolé d'avance si certaines remarques sont directes. »* | *« Mes remarques se veulent directes et constructives pour faire avancer le projet :) »* | Affirmation bienveillante et professionnelle vs excuse préventive. |

---

## 📋 Quelle Est la Checklist de Contrôle Avant Restitution ?

Avant de renvoyer le résultat à Henri, l'agent audite rigoureusement sa propre production :
- [ ] **Suivi Diff Natif SlideFlow** : Les modifications sur une note Obsidian ou un manuscrit LaTeX (`latex_to_markdown.py`) sont-elles bien tracées dans `_agents/unread_baselines.json` sans appel `doc-version` ?
- [ ] **Taux de rétention $\ge 90\%$** : Au moins 90% à 95% du texte original d'Henri est-il strictement préservé mot pour mot ?
- [ ] **Subsidiarité chirurgicale** : Aucune réécriture globale ni restructuration stylistique arbitraire n'a-t-elle été commise ?
- [ ] **Résolution des balises <XXX>** : Toutes les balises sont-elles résolues (Cas A élégance, Cas B faits vérifiés sans invention) et tracées ?
- [ ] **Orthographe & syntaxe** : Toutes les coquilles réelles, accords et ponctuations ont-ils été corrigés au scalpel ?
- [ ] **Pièges diplomatiques** : La sur-excusite et la culpabilité passive ont-elles été neutralisées avec bienveillance ?
- [ ] **Bannissement des marqueurs IA** : Les tirets cadratins (`—`) ou d'incise (`–`) et le jargon corporatif sont-ils totalement absents ?
- [ ] **Règle de restitution d'Henri respectée** :
  * Lien cliquable en première ligne vers la note Obsidian modifiée (ou l'artéfact `brain/` pour un message ad hoc), avec bloc `<details><summary>📋 Texte Final Prêt à Copier</summary>` et zéro copie intégrale polluant le chat.
- [ ] **En cas de traduction vers l'anglais** : A-t-elle été réalisée **exclusivement via Google Traduction en mode « Classique »** (`gtranslate_classic_prepare.py`, jamais traduite par LLM), avec correction très chirurgicale limitée aux seuls éventuels contresens ?
- [ ] **Brouillon unique sans empilement (`tb_draft.py`)** : Le brouillon n'a-t-il été déposé dans Thunderbird qu'après validation d'Henri, en remplaçant toute version antérieure afin qu'une seule version finale subsiste dans Spark/Thunderbird (avec zéro capacité d'envoi) ?

---

## 📁 Spécificités issues des règles générales (Coffre Obsidian)

- **Sanctuarisation du Coffre & Zéro Fichier Brouillon Orphelin** : INTERDICTION FORMELLE ET ABSOLUE de créer des fichiers éphémères (`Reponse_Slack_*.md`, `Email_*.md`, `Message_*.md`) à la racine ou dans `notes/` du coffre `VoiceNotes/` (sauf demande expresse d'Henri). Tout brouillon de message vit soit dans un artéfact `<appDataDir>/brain/<conversation-id>/draft_*.md`, soit dans une section dédiée de la Note Maîtresse du projet concerné (suivie nativement par SlideFlow).
