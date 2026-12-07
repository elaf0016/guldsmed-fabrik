"""Den lukkede kasse, coding agenten kører i.

  agent-container ── lukket netværk (fabrik-lukket) ── proxy-container ── kun api.anthropic.com

Agenten får kun mappen shop/ med ind. Den kan ikke se resten af maskinen, GitHub-adgangen,
runnerens token eller .git, og den kan ikke nå andet end AI-modellen.
"""

import os
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
IMAGE = "fabrik-agent:1"
NETWORK = "fabrik-lukket"
PROXY = "fabrik-proxy"
AGENT = "fabrik-agent"
CLAUDE_TOKEN_FILE = HERE / ".claude-token"

# Fælles låse for begge containere
LOCKED = ["--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "256"]


def docker(*args, check=True, timeout=120):
    result = subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=timeout)
    if check and result.returncode != 0:
        raise RuntimeError(f"docker {args[0]} fejlede: {result.stderr.strip()[-600:]}")
    return result


def claude_token():
    """Agentens login. Laves med: claude setup-token"""
    token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or (
        CLAUDE_TOKEN_FILE.read_text(encoding="utf-8-sig").strip() if CLAUDE_TOKEN_FILE.exists() else "")
    if not token:
        raise RuntimeError("Agenten mangler et login. Kør 'claude setup-token', og gem nøglen i "
                           f"{CLAUDE_TOKEN_FILE}")
    return token


def prepare():
    """Byg imaget, og start det lukkede netværk og proxyen. Kaldes, når runneren starter."""
    docker("build", "-t", IMAGE, str(HERE / "container"), timeout=900)
    stop_agent()  # en agent, der overlevede et nedbrud
    docker("rm", "-f", PROXY, check=False)
    if docker("network", "inspect", NETWORK, check=False).returncode != 0:
        docker("network", "create", "--internal", NETWORK)
    if docker("network", "inspect", NETWORK, "--format", "{{.Internal}}").stdout.strip() != "true":
        raise RuntimeError(f"Netværket {NETWORK} er ikke lukket. Slet det med: docker network rm {NETWORK}")
    docker("create", "--name", PROXY, "--restart", "unless-stopped", "--memory", "128m", *LOCKED,
           IMAGE, "node", "/opt/proxy.js")
    docker("network", "connect", NETWORK, PROXY)
    docker("start", PROXY)


def command(shop, *inside):
    """docker-kommandoen, der kører inside i agentens container. Login gives videre som miljøvariabel,
    så det ikke står i kommandolinjen."""
    return ["docker", "run", "--rm", "-i", "--name", AGENT, "--network", NETWORK, *LOCKED,
            "--memory", "2g", "--tmpfs", "/tmp:mode=1777", "--tmpfs", "/home/node:uid=1000,gid=1000",
            "-e", "CLAUDE_CODE_OAUTH_TOKEN", "-e", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1",
            "-e", f"HTTPS_PROXY=http://{PROXY}:3128",
            "-v", f"{Path(shop).resolve()}:/work/shop", IMAGE, *inside]


def stop_agent():
    docker("rm", "-f", AGENT, check=False)


def unsafe_paths(shop):
    """Git kører på maskinen bagefter, så et skjult .git eller et link ud af shop/ må ikke komme med."""
    found = []
    for folder, dirs, files in os.walk(shop):
        for name in dirs + files:
            path = Path(folder) / name
            if name.lower() in (".git", ".gitattributes", ".gitmodules") or path.is_symlink() or path.is_junction():
                found.append(path.relative_to(shop).as_posix())
    return found
