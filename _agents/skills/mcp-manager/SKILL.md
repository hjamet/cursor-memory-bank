---
name: mcp-manager
description: "Gestion et exécution en ligne de commande de serveurs et outils MCP."
---
# MCP Manager Skill

Ce skill fournit les instructions et standards pour configurer, gérer et utiliser des serveurs MCP (Model Context Protocol) via l'outil en ligne de commande `mcp-cli`.

## 1. Emplacement du fichier de configuration

Le fichier de configuration centralisé des serveurs MCP est situé à :
`$HOME\.config\mcp\mcp_servers.json` (`C:\Users\Jamet\.config\mcp\mcp_servers.json` sur PC perso, `C:\Users\hjamet\.config\mcp\mcp_servers.json` sur PC UNIL).

Pour s'assurer que `mcp-cli` trouve toujours la bonne configuration dans n'importe quel environnement shell, la variable d'environnement `$env:MCP_CONFIG_PATH` ou `MCP_CONFIG_PATH` peut être définie :
```powershell
$env:MCP_CONFIG_PATH = "$HOME\.config\mcp\mcp_servers.json"
```

---

## 2. Configuration des Serveurs MCP (`mcp_servers.json`)

Le fichier `mcp_servers.json` utilise la structure standard `mcpServers` :

```json
{
  "mcpServers": {
    "consensus": {
      "command": "npx.cmd",
      "args": ["-y", "mcp-remote", "https://mcp.consensus.app/mcp"]
    },
    "remote_service": {
      "url": "https://api.example.com/sse",
      "headers": {
        "Authorization": "Bearer YOUR_TOKEN"
      }
    }
  }
}
```

### Types de transport supportés :
1. **Stdio (Local)** : Spécifier `"command"` (ex: `npx`, `node`, `bunx`, `python`) et la liste d'arguments `"args"`. Optionnellement `"env"` pour les variables d'environnement.
2. **SSE / Streamable HTTP (Remote)** : Spécifier `"url"` (et optionnellement `"headers"`).

---

## 3. Filtrage des outils (`allowedTools` / `disabledTools`)

Pour réduire le bruit et protéger le contexte LLM, `mcp-cli` permet de restreindre ou masquer certains outils au niveau de chaque serveur :

### Autoriser uniquement certains outils (`allowedTools`)
```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_..." },
      "allowedTools": ["search_repositories", "get_file_contents"]
    }
  }
}
```

### Masquer des outils spécifiques (`disabledTools`)
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\Users\\hjamet"],
      "disabledTools": ["delete_file", "move_file"]
    }
  }
}
```

---

## 4. Utilisation de `mcp-cli`

`mcp-cli` permet d'explorer et d'exécuter des outils MCP directement en ligne de commande sans charger dynamiquement l'intégralité des schémas JSON dans le contexte de l'assistant.

### Commandes principales

1. **Lister les serveurs configurés**
   ```bash
   mcp-cli
   # Ou avec descriptions d'outils
   mcp-cli -d
   ```

2. **Inspecter un serveur ou un outil**
   ```bash
   # Lister les outils exposés par un serveur
   mcp-cli info <server_name>
   
   # Afficher le schéma d'arguments et la description d'un outil spécifique
   mcp-cli info <server_name> <tool_name>
   # Syntaxe alternative par slash :
   mcp-cli info <server_name>/<tool_name>
   ```

3. **Rechercher des outils par filtre glob (`grep`)**
   ```bash
   mcp-cli grep "*file*"
   mcp-cli grep "*search*"
   ```

4. **Appeler un outil (`call`)**
   ```powershell
   # Recommandé sous Windows PowerShell 5.1 : pipe stdin (évite la suppression des guillemets doubles JSON par mcp-cli.ps1)
   '{"query": "sequential recommendation residual dominance", "year_min": 2024}' | mcp-cli call consensus search

   # Transmission par fichier payload.json via stdin avec séquences Unicode \uXXXX (recommandé pour les objets JSON contenant des accents sous Windows PowerShell 5.1, car @payload.json n'est pas supporté par @wong2/mcp-cli et le pipe PowerShell 5.1 remplace les accents UTF-8 bruts par '?')
   Get-Content -Raw payload.json | mcp-cli call <server_name> <tool_name>
   ```

---

## 5. Bonnes Pratiques & Gestion du Contexte LLM

- **Ne pas surcharger le contexte** : Au lieu d'enregistrer de nombreux serveurs MCP lourds directement en MCP eager/lazy dans la session d'agent (seul `playwright` reste monté dans `.gemini/antigravity/mcp_config.json`), utiliser `mcp-cli` pour exécuter ponctuellement des outils à la demande (`composio`, `consensus` ; les serveurs MCP `aivc` et `doc-version` étant définitivement désinstallés).
- **Validation** : Toujours exécuter `mcp-cli info <server>` après l'ajout d'un serveur dans `mcp_servers.json` pour s'assurer que la connexion s'établit et que les outils répondent correctement.

---

## 6. Reconnexion OAuth Autonome des Serveurs `mcp-remote` via MCP Playwright (ex. `consensus`)

Lorsque le jeton OAuth `mcp-remote-v1` (`$HOME\.mcp-auth\mcp-remote-v1\*_tokens.json`) d'un serveur distant comme **`consensus`** (`https://mcp.consensus.app/mcp`, hash `0d6292b458f575e10a682cdebc78bf82`) est absent, expiré ou refusé (`401`), **ne JAMAIS solliciter Henri pour une autorisation manuelle** : Henri est déjà connecté à Consensus (`henri.jamet@unil.ch`) dans Chrome et l'agent DOIT se reconnecter en totale autonomie, sans voler le focus (`web-playwright.md`) :

1. **Démarrer le serveur callback local en arrière-plan sans popup navigateur** (`WaitMsBeforeAsync: 8000`) grâce au préchargement `_agents/scripts-for-skills/mcp_remote_no_browser.cjs` (bloque uniquement l'ouverture automatique d'un onglet visible par `open` tout en laissant `mcp-remote-client` imprimer l'URL OAuth sur `stderr` et écouter sur `http://127.0.0.1:<port>/oauth/callback`) :
   ```powershell
   $env:NODE_OPTIONS = "--require=$HOME\Documents\VoiceNotes\_agents\scripts-for-skills\mcp_remote_no_browser.cjs"
   npx.cmd -y -p mcp-remote mcp-remote-client https://mcp.consensus.app/mcp --auth-timeout 180
   ```
   Récupérer dans la sortie de la tâche d'arrière-plan l'URL complète sous `Please authorize this client by visiting:` (ex. `https://consensus.app/oauth/authorize/?...&redirect_uri=http%3A%2F%2F127.0.0.1%3A6761%2Foauth%2Fcallback...`).
2. **Autoriser dans un onglet furtif MCP Playwright (`web-playwright.md`, zéro `select` / `bringToFront`)** :
   - Vérifier `browser_tabs(action="list")`. Si `0` est `about:blank`, naviguer dedans via `browser_navigate` ; sinon ouvrir un nouvel onglet d'arrière-plan via `browser_tabs(action="new", url="<OAUTH_URL>")` sans toucher aux onglets personnels d'Henri.
   - Cibler l'onglet en arrière-plan via `browser_run_code_unsafe` (`const target = page.context().pages().find(p => p.url().includes('consensus.app/oauth'))`), cliquer sur le bouton **`Connect`** (`target.getByRole('button', { name: 'Connect', exact: true }).click()`), attendre la redirection vers `http://127.0.0.1:` (`Authorization successful!`), puis **fermer immédiatement l'onglet (`await target.close()`)**.
   - *Si Chrome n'est pas connecté à Consensus* : tenter la connexion via NordPass CLI (`np`) selon `web-playwright.md` ; uniquement si `np` est verrouillé ou hors session interactive, basculer en repli Playwright / signaler le blocage exact (`Fail-Fast`).
3. **Vérifier le jeton et la connectivité réelle** :
   ```powershell
   $env:MCP_CONFIG_PATH = "$HOME\.config\mcp\mcp_servers.json"
   Get-ChildItem "$HOME\.mcp-auth\mcp-remote-v1\*_tokens.json"
   mcp-cli info consensus
   ```
   `mcp-remote` persiste à la fois `access_token` et `refresh_token` dans `0d6292b458f575e10a682cdebc78bf82_tokens.json` (rafraîchissement automatique) et expose les `8` outils Consensus (`search`, `create_thread`, `add_to_thread`, `get_thread`, `find_threads`, `get_full_text`, `get_citations`, `get_references`).
