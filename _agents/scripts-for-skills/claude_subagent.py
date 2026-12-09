#!/usr/bin/env python3
"""Pont Antigravity -> Claude Opus / Sonnet via Antigravity Claude (`agy.exe`) ou Claude Code (`claude -p`).

Permet à un agent ou sous-agent Antigravity de déléguer une mission à Claude
comme à un sous-agent, via `run_command`, sans serveur MCP (donc sans timeout
MCP), en routant automatiquement (`--backend auto` par défaut) vers le pool
ayant le quota hebdomadaire le plus disponible par rapport à la cible de 96 %.

Exemples (PowerShell) :
  python claude_subagent.py --prompt-file brief_claude.md --cwd .
  python claude_subagent.py --quota-only
  python claude_subagent.py --backend agy --prompt "Réponds juste PONG" --mode plan --no-contract
  python claude_subagent.py --resume <SESSION_ID> --prompt "Continue : corrige maintenant le test"

Sortie stdout (toujours dans cet ordre) :
  QUOTA_AGY_CLAUDE_5H: <utilization>% (reset <YYYY-MM-DD HH:MM>, reste <XhYm>)
  QUOTA_AGY_CLAUDE_7D: <utilization>% (reset <YYYY-MM-DD HH:MM>, reste <XjYh> | cible_96%: <cible_pct>% | delta: <delta>%)
  QUOTA_CLAUDE_CODE_5H: <utilization>% (reset <YYYY-MM-DD HH:MM>, reste <XhYm>)
  QUOTA_CLAUDE_CODE_7D: <utilization>% (reset <YYYY-MM-DD HH:MM>, reste <XjYh> | cible_96%: <cible_pct>% | delta: <delta>%)
  BACKEND: <agy|claude> (<model_id>)
  SESSION: <session_id>          -> à réutiliser avec --resume pour un échange multi-tours
  STATUS: ok | error (exit N)
  COST_USD: <estimation>
  LOG: <chemin du JSON brut complet>
  ARTEFACT: <chemin>             -> seulement si --artefact est fourni et que le fichier existe
  ----- RESULT -----
  <réponse finale de Claude>

Code retour : celui du binaire exécuté (0 = succès).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_LOG_DIR = Path.home() / ".claude" / "antigravity-runs"
CONTRACT = """Tu interviens comme SOUS-AGENT d'un superviseur Antigravity qui travaille pour Henri Jamet.
- Tu n'as pas d'humain en face : ne pose aucune question, fais un choix raisonnable et signale-le.
- Respecte strictement le périmètre de fichiers donné par le brief ; tout écart est signalé comme `ÉCART`, jamais fait en silence.
- Pas de fallback silencieux, pas de valeur en dur, pas de try/except qui avale les erreurs.
- Si le brief demande un artefact, écris-le au chemin indiqué (sources brutes, chemins:Lxx-Lyy, commandes + code retour) au fur et à mesure de chaque étape et termine ta réponse par la ligne exacte `ARTEFACT: <chemin absolu>`.
- Termine toujours par une section `## Qu'est-ce que je pense qui échappe au superviseur ?`.
- Écris en français."""


def find_claude() -> str:
    exe = shutil.which("claude")
    if exe:
        return exe
    candidate = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".local" / "bin" / "claude.exe"
    if candidate.exists():
        return str(candidate)
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        desktop_candidates = sorted(Path(local_appdata).glob("Claude-Data/*/claude-code/*/*/claude.exe"))
        if desktop_candidates:
            return str(desktop_candidates[-1])
    raise FileNotFoundError(
        "ERREUR: exécutable `claude` introuvable. Installer Claude Code : "
        "`irm https://claude.ai/install.ps1 | iex` (PowerShell), puis rouvrir le terminal."
    )


def find_agy() -> str:
    exe = shutil.which("agy")
    if exe:
        return exe
    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "agy" / "bin" / "agy.exe",
        Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe",
        Path(r"C:\Users\hjamet\AppData\Local\agy\bin\agy.exe"),
        Path(r"C:\Users\Jamet\AppData\Local\agy\bin\agy.exe"),
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    raise FileNotFoundError("ERREUR: exécutable `agy.exe` introuvable dans AppData\\Local\\agy\\bin\\agy.exe.")


def _compute_normalized_quota(
    five_hour_pct: float,
    five_hour_reset: str | None,
    seven_day_pct: float,
    seven_day_reset: str | None,
    raw_extra: dict | None = None,
) -> dict:
    if seven_day_reset:
        now = dt.datetime.now(dt.timezone.utc)
        reset_7d_dt = dt.datetime.fromisoformat(seven_day_reset.replace("Z", "+00:00"))
        rem_7d_sec = max(0.0, (reset_7d_dt - now).total_seconds())
        rem_hours = rem_7d_sec / 3600.0
        elapsed_hours = max(0.0, min(168.0, 168.0 - rem_hours))
        target_7d_pct = 96.0 * (elapsed_hours / 168.0)
    else:
        # Fenêtre 7j non encore ouverte (0 % consommé -> temps écoulé nul)
        target_7d_pct = 0.0
    delta_7d = seven_day_pct - target_7d_pct

    result = {
        "five_hour": {"utilization": five_hour_pct, "resets_at": five_hour_reset},
        "seven_day": {"utilization": seven_day_pct, "resets_at": seven_day_reset},
        "five_hour_pct": five_hour_pct,
        "five_hour_reset": five_hour_reset,
        "seven_day_pct": seven_day_pct,
        "seven_day_reset": seven_day_reset,
        "target_7d_pct": target_7d_pct,
        "delta_7d": delta_7d,
    }
    if raw_extra:
        for k, v in raw_extra.items():
            if k not in result:
                result[k] = v
    return result


def fetch_agy_claude_quota() -> dict:
    try:
        agy_exe = find_agy()
    except FileNotFoundError as exc:
        return {"error": "no_agy_binary", "message": str(exc)}

    cmd = [agy_exe, "--output-format", "json", "-p", "/usage"]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        return {"error": "timeout", "message": "Timeout (15s) lors de l'appel à `agy.exe -p /usage`"}
    except OSError as exc:
        return {"error": "os_error", "message": f"Erreur d'exécution de `agy.exe`: {exc}"}

    if proc.returncode != 0:
        return {
            "error": "agy_exit_error",
            "status": proc.returncode,
            "message": f"agy.exe returned exit {proc.returncode}: {(proc.stderr or proc.stdout).strip()}",
        }

    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"error": "invalid_json", "message": f"Sortie JSON invalide de `agy.exe -p /usage`: {exc}"}

    groups = payload.get("command", {}).get("data", {}).get("groups", [])
    claude_group = next((g for g in groups if g.get("name") == "Claude and GPT models"), None)
    if not claude_group:
        return {"error": "missing_group", "message": "Groupe 'Claude and GPT models' absent de `agy.exe -p /usage`"}

    buckets = claude_group.get("buckets", [])
    b_5h = next((b for b in buckets if b.get("id") == "3p-5h" or b.get("window") == "5h"), None)
    b_7d = next((b for b in buckets if b.get("id") == "3p-weekly" or b.get("window") == "weekly"), None)
    if not b_5h or not b_7d:
        return {"error": "missing_buckets", "message": "Buckets 3p-5h / 3p-weekly introuvables dans `agy.exe -p /usage`"}

    used_5h = (1.0 - float(b_5h["remaining_fraction"])) * 100.0
    used_7d = (1.0 - float(b_7d["remaining_fraction"])) * 100.0
    reset_5h = str(b_5h["reset_time"]) if b_5h.get("reset_time") else None
    reset_7d = str(b_7d["reset_time"]) if b_7d.get("reset_time") else None
    if reset_7d is None and used_7d > 0.0:
        return {"error": "incomplete_usage", "message": "Champ reset_time absent sur bucket 3p-weekly entamé"}

    return _compute_normalized_quota(used_5h, reset_5h, used_7d, reset_7d)


def _refresh_claude_token(cred_path: Path, data: dict) -> str:
    oauth_data = data.get("claudeAiOauth", {})
    refresh_token = oauth_data.get("refreshToken")
    if not refresh_token:
        raise RuntimeError(
            "Session Claude Code expirée (refreshToken manquant). "
            "Lancer la reconnexion OAuth autonome via MCP Playwright "
            "(BROWSER=claude_oauth_capture_browser.cmd + `claude auth login`, cf. _agents/skills/claude-code/SKILL.md)."
        )
    scopes = oauth_data.get("scopes", [])
    scope_str = " ".join(scopes) if isinstance(scopes, list) else str(scopes)
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": "9d1c250a-e61b-44d9-88ed-5944d1962f5e",
        "scope": scope_str,
    }
    # Note: Axios est le client HTTP de Claude Code ; utiliser 'axios/1.7.9' évite le rate limit 429 WAF de Cloudflare sur 'claude-code/*'
    req = urllib.request.Request(
        "https://platform.claude.com/v1/oauth/token",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "axios/1.7.9",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status == 200:
                res_data = json.loads(resp.read().decode("utf-8"))
                new_access_token = res_data.get("access_token")
                if not new_access_token:
                    raise RuntimeError("Réponse OAuth invalide (access_token manquant dans la réponse de platform.claude.com)")
                oauth_data["accessToken"] = new_access_token
                if "refresh_token" in res_data and res_data["refresh_token"]:
                    oauth_data["refreshToken"] = res_data["refresh_token"]
                if "expires_in" in res_data:
                    oauth_data["expiresAt"] = int(time.time() * 1000) + int(res_data["expires_in"]) * 1000
                data["claudeAiOauth"] = oauth_data
                cred_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
                return new_access_token
    except urllib.error.HTTPError as http_err:
        if http_err.code == 429:
            raise RuntimeError("Endpoint OAuth Anthropic rate-limité (HTTP 429). Réessayer plus tard.") from http_err
        if http_err.code in (400, 401):
            raise RuntimeError(
                "Session Claude Code expirée (refresh token révoqué/invalide). "
                "Lancer la reconnexion OAuth autonome via MCP Playwright "
                "(BROWSER=claude_oauth_capture_browser.cmd + `claude auth login`, cf. _agents/skills/claude-code/SKILL.md)."
            ) from http_err
        raise
    raise RuntimeError("Le rafraîchissement du token OAuth a échoué (réponse inattendue de platform.claude.com)")


def fetch_claude_quota() -> dict:
    cred_path = Path.home() / ".claude" / ".credentials.json"
    if not cred_path.exists():
        return {"error": "no_credentials", "message": f"Identifiants Claude introuvables : {cred_path}"}

    try:
        data = json.loads(cred_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        return {"error": "corrupt_credentials", "message": f"Fichier {cred_path} corrompu ({exc})"}

    oauth_data = data.get("claudeAiOauth", {})
    token = oauth_data.get("accessToken")
    refresh_token = oauth_data.get("refreshToken")
    expires_at = oauth_data.get("expiresAt", 0)
    now_ms = int(time.time() * 1000)

    # Fail-Fast : si token et refresh_token absents / vides -> non connecté
    if not token and not refresh_token:
        return {
            "error": "not_logged_in",
            "message": (
                "Non connecté à Claude Code — lancer la reconnexion OAuth autonome via MCP Playwright "
                "(BROWSER=claude_oauth_capture_browser.cmd + `claude auth login`, cf. _agents/skills/claude-code/SKILL.md)"
            ),
        }

    # Si token expiré ou expire dans moins de 60s, refresh préventif
    if expires_at and now_ms >= (expires_at - 60000):
        try:
            token = _refresh_claude_token(cred_path, data)
        except RuntimeError as refresh_err:
            return {"error": "auth_error", "message": str(refresh_err)}

    if not token:
        return {"error": "not_logged_in", "message": "accessToken manquant dans .credentials.json"}

    def _query(t: str) -> dict:
        url = "https://api.anthropic.com/api/oauth/usage"
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {t}",
                "anthropic-beta": "oauth-2025-04-20",
                "User-Agent": "axios/1.7.9",
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
        raise RuntimeError("Usage API returned unexpected status")

    try:
        raw = _query(token)
    except urllib.error.HTTPError as http_err:
        if http_err.code == 401:
            try:
                refreshed = _refresh_claude_token(cred_path, data)
                raw = _query(refreshed)
            except RuntimeError as refresh_err:
                return {"error": "auth_error", "message": str(refresh_err)}
        elif http_err.code == 429:
            return {"error": "rate_limited", "status": 429, "message": "API usage Claude rate-limitée (HTTP 429)"}
        else:
            return {"error": "http_error", "status": http_err.code, "message": f"HTTP {http_err.code}: {http_err.reason}"}
    except urllib.error.URLError as url_err:
        return {"error": "network_error", "message": str(url_err.reason)}

    fh = raw.get("five_hour") or {}
    sd = raw.get("seven_day") or {}
    # resets_at == None est légitime lorsque la fenêtre n'est pas encore ouverte (utilization == 0).
    if "utilization" not in fh or "utilization" not in sd:
        return {"error": "incomplete_usage", "message": f"Réponse usage Anthropic incomplète : {raw}"}
    sd_util = float(sd["utilization"])
    if not sd.get("resets_at") and sd_util > 0.0:
        return {"error": "incomplete_usage", "message": f"Champ seven_day.resets_at absent sur fenêtre entamée : {raw}"}

    return _compute_normalized_quota(
        float(fh["utilization"]),
        str(fh["resets_at"]) if fh.get("resets_at") else None,
        sd_util,
        str(sd["resets_at"]) if sd.get("resets_at") else None,
        raw_extra=raw,
    )


fetch_quotas = fetch_claude_quota


def fetch_all_quotas() -> dict[str, dict]:
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f_agy = pool.submit(fetch_agy_claude_quota)
        f_claude = pool.submit(fetch_claude_quota)
        return {"agy": f_agy.result(), "claude": f_claude.result()}


def _format_single_pool_quota(prefix: str, quota_data: dict) -> list[str]:
    if not quota_data:
        return [f"QUOTA_{prefix}_ERROR: Données de quota vides"]
    if "error" in quota_data:
        return [f"QUOTA_{prefix}_ERROR: {quota_data.get('message', 'erreur inconnue')}"]

    lines: list[str] = []
    now = dt.datetime.now(dt.timezone.utc)

    if "five_hour_pct" in quota_data:
        util_5h = float(quota_data["five_hour_pct"])
        if quota_data.get("five_hour_reset"):
            reset_5h_dt = dt.datetime.fromisoformat(str(quota_data["five_hour_reset"]).replace("Z", "+00:00"))
            rem_5h_sec = max(0.0, (reset_5h_dt - now).total_seconds())
            rem_5h_h = int(rem_5h_sec // 3600)
            rem_5h_m = int((rem_5h_sec % 3600) // 60)
            reset_5h_local = reset_5h_dt.astimezone().strftime("%Y-%m-%d %H:%M")
            lines.append(f"QUOTA_{prefix}_5H: {util_5h:.1f}% (reset {reset_5h_local}, reste {rem_5h_h}h{rem_5h_m:02d}m)")
        else:
            lines.append(f"QUOTA_{prefix}_5H: {util_5h:.1f}% (fenêtre non ouverte)")

    if "seven_day_pct" in quota_data:
        util_7d = float(quota_data["seven_day_pct"])
        cible_pct = float(quota_data["target_7d_pct"])
        delta = float(quota_data["delta_7d"])
        sign = "+" if delta >= 0 else ""
        if quota_data.get("seven_day_reset"):
            reset_7d_dt = dt.datetime.fromisoformat(str(quota_data["seven_day_reset"]).replace("Z", "+00:00"))
            rem_7d_sec = max(0.0, (reset_7d_dt - now).total_seconds())
            rem_7d_days = int(rem_7d_sec // 86400)
            rem_7d_hours = int((rem_7d_sec % 86400) // 3600)
            reset_7d_local = reset_7d_dt.astimezone().strftime("%Y-%m-%d %H:%M")
            lines.append(
                f"QUOTA_{prefix}_7D: {util_7d:.1f}% (reset {reset_7d_local}, reste {rem_7d_days}j{rem_7d_hours:02d}h | "
                f"cible_96%: {cible_pct:.1f}% | delta: {sign}{delta:.1f}%)"
            )
        else:
            lines.append(
                f"QUOTA_{prefix}_7D: {util_7d:.1f}% (fenêtre non ouverte | "
                f"cible_96%: {cible_pct:.1f}% | delta: {sign}{delta:.1f}%)"
            )

    return lines


def format_quotas(quota_data: dict) -> list[str]:
    if "agy" in quota_data or "claude" in quota_data:
        lines: list[str] = []
        if "agy" in quota_data:
            lines.extend(_format_single_pool_quota("AGY_CLAUDE", quota_data["agy"]))
        if "claude" in quota_data:
            lines.extend(_format_single_pool_quota("CLAUDE_CODE", quota_data["claude"]))
        return lines
    return _format_single_pool_quota("CLAUDE_CODE", quota_data)


def select_backend(requested: str, all_quotas: dict[str, dict]) -> str:
    if requested in ("agy", "claude"):
        return requested

    candidates: list[tuple[float, str]] = []
    fallback_candidates: list[tuple[float, str]] = []
    for name in ("agy", "claude"):
        q = all_quotas.get(name, {})
        if not q or "error" in q:
            continue
        used_5h = float(q["five_hour_pct"])
        used_7d = float(q["seven_day_pct"])
        delta_7d = float(q["delta_7d"])
        if used_5h < 85.0 and used_7d < 96.0:
            candidates.append((delta_7d, name))
        else:
            fallback_candidates.append((delta_7d, name))

    if candidates:
        candidates.sort(key=lambda item: item[0])
        return candidates[0][1]
    if fallback_candidates:
        fallback_candidates.sort(key=lambda item: item[0])
        return fallback_candidates[0][1]

    agy_err = all_quotas.get("agy", {}).get("message", "indisponible")
    cl_err = all_quotas.get("claude", {}).get("message", "indisponible")
    raise RuntimeError(
        f"Aucun backend Claude disponible en mode auto (agy: {agy_err} | claude: {cl_err})"
    )


def resolve_agy_model(model: str, effort: str) -> str:
    m = (model or "opus").strip().lower()
    eff = (effort or "medium").strip().lower()
    if eff in ("high", "xhigh", "max"):
        tier = "high"
    elif eff == "low":
        tier = "low"
    else:
        tier = "medium"

    if m.startswith(("claude-opus-5-5-", "claude-sonnet-5-5-", "gemini-", "gpt-")):
        return m
    if "sonnet" in m:
        return f"claude-sonnet-5-5-{tier}"
    if "opus" in m:
        return f"claude-opus-5-5-{tier}"
    raise ValueError(f"Modèle non reconnu pour le backend agy : {model!r} (attendu 'opus' ou 'sonnet').")


def resolve_claude_code_model(model: str) -> str:
    m = (model or "opus").strip().lower()
    if m.startswith("claude-opus-5-5-"):
        return "opus"
    if m.startswith("claude-sonnet-5-5-"):
        return "sonnet"
    return model or "opus"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt", help="Brief en ligne (court).")
    ap.add_argument("--prompt-file", help="Chemin d'un fichier .md contenant le brief (recommandé).")
    ap.add_argument("--quota-only", action="store_true", help="Affiche uniquement les quotas 5h/7j des deux pools et quitte.")
    ap.add_argument(
        "--backend",
        default="auto",
        choices=["auto", "agy", "claude"],
        help="Backend à utiliser : auto (défaut, choisit le pool au delta 7j le plus faible), agy (Antigravity Claude), claude (Claude Code).",
    )
    ap.add_argument("--cwd", default=os.getcwd(), help="Répertoire de travail de Claude (racine du projet).")
    ap.add_argument("--add-dir", action="append", default=[], help="Répertoire supplémentaire accessible (répétable).")
    ap.add_argument("--resume", help="session_id / conversation_id d'un run précédent pour continuer la même conversation.")
    ap.add_argument(
        "--mode",
        default="bypassPermissions",
        choices=["plan", "default", "acceptEdits", "auto", "dontAsk", "bypassPermissions"],
        help="Mode de permission (défaut bypassPermissions ; `plan` = lecture seule).",
    )
    ap.add_argument(
        "--effort",
        default="medium",
        choices=["low", "medium", "high", "xhigh", "max"],
        help="Niveau d'effort de raisonnement (défaut medium).",
    )
    ap.add_argument("--model", default="opus", help="Ex. opus, sonnet (défaut opus).")
    ap.add_argument("--allowed-tools", default="", help='Ex. "Bash(git *),Bash(python *),WebSearch" (backend claude).')
    ap.add_argument("--artefact", help="Chemin absolu attendu de l'artefact de retour (vérifié après le run).")
    ap.add_argument("--timeout", type=int, default=3600, help="Timeout en secondes (défaut 3600).")
    ap.add_argument("--no-contract", action="store_true", help="Ne pas ajouter le contrat sous-agent au prompt.")
    ap.add_argument("--log-dir", default=str(DEFAULT_LOG_DIR))
    a = ap.parse_args()

    all_quotas = fetch_all_quotas()
    if a.quota_only:
        for ql in format_quotas(all_quotas):
            print(ql)
        if "error" in all_quotas.get("agy", {}) and "error" in all_quotas.get("claude", {}):
            return 1
        return 0

    if not a.prompt and not a.prompt_file:
        ap.error("L'un des arguments --prompt ou --prompt-file est requis (sauf si --quota-only est spécifié).")

    prompt = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else a.prompt
    if a.artefact:
        prompt += f"\n\nÉcris ton artefact de retour exactement ici : {a.artefact}"

    chosen_backend = select_backend(a.backend, all_quotas)
    env = os.environ.copy()

    if chosen_backend == "agy":
        resolved_model = resolve_agy_model(a.model, a.effort)
        agy_prompt = f"{CONTRACT}\n\n{prompt}" if not a.no_contract else prompt
        cmd = [
            find_agy(),
            "--model",
            resolved_model,
            "--effort",
            a.effort or "medium",
            "--output-format",
            "json",
            "--disable-slash-commands",
        ]
        if a.mode == "plan":
            cmd += ["--mode", "plan"]
        elif a.mode == "acceptEdits":
            cmd += ["--mode", "accept-edits"]
        elif a.mode == "bypassPermissions":
            cmd += ["--dangerously-skip-permissions", "--mode", "auto"]
        else:
            cmd += ["--mode", "auto"]
        if a.resume:
            cmd += ["--conversation", a.resume]
        for d in a.add_dir:
            cmd += ["--add-dir", d]
        cmd += ["-p", agy_prompt]
    else:
        resolved_model = resolve_claude_code_model(a.model)
        cmd = [find_claude(), "-p", prompt, "--output-format", "json"]
        if a.mode == "bypassPermissions":
            cmd += ["--dangerously-skip-permissions", "--permission-mode", "bypassPermissions"]
        else:
            cmd += ["--permission-mode", a.mode]
        if a.effort:
            cmd += ["--effort", a.effort]
        if not a.no_contract:
            cmd += ["--append-system-prompt", CONTRACT]
        if a.resume:
            cmd += ["--resume", a.resume]
        if resolved_model:
            cmd += ["--model", resolved_model]
        if a.allowed_tools:
            cmd += ["--allowedTools", a.allowed_tools]
        for d in a.add_dir:
            cmd += ["--add-dir", d]
        git_bash = Path(r"C:\Program Files\Git\bin\bash.exe")
        if git_bash.exists() and "CLAUDE_CODE_GIT_BASH_PATH" not in env:
            env["CLAUDE_CODE_GIT_BASH_PATH"] = str(git_bash)

    try:
        proc = subprocess.run(
            cmd,
            cwd=a.cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=a.timeout,
            stdin=subprocess.DEVNULL,
            env=env,
        )
    except subprocess.TimeoutExpired:
        post_quotas = fetch_all_quotas()
        for ql in format_quotas(post_quotas):
            print(ql)
        print(f"BACKEND: {chosen_backend} ({resolved_model})")
        print(f"STATUS: error (timeout {a.timeout}s)")
        return 124

    post_quotas = fetch_all_quotas()
    quota_lines = format_quotas(post_quotas)

    log_dir = Path(a.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{chosen_backend}_{dt.datetime.now():%Y%m%d_%H%M%S}.json"

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        log_path.write_text(proc.stdout + "\n--- STDERR ---\n" + proc.stderr, encoding="utf-8")
        for ql in quota_lines:
            print(ql)
        print(f"BACKEND: {chosen_backend} ({resolved_model})")
        print(f"STATUS: error (exit {proc.returncode}, sortie non JSON)")
        print(f"LOG: {log_path}")
        print("----- RESULT -----")
        print((proc.stdout or proc.stderr).strip()[:4000])
        return proc.returncode or 1

    log_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    for ql in quota_lines:
        print(ql)
    print(f"BACKEND: {chosen_backend} ({resolved_model})")

    if chosen_backend == "agy":
        is_error = (data.get("status") != "SUCCESS") or proc.returncode != 0
        session_id = data.get("conversation_id") or "?"
        cost_usd = data.get("total_cost_usd", "0.0 (included in Antigravity subscription)")
        result_text = data.get("response", "")
    else:
        is_error = bool(data.get("is_error")) or proc.returncode != 0
        session_id = data.get("session_id") or "?"
        cost_usd = data.get("total_cost_usd", "?")
        result_text = data.get("result", "")

    print(f"SESSION: {session_id}")
    print(f"STATUS: {'error (exit %d)' % proc.returncode if is_error else 'ok'}")
    print(f"COST_USD: {cost_usd}")
    print(f"LOG: {log_path}")
    if a.artefact and Path(a.artefact).exists():
        print(f"ARTEFACT: {a.artefact}")
    print("----- RESULT -----")
    print(result_text)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
