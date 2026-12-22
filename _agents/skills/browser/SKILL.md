---
name: browser
description: "Assistance interactive sur formulaires web ou inspection de pages précises à la demande d'Henri."
---
# 🌐 Comment le Skill Browser Pilote-t-il Playwright MCP et la Navigation Sémantique ?

Ce skill définit l'architecture, la matrice d'outils et les protocoles opérationnels pour la navigation, l'exploration web et l'assistance interactive via le **serveur officiel Microsoft Playwright MCP (`@playwright/mcp`)** dans l'écosystème Antigravity.

---

## 1. 🏛️ Comment Playwright MCP et le Profil Persistant S'Articulent-ils ?

### 1.1 🎯 Quel Est le Rôle du Navigateur et Quand le Déclencher ?
- **Usage Ciblé & Non-Autonome** : Ce skill ne doit pas être auto-invoqué pour des explorations générales. Il est réservé aux situations où Henri demande expressément une assistance pour inspecter une page web précise ou interagir avec un formulaire web.
- **Primauté des Outils Directs** : Pour toute recherche ou collecte de données, l'agent utilise en priorité les outils CLI, les commandes système, les fichiers locaux et les MCP dédiés. Le navigateur n'intervient que pour les informations ou interactions inaccessibles autrement.

### 1.2 👁️ Comment Fonctionne l'Arbre d'Accessibilité (browser_snapshot) et les Références Stables (ref) ?
- **Élimination des Dumps HTML Lourds** : Fini les injections de pages HTML massives qui saturent la fenêtre de contexte.
- **Arbre d'Accessibilité Sémantique** : L'outil `browser_snapshot` capture la structure accessible de la page (rôles ARIA, libellés, valeurs, états actif/coché/sélectionné).
- **Identifiants Uniques Stables (`ref`)** : Chaque élément interactif est indexé par un identifiant court et stable (`ref`, ex: `ref="12"`), utilisable directement comme cible dans les outils d'interaction (`browser_click(ref="12")`, `browser_type(ref="12", text="...")`, etc.).
- **Recherche Ciblée Économe (`browser_find`)** : Pour localiser un élément sans recharger tout l'arbre, `browser_find` recherche par texte ou regex et renvoie uniquement le fragment hiérarchique pertinent avec son `ref`.

### 1.3 🚀 Comment Playwright MCP S'Articule-t-il avec l'Extension Chrome Active d'Henri ?
- **Mode Extension Connecté (`--extension`)** : Le serveur Playwright MCP est directement connecté à l'instance Google Chrome quotidienne et active d'Henri via l'extension officielle Chrome Playwright et son jeton d'authentification (`PLAYWRIGHT_MCP_EXTENSION_TOKEN`).
- **Configuration Active (`mcp_config.json`)** :
  ```json
  "playwright": {
    "command": "npx.cmd",
    "args": [
      "-y",
      "@playwright/mcp@latest",
      "--extension",
      "--no-tab-group",
      "--background",
      "--init-script",
      "<chemin_vault>\\_agents\\scripts-for-skills\\playwright_init_suppress_ext_frames.js"
    ],
    "env": {
      "PLAYWRIGHT_MCP_EXTENSION_TOKEN": "<jeton local>"
    }
  }
  ```
- **Conséquences & Impératifs Opérationnels Majeurs** :
  - **Accès Direct aux Sessions Actives** : L'agent bénéficie instantanément des sessions, cookies et connexions déjà ouvertes par Henri dans son navigateur quotidien (SSO UNIL EduID, Moodle, Google Workspace, Prolific), sans ressaisie d'identifiants.
  - **Onglets Chrome Normaux sans Vol de Focus & Anti-Détachement NordPass Transparent (`22/12/2026`)** : Puisque le serveur pilote le navigateur Chrome quotidien d'Henri, toute commande provoquant un focus de fenêtre (`bringToFront()`) perturbe directement son poste de travail Windows. Les drapeaux `--no-tab-group --background --init-script ...\playwright_init_suppress_ext_frames.js` (`Playwright Extension >= 0.7.0`) ouvrent des **onglets Chrome normaux et visibles** sans groupe orphelin et sans voler le focus (`chrome.tabs.create({ active: false })`, `Page.bringToFront` ignoré), et neutralisent exclusivement dans les onglets Playwright l'injection de l'`<iframe>` `biometrics.html` de NordPass (`data-np-skip="true"` + sentinelle `<nordpass-frame>` inerte à `document_start`) sans toucher aux réglages Chrome d'Henri ni à son autofill quotidien. `--close-tabs-on-disconnect` est **retiré** pour ne jamais fermer de force une page laissée en attente de validation d'Henri (cf. [web-playwright.md](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/rules/web-playwright.md)).
  - **Zéro Doublon, Maintien Ouvert pour Validation Humaine & Nettoyage des Onglets Techniques (`22/12/2026`)** : Vérifier d'abord `browser_tabs(action="list")` ; réutiliser directement `0: about:blank` ou un onglet Playwright déjà ouvert sur le domaine via `browser_navigate` (n'appeler `browser_tabs(action="new")` que si deux sites doivent rester ouverts simultanément). **Filet de sécurité détachement Chrome (`Chrome may have detached the debugger...`)** : si une autre extension tierce provoquait malgré `--init-script` un détachement d'onglet, **ne JAMAIS boucler en re-naviguant et re-cliquant** — limiter à **1 reprise max** avec remplissage sans focus via `page.evaluate`, puis **STOP (`Fail-Fast`)** en cas de 2e détachement. **Règle de fermeture sélective** : **NE JAMAIS fermer un onglet qui attend une validation, soumission ou action manuelle d'Henri** (le laisser ouvert en onglet Chrome normal pour qu'Henri puisse valider directement) ; en revanche, fermer proprement tout onglet auxiliaire ou technique inutile au fil de l'eau puis en fin de mission terminée sans attente humaine (`action="list"` avant `action="close"` en ordre décroissant, y compris `0: about:blank`).

---

## 2. 🛠️ Quelle Est la Matrice Canonique des 24 Outils Playwright MCP ?

Le serveur `@playwright/mcp` expose 24 outils spécialisés couvrant l'intégralité du cycle de navigation, d'inspection et d'action :

| Outil | Description & Rôle | Usage Type |
| :--- | :--- | :--- |
| `browser_navigate` | Navigue vers l'URL spécifiée. | Chargement initial d'une page ou changement d'adresse. |
| `browser_navigate_back` | Revient à la page précédente dans l'historique de navigation. | Retour arrière dans le flux. |
| `browser_snapshot` | Capture l'arbre d'accessibilité sémantique de la page avec les identifiants `ref`. | **Outil primaire d'observation** : analyse d'état, repérage des cibles. |
| `browser_find` | Recherche de texte ou regex dans l'arbre d'accessibilité. | Repérage rapide d'un élément précis et de son `ref` sans snapshot complet. |
| `browser_click` | Effectue un clic sur un élément via son `ref` ou sélecteur. | Activation de boutons, liens, cases à cocher, onglets. |
| `browser_hover` | Survole un élément interactif via son `ref`. | Déclenchement de menus flottants, infobulles (*tooltips*). |
| `browser_type` | Saisit du texte dans un champ éditable via son `ref`. | Saisie progressive de contenu texte. |
| `browser_fill_form` | Remplit en masse plusieurs champs d'un formulaire. | Remplissage groupé et atomique de formulaires. |
| `browser_select_option` | Sélectionne une ou plusieurs options dans un menu déroulant (`<select>`). | Choix dans des listes déroulantes standard. |
| `browser_press_key` | Émet une frappe clavier spécifique (`Enter`, `Tab`, `Escape`, flèches). | Validation clavier, navigation accessible, raccourcis. |
| `browser_drag` | Réalise un glisser-déposer (*drag and drop*) entre deux éléments. | Réorganisation de listes, interactions kanban. |
| `browser_drop` | Dépose des fichiers ou données MIME sur un élément cible. | Simulation de drop externe sur une zone de dépôt. |
| `browser_file_upload` | Téléverse un ou plusieurs fichiers locaux sur un champ d'upload. | Dépôt de documents, justificatifs, pièces jointes. |
| `browser_handle_dialog` | Répond ou rejette une boîte de dialogue native (`alert`, `confirm`, `prompt`). | Clôture des popups système bloquantes. |
| `browser_tabs` | Liste, crée (`action="new"`), ou ferme (`action="close"`) les onglets. **Interdiction absolue d'`action="select"`** (`bringToFront()`). **Ne jamais fermer** un onglet en attente de validation d'Henri ; fermer immédiatement tout onglet technique inutile puis en ordre décroissant en fin de mission autonome achevée + vérification `action="list"`. | Cycle de vie des onglets Chrome normaux sans vol de focus. |
| `browser_wait_for` | Attend l'apparition/disparition d'un texte ou l'écoulement d'un délai. | Synchronisation sur chargements asynchrones ou transitions UI. |
| `browser_evaluate` | Évalue une expression JavaScript dans la page ou sur un élément. | Extraction avancée de propriétés DOM en lecture seule. |
| `browser_console_messages` | Récupère l'historique des messages et erreurs console. | Diagnostic d'erreurs JavaScript ou avertissements front. |
| `browser_network_requests` | Liste numérotée des requêtes réseau depuis le chargement. | Surveillance des appels XHR / Fetch asynchrones. |
| `browser_network_request` | Fournit les détails complets (en-têtes, corps) d'une requête réseau précise. | Diagnostic de payload d'API ou d'échec de réponse HTTP. |
| `browser_take_screenshot` | Capture une image PNG de la page ou d'un élément spécifique. | Preuve visuelle, contrôle de rendu graphique. |
| `browser_resize` | Redimensionne la fenêtre du navigateur (dimensions viewport). | Tests de responsive design et adaptation mobile/desktop. |
| `browser_close` | ⚠️ **Proscrit pour un onglet unitaire**. Tente de détruire tout le contexte partagé et lève une exception bloquante en mode extension. Utiliser exclusivement `browser_tabs(action="close")`. | Fermeture globale de session Playwright. |
| `browser_run_code_unsafe` | Exécute un snippet de code Playwright arbitraire dans le serveur. **Interdiction formelle d'y appeler `page.bringToFront()` ou `window.focus()`** : cibler l'onglet voulu via `page.context().pages().find(...)` sans jamais l'activer au premier plan. | Scripting complexe bas niveau (réservé aux cas spécifiques). |

---

## 3. 🔀 Quels Sont les Deux Modes d'Usage Opérationnels ?

Le skill opère selon deux modes d'action rigoureusement étanches selon la nature de la mission :

### 3.1 📝 Comment Fonctionne le Mode 1 : Assistance Interactive & Formulaires Éthiques d'Henri ?
Ce mode s'applique aux saisies sensibles sur des portails institutionnels (ex: formulaires éthiques CER-UNIL, administration des cours Moodle, configurations de plateformes scientifiques comme Prolific) :

- **Protocole sur Onglets Chrome Normaux sans Vol de Focus** :
  1. *Initialisation discrète* : vérifier `browser_tabs(action="list")` ; réutiliser directement `0: about:blank` via `browser_navigate(url="<URL>")` (ou ouvrir via `browser_tabs(action="new", url="<URL>")` uniquement si `0` est une page personnelle d'Henri).
  2. *Observation sans vol de focus* : `browser_snapshot` et inspections ciblées sans jamais appeler `browser_tabs(action="select")` ni perturber la fenêtre Windows active d'Henri.
  3. *Maintien ouvert pour validation humaine vs fermeture des onglets auxiliaires* : **laisser impérativement ouvert l'onglet Chrome normal** sur toute page qui attend une validation, confirmation, soumission ou 2FA manuelle d'Henri ; ne fermer via `browser_tabs(action="close", index=...)` que les onglets auxiliaires devenus inutiles (ex. `about:blank`, Google Messages SMS) ou les onglets d'une mission intégralement achevée sans action attendue d'Henri.
- **Accès aux Identifiants via NordPass CLI (`np`), Codes SMS via Google Messages & Relais 2FA** : L'extension Chrome NordPass (`eiaeiblijfjekdanodkjadfinkhbfgcd`) tourne dans un monde isolé inaccessible à Playwright CDP (et injecte un `<iframe>` autofill susceptible de détacher `chrome.debugger` au focus d'un `<input>` si son accès site est « Sur tous les sites »). Lorsqu'un site demande une connexion (session expirée ou portail non connecté), utiliser directement la **CLI officielle NordPass (`np`, `%LOCALAPPDATA%\Programs\NordPass CLI\np.exe`, auto-installée et maintenue déverrouillée silencieusement toutes les `10 min` par SlideFlow dès qu'Henri l'a déverrouillée une fois)** selon la procédure suivante :
  1. Vérifier l'état du coffre via `np whoami --format json` (si verrouillé ou session expirée, le signaler en texte clair dans le chat sans jamais appeler `ask_question`, afin qu'Henri exécute `np unlock` ou `np signin`).
  2. Identifier l'entrée avec `np item list --type password --search "<site>" --format json`, puis récupérer le mot de passe via `np item get <id> --field password --format json` et remplir les champs via Playwright `.fill(..., { force: true })` (ne pas compter sur `Ctrl+V` presse-papiers dans un onglet non actif). **Ne jamais recopier ni afficher de mot de passe dans le chat, les notes ou les artéfacts.**
  3. **Récupération autonome des codes OTP et liens de confirmation SMS via Google Messages (`https://messages.google.com/web` — directives & accord explicite d'Henri des `11/12` & `22/12/2026`)** : dès qu'un site déclenche l'envoi d'un **code ou d'un lien de vérification/confirmation par SMS**, **ne JAMAIS présumer qu'un téléphone physique est obligatoire ni demander à Henri sans vérifier d'abord** :
     - Garder la page cible ouverte et ouvrir un second onglet Chrome normal (sans voler le focus) sur `https://messages.google.com/web` (`browser_tabs(action="new", url="https://messages.google.com/web")`, zéro `select`/`bringToFront`).
     - Inspecter cet onglet sans l'activer (`page.context().pages().find(p => p.url().includes('messages.google.com'))`) : si la session était active sur un autre PC, cliquer sur *« Utiliser ici »* / *« Use here »* ; attendre ensuite l'arrivée du SMS correspondant au service (scrutation silencieuse jusqu'à `~60–90 s`), extraire le code OTP (ou ouvrir le lien de confirmation dans Chrome pour vérifier s'il est directement validable), puis **fermer aussitôt l'onglet Google Messages** (ne jamais recopier le contenu des conversations privées dans le chat ou les notes).
     - Si la page redirige vers `/web/welcome` ou `/web/pair` (poste non encore appairé une fois avec le téléphone d'Henri), annuler toute demande d'association, fermer l'onglet et signaler en texte clair à Henri d'appairer une fois `https://messages.google.com/web` dans Chrome.
  4. Pour toute autre **double authentification non automatisable** (biométrie/passkey sur téléphone, code PIN/secret absent du coffre, notification Push Authenticator), un CAPTCHA ou une vérification préalable demandée par Henri, **laisser la page cible ouverte dans Chrome**, le signaler en texte clair dans le chat et, si pertinent en session interactive, poser un timer `schedule` pour revérifier après validation par Henri (ou le consigner en `- [ ] 🚨` en `/one-shot`) — **sans jamais bloquer la session avec `ask_question`**.
- **Autonomie de Validation & Garde-fous Sensibles (`22/12/2026`)** : l'ancienne interdiction générale de validation finale est supprimée (cf. [web-playwright.md](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/rules/web-playwright.md)). L'agent peut valider jusqu'au bout toute opération préparatoire ou réversible sans transfert définitif d'argent ni visibilité externe auprès de tiers (ex. ajout d'un bénéficiaire bancaire) ainsi que toute opération pour laquelle Henri a donné son accord explicite de validation finale. Seules trois catégories exigent toujours un accord préalable explicite d'Henri : les transferts d'argent / achats / paiements, les validations d'opérations bancaires lourdes ou irréversibles, et l'envoi de messages à des tiers sans validation du contenu du message lui-même (en laissant alors l'onglet Chrome normal ouvert si Henri a demandé à vérifier avant validation).
- **Plafond Strict de 5 Actions par Lot (≤ 5 actions)** :
  * Les actions sont découpées en paquets digestes de 1 à 5 actions maximum dans `<appDataDir>\brain\<conversation-id>\lot_actions_browser_XX.md` (`RequestFeedback: true`).
  * Chaque action comporte : localisation précise, libellé exact du champ, texte à copier prêt à l'emploi (fenced code block), et justification réglementaire/méthodologique.
  * Zéro texte barré (`line-through`) ni souligné (`underline`) dans les présentations de diffs.
- **Conformité Déterministe à `scientific-writing-style`** :
  * 0 Tiret Cadratin (Zero Em-Dash : proscription absolue de `—`, `---` ou `--`).
  * Proscription déterministe des clichés IA (avoid-ai-writing).
  * Posture et sobriété de chercheur senior (ton direct, factuel, zéro réchauffement).
- **Règle de l'Élagage au Fil de l'Eau (Pruning & Clean Artifact)** :
  * Dès qu'Henri applique une action et que la vérification `browser_snapshot` certifie sa présence conforme dans le DOM, l'action validée est **immédiatement purgée de l'artéfact**.
  * L'artéfact ne contient en permanence **que les actions restant réellement à accomplir**, et se termine propre et vide (ou message de validation totale).

### 3.2 🤖 Comment Fonctionne le Mode 2 : Automatisation Autonome (Scouts & Builders) ?
Ce mode s'applique à tous les agents d'exploration, de test et d'implémentation (ex: `hotel-scout`, cartographies Google Maps, prospection de documentation web, vérification d'interfaces graphiques développées par les builders) :

- **Cycle de Vie Autonome sur Onglets Normaux sans Vol de Focus** :
  1. *Initialisation discrète* : vérifier `browser_tabs(action="list")` ; réutiliser `0: about:blank` via `browser_navigate(url="<URL>")` (ou `browser_tabs(action="new", url="<URL>")` uniquement si `0` est un onglet personnel d'Henri).
  2. *Interactions sans vol de focus* : navigation (`browser_navigate`), clics (`browser_click`), saisies (`browser_fill_form`, `browser_type`), attentes (`browser_wait_for`) et snapshots exécutés directement via CDP sur la page courante, avec **interdiction formelle d'appeler `browser_tabs(action="select")`**.
  3. *Nettoyage des onglets techniques (`try/finally`)* : fermer chaque onglet purement technique via `browser_tabs(action="close", index=...)` dès que la page n'est plus requise puis, en fin de mission autonome achevée sans attente humaine, fermer en ordre d'index décroissant tous les onglets de la mission (y compris `0: about:blank`) et contrôler par un dernier `browser_tabs(action="list")` que le Chrome d'Henri reste propre. Si la mission débouche sur une page que Henri doit valider ou inspecter, la laisser ouverte.
- **Autonomie Opérationnelle Complète** :
  * L'agent navigue librement (`browser_navigate`, `browser_navigate_back`, `browser_tabs`).
  * Il explore et interagit avec la page (`browser_snapshot`, `browser_click`, `browser_fill_form`, `browser_hover`, `browser_select_option`).
  * Il vérifie la stabilité des interfaces (`browser_wait_for`, `browser_take_screenshot`).
- **Zéro Blocage ni Cérémonie** : Les agents ne demandent aucune autorisation superflue pour naviguer, cliquer ou inspecter lors des missions de scoutisme ou de test.

---

## 4. 🛡️ Comment la Preuve Matérielle et la Doctrine Zero-Trust Sont-elles Appliquées ?

Conformément aux principes Zero-Trust régissant Antigravity :

1. **Zéro Simulation & Zéro Extrapolation** :
   - INTERDICTION STRICTE d'extrapoler ou d'inventer le contenu d'une page web sans appel d'outil réel.
   - Ne jamais prétendre avoir inspecté un site, un formulaire ou une cartographie sans avoir exécuté les outils Playwright.
2. **Preuves Brutes Obligatoires** :
   - Toute affirmation relative à l'état d'une page doit être appuyée par des données factuelles vérifiables :
     * Extrait textuel du nœud d'accessibilité issu de `browser_snapshot` ou `browser_find` avec son `ref` et ses attributs réels.
     * Ou capture d'écran horodatée issue de `browser_take_screenshot`.
