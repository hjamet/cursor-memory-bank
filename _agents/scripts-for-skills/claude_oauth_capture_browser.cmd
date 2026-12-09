@echo off
rem Capture silencieusement l'URL OAuth localhost de `claude auth login`
rem lorsque passe dans `BROWSER=...` (empeche `rundll32 url,OpenURL`
rem d'ouvrir un onglet Chrome visible et de voler le focus).
setlocal DisableDelayedExpansion
set "URL=%~1"
if not defined URL exit /b 2
set "OUT=%CLAUDE_OAUTH_URL_FILE%"
if not defined OUT set "OUT=%TEMP%\claude_oauth_url.txt"
setlocal EnableDelayedExpansion
> "!OUT!" echo(!URL!
exit /b 0
