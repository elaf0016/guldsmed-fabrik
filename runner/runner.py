"""Runner til software-fabrikken (Basic B).

n8n kalder runneren over HTTP. Runneren gør kun det, n8n ikke kan:
den laver en branch, starter coding agenten med opgaven, pusher branchen
og husker resultatet (DONE, QUESTION eller STUCK), så n8n kan hente det.

Start:   python runner/runner.py
Fra n8n: http://host.docker.internal:8787

Endpoints:
  GET  /health    -> {"ok": true, "busy": false}
  POST /tasks     -> body {"issue": 8}. Starter agenten i baggrunden og svarer med det samme.
  GET  /results   -> færdige resultater, der ikke er hentet endnu (de fjernes, når de er hentet)

Indstillinger (miljøvariabler):
  RUNNER_TOKEN  n8n skal sende headeren X-Runner-Token med samme værdi.
                Er den ikke sat, læses den fra runner/.runner-token (som ikke er i git).
  REPO_URL      repository'et, agenten arbejder i
  WORK_DIR      runnerens egen kopi af repository'et (ikke din egen arbejdsmappe)
"""

import datetime
import json
import os
import re
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = int(os.environ.get("RUNNER_PORT", "8787"))
TOKEN_FILE = Path(__file__).parent / ".runner-token"
TOKEN = os.environ.get("RUNNER_TOKEN") or (
    TOKEN_FILE.read_text(encoding="utf-8").strip() if TOKEN_FILE.exists() else "")
REPO_URL = os.environ.get("REPO_URL", "https://github.com/elaf0016/guldsmed-fabrik.git")
WORK_DIR = Path(os.environ.get("WORK_DIR", Path.home() / "fabrik-runner" / "guldsmed-fabrik"))
LOG_DIR = Path(__file__).parent / "logs"
TIMEOUT_SECONDS = 30 * 60  # Lasses regel: en opgave må højst køre i 30 minutter

# Agenten må kun læse issues og ændre filer. Den må ikke committe, pushe eller lave PR'er:
# runneren committer selv (kun shop/), og n8n laver pull requesten.
ALLOWED_TOOLS = [
    "Read", "Glob", "Grep", "Edit", "Write",
    "Bash(gh issue view:*)",
    "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)",
    "Bash(ls:*)",
]

PROMPT = """Byg opgaven i GitHub-issue #{issue}. Læs den med: gh issue view {issue} --comments
Din opgave er den NYESTE kommentar, der starter med "🤖 AI-trin". Læs også ejerens kommentarer
(dem uden 🤖). De er en del af opgaven, og ejerens nyeste kommentar vinder.

Regler:
- Du må kun ændre filer i mappen shop/
- Ingen nye biblioteker
- Hvis noget er uklart, så gæt ikke: skriv dit spørgsmål, lav ingen ændringer, og slut med QUESTION
- Tjek dit arbejde mod acceptkriterierne

Når du er færdig:
1. Commit, push eller lav IKKE en pull request. Det gør fabrikken.
2. Skriv en kort opsummering af, hvad du har lavet (den bruges i commit og pull request)
3. Den allersidste linje skal være præcis et af ordene: DONE, QUESTION eller STUCK
"""

lock = threading.Lock()
current = None   # issue-nummeret, der bygges lige nu
results = []     # færdige resultater, der venter på at blive hentet af n8n


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def git(*args):
    return subprocess.run(["git", *args], cwd=WORK_DIR, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def prepare_branch(branch):
    """Sørg for, at runnerens kopi står på branch, bygget oven på den nyeste main."""
    if not (WORK_DIR / ".git").exists():
        WORK_DIR.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", REPO_URL, str(WORK_DIR)], check=True)
    git("fetch", "origin")
    git("reset", "--hard")
    git("clean", "-fd")
    if git("rev-parse", "--verify", f"origin/{branch}").returncode == 0:
        # Opgaven er sendt tilbage: fortsæt på den eksisterende branch
        git("checkout", "-B", branch, f"origin/{branch}")
    else:
        git("checkout", "-B", branch, "origin/main")


def find_status(output):
    """Agenten slutter med DONE, QUESTION eller STUCK. Alt andet tæller som STUCK."""
    for line in reversed(output.strip().splitlines()):
        word = line.strip().strip("*").upper()
        if word in ("DONE", "QUESTION", "STUCK"):
            return word
        if line.strip():
            break
    return "STUCK"


def run_task(issue):
    global current
    branch = f"issue-{issue}"
    started = datetime.datetime.now()
    result = {"issue": issue, "branch": branch, "started": now()}
    log_lines = []
    try:
        prepare_branch(branch)
        before = git("rev-parse", "HEAD").stdout.strip()
        claude = shutil.which("claude") or "claude"
        try:
            proc = subprocess.run(
                [claude, "-p", PROMPT.format(issue=issue), "--allowedTools", *ALLOWED_TOOLS],
                cwd=WORK_DIR, capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=TIMEOUT_SECONDS)
            output = proc.stdout + proc.stderr
            status = find_status(proc.stdout) if proc.returncode == 0 else "STUCK"
        except subprocess.TimeoutExpired as e:
            output = (e.stdout or "") if isinstance(e.stdout, str) else ""
            output += "\n[runner] Stoppet efter 30 minutter."
            status = "STUCK"
        log_lines.append(output)

        # Runneren tjekker selv, hvilke filer agenten har ændret. Alt uden for shop/ stoppes,
        # så agenten aldrig kan ændre fabrikken (workflows, prompt, runner) via en pull request.
        changed = [line[3:].strip('"') for line in
                   git("status", "--porcelain", "--untracked-files=all").stdout.splitlines()]
        result["files"] = changed
        outside = [f for f in changed if not f.startswith("shop/")]
        if status == "DONE" and outside:
            status = "STUCK"
            output += "\n[runner] Ændringer uden for shop/ er ikke tilladt: " + ", ".join(outside)

        # Runneren committer selv, og kun shop/
        if status == "DONE":
            git("add", "--", "shop/")
            first_line = next((l.strip("#* ") for l in proc.stdout.splitlines() if l.strip()), "")
            git("commit", "-m", f"Issue #{issue}: {first_line[:70]}", "-m", proc.stdout.strip()[-3000:])
        result["commits"] = int(git("rev-list", "--count", f"{before}..HEAD").stdout.strip() or "0")

        # Stol ikke blindt på agenten: DONE uden ændringer er ikke færdigt
        if status == "DONE" and result["commits"] == 0:
            status = "STUCK"
            output += "\n[runner] Agenten skrev DONE, men ændrede ingen filer i shop/."

        if status == "DONE":
            push = git("push", "-u", "origin", branch)
            log_lines.append(push.stdout + push.stderr)
            if push.returncode != 0:
                status = "STUCK"
                output += "\n[runner] git push fejlede."

        result["status"] = status
        result["summary"] = output.strip()[-3000:]
    except Exception as e:  # runneren må aldrig gå ned på grund af én opgave
        result["status"] = "STUCK"
        result["summary"] = f"[runner] Fejl: {e}"
        log_lines.append(repr(e))
    finally:
        result["finished"] = now()
        result["seconds"] = int((datetime.datetime.now() - started).total_seconds())
        LOG_DIR.mkdir(exist_ok=True)
        log_file = LOG_DIR / f"{branch}-{started:%Y%m%d-%H%M%S}.log"
        log_file.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n\n"
                            + "\n".join(log_lines), encoding="utf-8")
        result["log"] = log_file.name
        with lock:
            results.append(result)
            current = None
        print(f"[{now()}] {branch}: {result['status']} ({result['seconds']} s)")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        if TOKEN and self.headers.get("X-Runner-Token") != TOKEN:
            self.send(401, {"error": "forkert eller manglende X-Runner-Token"})
            return False
        return True

    def do_GET(self):
        if not self.authorized():
            return
        if self.path == "/health":
            self.send(200, {"ok": True, "busy": current is not None, "issue": current})
        elif self.path == "/results":
            with lock:
                done = list(results)
                results.clear()
            self.send(200, done)
        else:
            self.send(404, {"error": "ukendt sti"})

    def do_POST(self):
        global current
        if not self.authorized():
            return
        if self.path != "/tasks":
            self.send(404, {"error": "ukendt sti"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            issue = int(json.loads(self.rfile.read(length) or b"{}")["issue"])
        except (ValueError, KeyError, TypeError):
            self.send(400, {"error": 'body skal være {"issue": <nummer>}'})
            return
        with lock:
            if current is not None:
                # Kun én opgave ad gangen
                self.send(409, {"error": f"bygger allerede issue #{current}"})
                return
            current = issue
        threading.Thread(target=run_task, args=(issue,), daemon=True).start()
        self.send(202, {"ok": True, "issue": issue, "branch": f"issue-{issue}"})

    def log_message(self, fmt, *args):
        print(f"[{now()}] {self.address_string()} {fmt % args}")


if __name__ == "__main__":
    print(f"Runner lytter på http://127.0.0.1:{PORT} (arbejdsmappe: {WORK_DIR})")
    if not TOKEN:
        print("Advarsel: RUNNER_TOKEN er ikke sat, så alle på din maskine kan starte opgaver.")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
