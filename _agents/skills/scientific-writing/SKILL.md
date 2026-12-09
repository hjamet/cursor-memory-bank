---
name: scientific-writing
description: "Charte de rédaction scientifique et académique senior (articles LaTeX/Overleaf, demandes de fonds/grants, protocoles éthiques/DMP et réponses aux reviewers) codifiant les directives d'Henri Jamet, Prof. Michalis Vlachos et Prof. Yash Raj Shrestha : paragraphes continus explicatifs, zéro liste à puces ni soupe de chiffres/parenthèses dans la prose (les chiffres vivent dans les tableaux), clarté auto-suffisante sans détails d'implémentation prématurés, Limitations concises et Related Work affirmé face aux relecteurs LLM, zéro tiret cadratin, purge des 112 clichés IA, workflow cible en 3 temps (fond IA -> réécriture manuelle FR progressive par Henri -> traduction EN fidèle phrase par phrase sans faute de syntaxe ni reformulation LLM et verrou anti-réécriture ultérieure), pipeline avoid-ai-writing + stealth_rewriter.py et synchronisation Overleaf."
---

# 📝 Comment Rédiger, Polir et Réviser des Textes Scientifiques et Académiques (`scientific-writing`) ?

> [!IMPORTANT]
> **Rôle Canonique : Charte Stylistique & Méthodologique Unifiée (Articles, Grants, DMP & Rebuttals)**
> Ce skill gouverne **toute rédaction scientifique ou académique** : manuscrits LaTeX sur Overleaf, **demandes de fonds de recherche (*grants*)**, dossiers éthiques / *Data Management Plans* (DMP), et lettres de réponse aux reviewers (`Response_to_Reviewers.tex`). Il codifie les directives d'**Henri Jamet**, du **Prof. Michalis Vlachos** ([Conseils Redaction Scientifique Michalis Vlachos.md](file:///c:/Users/Jamet/Documents/VoiceNotes/notes/Conseils%20Redaction%20Scientifique%20Michalis%20Vlachos.md)) et du **Prof. Yash Raj Shrestha** ([Conseils Methodologiques et Analyse de Yash Raj Shrestha.md](file:///c:/Users/Jamet/Documents/VoiceNotes/notes/Conseils%20Methodologiques%20et%20Analyse%20de%20Yash%20Raj%20Shrestha.md)).
> - **Pour la Relecture Chirurgicale d'un Brouillon Existant d'Henri** : Mobiliser conjointement [`draft`](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/skills/draft/SKILL.md) (rétention $\ge 90\,\%$ de la voix d'Henri).
> - **Pour la Revue Bibliographique Amont & l'Hygiène `.bib`** : Mobiliser [[skills/revue_litterature_scientifique|Revue de Littérature Scientifique & Zotero]] et vérifier tout fichier `.bib` sur **[https://refscheck.ch/](https://refscheck.ch/)** (`https://refscheck.ch/bib-fixer/`) via MCP Playwright en onglet furtif d'arrière-plan (ou convertir d'abord via **[AnyStyle](https://anystyle.io)** si la source est sans `.bib`).

---

## 1. 🏛️ Les 8 Règles d'Or de la Prose Scientifique Senior (Henri Jamet, Michalis Vlachos & Yash Raj Shrestha)

1. **LES PARAGRAPHES SONT DU TEXTE D'ARGUMENTATION CONTINU, LES CHIFFRES VIVENT DANS LES TABLEAUX (`Michalis Vlachos & Henri Jamet` — RAPPEL FERME DU `30/11/2026`)** :
   - *« Whenever you can use text without numbers, just do so. The numbers are for the tables. »* (`spark #66005`) · *« Le texte est là pour faire des explications et interprétations et les chiffres doivent se trouver dans les tableaux. Tu ne devrais jamais avoir dans les paragraphes des chiffres qui sont déjà dans les tableaux, ou alors un ou deux pour les affirmations les plus utiles. Pas de chiffre dans la conclusion ! »* (`SlideFlow 30/11/2026`).
   - **Zéro redondance table–prose & Création de tableau obligatoire** : ne **JAMAIS** recopier dans un paragraphe des statistiques déjà affichées dans un tableau ou sa note de bas de tableau (moyennes $\pm \sigma$, $\hat{\beta}$, IC 95 %, $p$-values, $\alpha$, ICC, variances). Si de nouveaux audits (robustesse, IRR, sensibilité, agrégations) produisent des chiffres sans tableau dédié, **créer d'abord un tableau compact** au lieu de déverser ces chiffres dans un paragraphe.
   - **Règles strictes par section** : (a) **Introduction** : zéro $\hat{\beta}$, IC ou $p$-value détaillé (renvoyer à la section Résultats) ; (b) **Résultats** : prose explicative fluide interprétant les mécanismes, au plus `1` à `2` chiffres phares indispensables dans tout un paragraphe (zéro batterie de parenthèses ou crochets) ; (c) **Conclusion** : **ZÉRO chiffre** (zéro effectif, pourcentage, $\hat{\beta}$ ou $p$-value — tous ont déjà été donnés plus haut).
   - **Interdiction des listes à puces et listes numérotées dans l'argumentation** : bannir les `1. ... 2. ...`, `- **Arm 1**: ...` et micro-paragraphes précédés d'un mini-titre en gras (`\noindent\textbf{Mini-titre.}`), qui hachent la lecture et trahissent immédiatement une génération LLM. Même dans un champ texte de portail de *grant* sans tableau LaTeX, rédiger en prose claire avec une arithmétique simple en toutes lettres plutôt qu'en sous-puces imbriquées.

2. **CLARTÉ AUTO-SUFFISANTE POUR UN LECTEUR EXTERNE & ZÉRO DÉTAIL D'IMPLÉMENTATION PRÉMATURÉ (`Henri Jamet`)** :
   - **Auto-suffisance** : écrire pour un professeur senior intelligent d'un autre domaine qui **n'a jamais lu nos articles précédents**. Bannir tout résumé codé incompréhensible hors contexte (*ex. interdit : « PKG plus multi-agent authoring outperformed monolithic generation (+0.42 Likert, p = 0.0036) »* $\to$ expliquer simplement que les cours structurés autour d'un graphe explicite de prérequis et d'agents spécialisés ont été jugés nettement supérieurs par un panel indépendant d'enseignants certifiés à ceux produits par un modèle standard en un seul prompt).
   - **Zéro identifiant administratif interne ou détail technique non acté** : ne jamais alourdir un texte avec des identifiants internes de dossiers/soumissions (`LOOP #6a0f06ef8bb73`, `#7201`, `#512`), des noms de fonctions (`snake_case`), ni **des choix d'implémentation bas niveau non actés et non pertinents pour la question scientifique** (`temperature = 0.0`, `vLLM`, variante exacte `Gemma-4-26B-A4B-IT`, `access_log off`, `uv.lock`). Exprimer le principe méthodologique ou de confidentialité durable (ex. exécuter des modèles open-weight localement sur l'infrastructure universitaire afin qu'aucune donnée participante ne transite par des API commerciales).

3. **L'ABSTRACT ET LE TITRE VENDENT UN MESSAGE UNIQUE, CLAIR ET FALSIFIABLE (`Michalis Vlachos & Yash Raj Shrestha`)** :
   - *« Abstract needs to SELL the paper, not confuse the reader. »* (`spark #65244`). Compréhensible en une seule lecture à vitesse normale : zéro acronyme non défini (`OSF`), zéro arithmétique secondaire d'effectifs, quantification uniquement sur 1 KPI intuitif majeur.
   - **Alignement strict Titre–Tables (`Yash #66415/#66417`)** : ne jamais promettre dans le titre/abstract plus que ce que les tables démontrent réellement (ex. proscrire *« accurate and explainable »* si l'explication dégrade la précision ; proscrire *« half the cost »* sur des moyennes bruitées ; harmoniser *double-blind* vs *triple-blind* et le nombre exact de participants ayant fourni des données).

4. **CONTINUITÉ NOTIONNELLE, TON NEUTRE & OVER-ASSURANCE BANNIE (`Michalis Vlachos, Henri Jamet 07/12/2026 & EAAI-27 R2`)** :
   - Construire le fil de pensée (*train of thought*) directement en anglais simple (*plain English*), paragraphe par paragraphe, en voix active concise, avec **un seul terme constant par concept** (ne jamais alterner *prompt target* et *model alignment* pour désigner la même chose). Sur les propositions/synopsis destinés aux superviseurs, adopter le **ton neutre, objectif et sobre de `/briefing`** (`I`/`my`, jamais de promesses assurées à 100 % type *« guarantees »*, *« yields a publishable finding »*, tableaux « Methodological Risks » IA-like ou étiquettes « Recommended » ; pas de sur-ingénierie anecdotique).
   - **Interdiction absolue du jargon corporate/pseudo-technique de réécriture IA (`EAAI-27 #66387 R2`)** : bannir les périphrases ampoulées (*« reaches the canonical benchmark of »* $\to$ *reaches the target score*, *« resolving empirically across 11 to 12 rounds »* $\to$ *lasting 11 to 12 rounds*, *« productively monetize deployed hardware infrastructure »*, *« replenished to an operational floor »*). Si une phrase sonne plus compliquée que l'idée qu'elle exprime, la simplifier radicalement.

5. **RIGUEUR CAUSALE, ARITHMÉTIQUE ENTIÈRE & LIMITATIONS CONCISES (`Yash Raj Shrestha & Michalis Vlachos`)** :
   - *« Reviewers forgive an honest null far more readily than a favourable model choice. »* (`spark #65620` & `#66415`). Présenter en tête le test primaire pré-enregistré avant toute analyse groupée exploratoire, modéliser les effets aléatoires croisés sans traiter des items répétés comme indépendants, **vérifier systématiquement l'arithmétique entière des métriques (`hits / N` entiers pour `Recall@K` à 1 cible/user et bornes exactes des $p$-values appariées binaires, `#66417`)**, vérifier que chaque `\cite{}` soutient exactement l'affirmation où il apparaît, et inclure une section **Limitations** dédiée mais **strictement concise (`1 à 2` limites ciblées, zéro inventaire auto-destructeur)** — à l'ère des relecteurs assistés par LLM, une longue liste de limitations est mécaniquement recyclée en faiblesses majeures et motifs de rejet (`08/12/2026`).

6. **STRUCTURE ÉPURÉE DES RÉPONSES AUX REVIEWERS (`Response_to_Reviewers.tex`, `Michalis Vlachos`)** :
   - Zéro sous-titre individuel (`\subsection{AE.1...}`) au-dessus des boîtes bleues `\begin{reviewbox}` : afficher directement la citation du reviewer dans la boîte bleue, suivie d'une réponse textuelle courte renvoyant aux tables (`see Table X`), sans réciter les chiffres.

7. **PARE-FEU DOUBLE-BLIND, RELATED WORK AFFIRMÉ & FIGURES/TABLEAUX AÉRÉS** :
   - En soumission anonyme (`double-blind`), zéro mention d'université (`UNIL`, `HEC Lausanne`), de ville ou d'identifiant éthique traçable.
   - Figures lisibles à taille d'impression (détails en `\caption{}`), tableau chronologique `Related Work` ancré dans la conférence cible qui **affirme nettement la rupture conceptuelle sans jamais présenter le papier comme incrémental ou auto-dépréciatif** (protéger le score de *Novelty* face aux relecteurs humains et LLM — Yash, `08/12/2026`), et matrices d'ablation visuelles sans redondance textuelle.

8. **CO-CONSTRUCTION & WORKFLOW CIBLE EN 3 TEMPS CONTRE LA DÉTECTION IA (`Henri Jamet, 09/12/2026`)** :
   - Valider en amont le synopsis 1 page recto-verso via [`idea-evaluator`](../idea-evaluator/SKILL.md) (`Novelty >= 3`, `Soundness >= 3`, `<= 6 mois`) ; écrire l'Abstract et l'Introduction dès le Jour 1 ; extraire la littérature réelle via Consensus et auditer via [`reviewer`](../reviewer/SKILL.md).
   - **Orientation rédactionnelle progressive en 3 temps (articles scientifiques)** : (1) **Fond avec l'IA** — rédiger, corriger et consolider l'intégralité du contenu scientifique (solidité méthodologique, résultats, tableaux, figures, citations) avec l'IA jusqu'à validation complète du fond ; (2) **Réécriture manuelle progressive en français par Henri (SlideFlow commentaire par commentaire)** — une fois le fond validé, Henri réécrit à la main en français les sections ciblées puis l'ensemble avec son propre style afin de résister aux détecteurs d'IA modernes des reviewers ; (3) **Traduction anglaise extrêmement fidèle + Verrou absolu anti-réécriture ultérieure** — traduire les phrases exactes d'Henri en anglais grammaticalement correct (jamais de mot-à-mot absurde ni de faute de syntaxe anglaise), mais **au plus près de chaque phrase écrite par Henri, sans aucune prise de liberté, reformulation massive ni réécriture « à la manière du modèle »** (qui réintroduirait les biais statistiques LLM). Une fois intégré dans le `.tex`, entourer/baliser le bloc par `% [HUMAN-AUTHORED: DO NOT REWRITE]` : **INTERDICTION ABSOLUE pour toute passe ultérieure d'agent** (polissage, révision, `stealth_rewriter.py`) de réécrire, lisser ou modifier le style de ces passages sans consigne explicite d'Henri.

---

## 2. 🚫 Bannissement Absolu des Tirets Cadratins (`—`, `--`) & des 112 Clichés IA

> [!CAUTION]
> **Cible Absolue : 0 Em-Dash (`—`, `–`, `---`, `--` hors intervalles numériques LaTeX `10--20` et mots composés ordinaires)** dans tout texte final. Remplacer par des virgules, parenthèses légères, deux-points (`:`), conjonctions (*while*, *whereas*) ou deux phrases courtes.

Purger systématiquement les marqueurs du corpus [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) :
- **Tier 1A (Interdits absolus)** : *delve, tapestry, landscape (fig.), realm, paradigm (galvaudé), embark, beacon, testament to, robust (non-stat.), comprehensive, cutting-edge, leverage (verbe), pivotal, underscores, meticulous, seamless, game-changer, watershed, nestled, vibrant, showcasing, deep dive, unpack, intricate, ever-evolving, holistic, actionable, learnings, synergy, interplay, embrace (fig.), load-bearing (fig.)*.
- **Tier 1B (Fausse formalité)** : *utilize* ($\to$ *use*), *in order to* ($\to$ *to*), *due to the fact that* ($\to$ *because*), *serves as* ($\to$ *is*), *features / boasts / commence / ascertain / endeavor*.
- **Tier 2 (Interdits en groupe $\ge 2$/paragraphe)** : *harness, navigate, foster, elevate, unleash, streamline, empower, bolster, spearhead, resonate, revolutionize, underpin, nuanced, crucial, multifaceted, ecosystem (fig.), myriad, plethora, encompass, catalyze, reimagine, galvanize, augment, illuminate, elucidate, juxtapose, cornerstone, paramount, nascent, burgeoning, overarching*.
- **Connecteurs mécaniques & tournures théâtrales bannis** : *Moreover, Furthermore, Additionally, Notably, Importantly* en tête de phrase ; *« In today's rapidly evolving... »* ; *« It is not merely X, but Y »*.

---

## 3. 🔬 Pipeline de Vérification (`avoid-ai-writing` + `stealth_rewriter.py`) & Exclusivité Overleaf

1. **Vérification déterministe systématique (`< 0,5 s`) + Garde-Fou Densité Numérique** :
   ```powershell
   node "c:\Users\Jamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\skills\ai-writing-detector\scripts\detect.js" --file "<fichier>" --context technical
   node "c:\Users\Jamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\scripts\check-style.js" "<fichier>" --config technical
   ```
   *(Cibles obligatoires avant tout `git push` : `document_classification: "HUMAN_ONLY"`, `highlight_sentence_for_ai: []`, `0` em-dash, **`0` chiffre dans `\section{Conclusion}`**, et zéro paragraphe de prose recopiant des batteries de statistiques déjà présentes dans un tableau.)*
2. **Érosion statistique GPU ([`stealth_rewriter.py`](file:///c:/Users/Jamet/Documents/VoiceNotes/_agents/scripts-for-skills/stealth_rewriter.py), uniquement si requise) & Garde-Fou Anti-Jargon** : exécuter en `bfloat16` natif sans flag `--fast`, vérifier avec `validate.js`, et **rejeter toute substitution lexicale qui remplace un terme simple du domaine par un synonyme pompeux ou hors registre** (*cf. Règle 4*).
3. **Exclusivité Git Overleaf, Nommage Canonique, Dossiers Locaux Propres & Diff Natif SlideFlow (`latex_to_markdown.py`)** :
   - Chaque manuscrit ou déclinaison (ex. version conférence *rebuttal* vs ArXiv v1 / repli / journal) vit dans son **propre projet Overleaf cloné dans son propre dossier local** sous `~/Documents/code/` (zéro multi-remotes croisés vers Overleaf, préservation absolue des apports des co-auteurs, édition bloc par bloc via `edit_file`, recompilation `pdflatex` systématique). **Nommage obligatoire de tout nouveau projet Overleaf** (*consigne d'Henri du `02/12/2026`*) : **`<Conférence> <Année> <Titre>`** (ex. `ACM DIS 2027 Digital Language Learning Platform`).
   - Après modification et `git push` sur Overleaf, convertir le `.tex` en note Obsidian (`notes/Manuscrit <Nom>.md`) via [`latex_to_markdown.py`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/scripts-for-skills/latex_to_markdown.py) (`--baseline-git <rev>`) afin que tout le diff soit consultable et commentable slide par slide dans SlideFlow (le MCP `doc-version` est désinstallé).

---

## 🔄 Boucle d'Auto-Évolution (`/learn` — Rasoir d'Ockham à taille constante)

À chaque critique ou retouche d'Henri ou de ses co-auteurs (Michalis Vlachos, Yash Raj Shrestha, Pamela Delgado), mettre à jour et condenser directement ces règles à taille constante, sans jamais empiler d'annexes en bas de fichier.
