"""Windows Google Chrome + vercel-labs/agent-browser (--auto-connect) helper.

Resolves real Chrome profiles from Chrome's ``Local State`` file, verifies
``agent-browser`` CLI availability and Chrome remote debugging
(``chrome://inspect/#remote-debugging`` -> ``DevToolsActivePort``), and opens
target URLs inside the exact Chrome profile directory (e.g. ``Profile 4`` for
``Taiwan Chinese Lab``) so ``agent-browser --auto-connect`` attaches to the
authenticated BrowserContext without touching other open Chrome profiles.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

CHROME_CANDIDATE_PATHS = (
    Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    / "Google"
    / "Chrome"
    / "Application"
    / "chrome.exe",
    Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
    / "Google"
    / "Chrome"
    / "Application"
    / "chrome.exe",
    Path(os.environ.get("LOCALAPPDATA", ""))
    / "Google"
    / "Chrome"
    / "Application"
    / "chrome.exe",
)

REMOTE_DEBUGGING_URL = "chrome://inspect/#remote-debugging"


def get_chrome_user_data_dir() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / "Google" / "Chrome" / "User Data"
    return Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data"


def find_chrome_executable() -> Optional[Path]:
    for candidate in CHROME_CANDIDATE_PATHS:
        if candidate and candidate.is_file():
            return candidate
    found = shutil.which("chrome") or shutil.which("chrome.exe")
    return Path(found) if found else None


def check_agent_browser_cli() -> Dict[str, Any]:
    exe = shutil.which("agent-browser") or shutil.which("agent-browser.cmd")
    if not exe:
        return {
            "installed": False,
            "executable": "",
            "version": "",
            "install_hint": "npm install -g agent-browser",
        }
    try:
        proc = subprocess.run(
            [exe, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        ver = (proc.stdout or proc.stderr or "").strip()
        return {
            "installed": proc.returncode == 0,
            "executable": exe,
            "version": ver,
        }
    except Exception as exc:
        return {
            "installed": False,
            "executable": exe,
            "version": "",
            "error": str(exc),
        }


def list_chrome_profiles(user_data_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    udd = user_data_dir or get_chrome_user_data_dir()
    local_state = udd / "Local State"
    if not local_state.is_file():
        return []
    try:
        data = json.loads(local_state.read_text(encoding="utf-8"))
    except Exception:
        return []
    info_cache = data.get("profile", {}).get("info_cache", {})
    if not isinstance(info_cache, dict):
        return []

    profiles: List[Dict[str, Any]] = []
    for directory, meta in sorted(info_cache.items(), key=lambda kv: kv[0].lower()):
        if not isinstance(meta, dict):
            continue
        profiles.append(
            {
                "directory": directory,
                "name": str(meta.get("name") or ""),
                "gaia_name": str(meta.get("gaia_name") or ""),
                "shortcut_name": str(meta.get("shortcut_name") or ""),
                "is_ephemeral": bool(meta.get("is_ephemeral", False)),
            }
        )
    return profiles


def resolve_chrome_profile(
    profile_directory: str = "",
    profile_name: str = "",
    gaia_name: str = "",
    user_data_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Match a configured channel Chrome profile against Chrome's Local State.

    Matches by ``gaia_name`` first if directory is absent or moved, or validates
    ``profile_directory`` directly when present.
    """
    profiles = list_chrome_profiles(user_data_dir)
    dir_q = profile_directory.strip().lower()
    name_q = profile_name.strip().lower()
    gaia_q = gaia_name.strip().lower()

    # 1. Exact directory match (and sanity-check gaia/name if supplied)
    if dir_q:
        for p in profiles:
            if p["directory"].lower() == dir_q:
                # If gaia_name was also provided and mismatches (e.g. different PC),
                # check whether another profile actually matches gaia_name.
                if gaia_q and p["gaia_name"].strip().lower() != gaia_q:
                    for alt in profiles:
                        if alt["gaia_name"].strip().lower() == gaia_q:
                            return {"found": True, "matched_by": "gaia_name", "profile": alt}
                return {"found": True, "matched_by": "directory", "profile": p}

    # 2. Match by gaia_name (e.g., "Taiwan Chinese Lab")
    if gaia_q:
        for p in profiles:
            if p["gaia_name"].strip().lower() == gaia_q:
                return {"found": True, "matched_by": "gaia_name", "profile": p}

    # 3. Match by profile name or shortcut name (e.g., "Henry 1")
    if name_q:
        for p in profiles:
            if (
                p["name"].strip().lower() == name_q
                or p["shortcut_name"].strip().lower() == name_q
            ):
                return {"found": True, "matched_by": "profile_name", "profile": p}

    # 4. Partial substring fallback across gaia_name / shortcut_name / name
    for q in (gaia_q, name_q):
        if not q:
            continue
        hits = [
            p
            for p in profiles
            if q in p["gaia_name"].lower()
            or q in p["shortcut_name"].lower()
            or q in p["name"].lower()
        ]
        if len(hits) == 1:
            return {"found": True, "matched_by": "substring", "profile": hits[0]}

    return {
        "found": False,
        "requested": {
            "profile_directory": profile_directory,
            "profile_name": profile_name,
            "gaia_name": gaia_name,
        },
        "available_profiles": profiles,
    }


def is_chrome_running() -> bool:
    if os.name == "nt":
        proc = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq chrome.exe", "/NH"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return "chrome.exe" in (proc.stdout or "").lower()
    proc = subprocess.run(
        ["pgrep", "-x", "chrome"],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    return proc.returncode == 0


def read_devtools_active_port(user_data_dir: Optional[Path] = None) -> Dict[str, Any]:
    udd = user_data_dir or get_chrome_user_data_dir()
    port_file = udd / "DevToolsActivePort"
    if not port_file.is_file():
        return {
            "enabled": False,
            "file": str(port_file),
            "port": None,
            "ws_path": "",
            "ws_url": "",
        }
    try:
        lines = [ln.strip() for ln in port_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        port = int(lines[0]) if lines else None
        ws_path = lines[1] if len(lines) >= 2 else ""
        ws_url = f"ws://127.0.0.1:{port}{ws_path}" if (port and ws_path) else ""
        return {
            "enabled": bool(port),
            "file": str(port_file),
            "port": port,
            "ws_path": ws_path,
            "ws_url": ws_url,
        }
    except Exception as exc:
        return {
            "enabled": False,
            "file": str(port_file),
            "port": None,
            "ws_path": "",
            "ws_url": "",
            "error": str(exc),
        }


def open_url_in_chrome_profile(
    profile_directory: str,
    url: str,
    chrome_exe: Optional[Path] = None,
    wait_sec: float = 2.0,
) -> Dict[str, Any]:
    """Launch/route a URL into the specified real Chrome profile window.

    When Chrome is already running, Windows Chrome forwards the launch arguments
    to the existing process and opens ``url`` as a new tab inside the target
    profile's BrowserContext (keeping all cookies & logged-in sessions intact).
    """
    exe = chrome_exe or find_chrome_executable()
    if not exe or not exe.is_file():
        raise FileNotFoundError("Google Chrome executable (chrome.exe) not found.")

    cmd = [str(exe), f"--profile-directory={profile_directory}", url]
    creationflags = 0
    if os.name == "nt":
        creationflags = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        )
    subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    if wait_sec > 0:
        time.sleep(wait_sec)
    return {
        "launched": True,
        "chrome_exe": str(exe),
        "profile_directory": profile_directory,
        "url": url,
    }


def inspect_browser_readiness(
    profile_directory: str = "",
    profile_name: str = "",
    gaia_name: str = "",
    session_name: str = "tcl-publish",
) -> Dict[str, Any]:
    """Return full diagnostic status for Chrome + agent-browser (--auto-connect)."""
    cli = check_agent_browser_cli()
    chrome_exe = find_chrome_executable()
    running = is_chrome_running()
    devtools = read_devtools_active_port()
    prof = resolve_chrome_profile(
        profile_directory=profile_directory,
        profile_name=profile_name,
        gaia_name=gaia_name,
    )

    ready = bool(
        cli.get("installed")
        and chrome_exe
        and running
        and devtools.get("enabled")
        and prof.get("found")
    )

    issues: List[str] = []
    if not cli.get("installed"):
        issues.append("Chưa cài agent-browser CLI. Chạy: npm install -g agent-browser")
    if not chrome_exe:
        issues.append("Không tìm thấy Google Chrome (chrome.exe) trên máy.")
    if not prof.get("found"):
        issues.append(
            f"Không tìm thấy Chrome profile khớp ({gaia_name or profile_name or profile_directory})."
        )
    if not running:
        issues.append(
            "Chrome chưa mở. Hãy mở Chrome bằng profile của kênh (hoặc chạy lệnh open-profile-tab)."
        )
    if not devtools.get("enabled"):
        issues.append(
            "Chưa bật Remote Debugging trong Chrome (DevToolsActivePort chưa tồn tại). "
            f"Mở {REMOTE_DEBUGGING_URL} trong Chrome thật và bật 'Allow remote debugging for this browser instance' (chỉ cần bật 1 lần)."
        )

    resolved_dir = prof["profile"]["directory"] if prof.get("found") else profile_directory
    return {
        "ready": ready,
        "status": "READY" if ready else ("REMOTE_DEBUGGING_DISABLED" if not devtools.get("enabled") else "NOT_READY"),
        "connection_mode": "auto-connect",
        "session_name": session_name,
        "agent_browser": cli,
        "chrome_exe": str(chrome_exe) if chrome_exe else "",
        "chrome_running": running,
        "devtools_active_port": devtools,
        "profile_resolution": prof,
        "resolved_profile_directory": resolved_dir,
        "issues": issues,
        "example_commands": {
            "keep_session": f"python d:\\video-ai\\shared\\channel_manager.py keep-session --channel <channel>",
            "list_tabs": f"agent-browser --session {session_name} --auto-connect tab",
            "switch_tab": f"agent-browser --session {session_name} --auto-connect tab <tab_id>",
            "snapshot": f"agent-browser --session {session_name} --auto-connect snapshot -i",
            "close_session_only": f"agent-browser --session {session_name} close",
        },
    }


def keep_agent_browser_session(session_name: str, timeout_sec: int = 45) -> int:
    """Attach an agent-browser daemon via --auto-connect and hold the process tree alive.

    Run this inside a background daemon task (e.g. IsDaemon=true) on Windows so
    the agent-browser daemon persists across subsequent CLI calls without
    re-triggering Chrome's per-connection remote-debugging approval dialog.
    """
    exe = shutil.which("agent-browser") or shutil.which("agent-browser.cmd")
    if not exe:
        print(
            json.dumps(
                {
                    "session_name": session_name,
                    "connected": False,
                    "error": "agent-browser CLI not found on PATH.",
                },
                ensure_ascii=False,
                indent=2,
            ),
            flush=True,
        )
        return 1

    proc = subprocess.run(
        [exe, "--session", session_name, "--auto-connect", "tab"],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    payload = {
        "session_name": session_name,
        "connected": proc.returncode == 0,
        "returncode": proc.returncode,
        "tabs_output": (proc.stdout or "").strip(),
        "stderr": (proc.stderr or "").strip(),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2), flush=True)
    if proc.returncode != 0:
        return proc.returncode

    stop_event = threading.Event()

    def _handle_stop(_signum: int, _frame: Any) -> None:
        stop_event.set()

    for sig_name in ("SIGINT", "SIGTERM"):
        sig = getattr(signal, sig_name, None)
        if sig is not None:
            try:
                signal.signal(sig, _handle_stop)
            except Exception:
                pass

    print(
        f"KEEP_SESSION_READY: agent-browser daemon '{session_name}' is active. "
        "Keep this daemon task running until all uploads finish.",
        flush=True,
    )
    try:
        while not stop_event.is_set():
            stop_event.wait(timeout=1.0)
    except KeyboardInterrupt:
        pass
    return 0
