"""Runner til software-fabrikken (Basic B + runnerens egne tjek + agenten i en container).

n8n kalder runneren over HTTP. Runneren gør kun det, n8n ikke kan:
den laver en branch, starter coding agenten med opgaven, tjekker arbejdet,
pusher branchen og husker resultatet (DONE, QUESTION eller STUCK).

Start:   python runner/runner.py   (Docker skal køre)
Fra n8n: http://host.docker.internal:8787

Endpoints:
  GET  /health    -> {"ok": true, "busy": false}
  POST /tasks     -> body {"issue": 8}. Starter agenten i baggrunden og svarer med det samme.
  GET  /results   -> færdige resultater, der ikke er hentet endnu (de fjernes, når de er sendt)

Indstillinger (miljøvariabler):
  RUNNER_TOKEN    n8n skal sende headeren X-Runner-Token med samme værdi.
                  Er den ikke sat, læses den fra runner/.runner-token (som ikke er i git).
  CLAUDE_CODE_OAUTH_TOKEN  agentens login. Er den ikke sat, læses den fra runner/.claude-token.
  REPO            repository'et, fx elaf0016/guldsmed-fabrik
  OWNER           den eneste GitHub-bruger, fabrikken tager imod opgaver og svar fra
  WORK_DIR        runnerens egen kopi af repository'et (ikke din egen arbejdsmappe)
  TIMEOUT_SECONDS hvor længe agenten må arbejde (standard 1800 = 30 minutter)
"""

import datetime
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import sandbox

HERE = Path(__file__).parent
PORT = int(os.environ.get("RUNNER_PORT", "8787"))
TOKEN_FILE = HERE / ".runner-token"
TOKEN = os.environ.get("RUNNER_TOKEN") or (
    TOKEN_FILE.read_text(encoding="utf-8").strip() if TOKEN_FILE.exists() else "")
REPO = os.environ.get("REPO", "elaf0016/guldsmed-fabrik")
OWNER = os.environ.get("OWNER", "elaf0016")
WORK_DIR = Path(os.environ.get("WORK_DIR", Path.home() / "fabrik-runner" / "guldsmed-fabrik"))
LOG_DIR = HERE / "logs"
STATE_FILE = Path(os.environ.get("STATE_FILE", HERE / ".runner-state.json"))
TIMEOUT_SECONDS = int(os.environ.get("TIMEOUT_SECONDS", 30 * 60))
TEST_TIMEOUT_SECONDS = 120
TEST_IMAGE = os.environ.get("TEST_IMAGE", "n8nio/n8n:latest")  # har Node, og er her allerede

FACTORY_MARK = "🤖"
SPEC_MARK = "🤖 **AI-trin**"

# To lag: containeren (sandbox.py) bestemmer, hvad agenten KAN nå. --restricted fjerner desuden
# shell og internetopslag, så den kun har filværktøjer. Den kan ikke committe, pushe eller lave PR'er.
AGENT_TOOLS = ["Read", "Glob", "Grep", "Edit", "Write"]
AGENT_FLAGS = ["--restricted", "--strict-mcp-config", "--no-session-persistence",
               "--tools", ",".join(AGENT_TOOLS), "--allowedTools", ",".join(AGENT_TOOLS)]

PROMPT = """Byg opgaven nedenfor. Den er GitHub-issue #{issue}: {title}

=== OPGAVEN ===
{spec}

=== EJERENS KOMMENTARER (ældste først, den nyeste vinder) ===
{answers}

=== REGLER ===
- Du må kun ændre filer i mappen shop/
- Ingen nye biblioteker
- Hvis noget er uklart, så gæt ikke: skriv dit spørgsmål, lav ingen ændringer, og slut med QUESTION
- Skriv tests i shop/tests/ (filnavn slutter på .test.js, brug node:test og node:assert),
  når opgaven kan testes. Ændr eller slet ikke eksisterende tests, medmindre opgaven kræver det.
- Du kan ikke køre kode. Fabrikken kører selv alle tests bagefter.
- Tjek dit arbejde mod acceptkriterierne

=== NÅR DU ER FÆRDIG ===
1. Fabrikken committer, pusher og laver pull requesten. Det skal du ikke.
2. Skriv en kort opsummering af, hvad du har lavet (den bruges i commit og pull request)
3. Den allersidste linje skal være præcis et af ordene: DONE, QUESTION eller STUCK
"""


class TaskError(Exception):
    """Opgaven kan ikke bygges. Teksten vises på issue'et."""


lock = threading.Lock()
current = None   # issue-nummeret, der bygges lige nu
results = []     # færdige resultater, der venter på at blive hentet af n8n


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


# ------------------------------------------------------------------ tilstand på disk

def save_state():
    """Kaldes med låsen. Gemmes på disk, så et nedbrud ikke efterlader en opgave i Building."""
    temp = STATE_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps({"current": current, "results": results}, ensure_ascii=False),
                    encoding="utf-8")
    temp.replace(STATE_FILE)


def load_state():
    """Ved start: en opgave, der var i gang, da runneren stoppede, bliver til STUCK."""
    if not STATE_FILE.exists():
        return
    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    results.extend(state["results"])
    if state["current"] is not None:
        issue = state["current"]
        results.append({"issue": issue, "branch": f"issue-{issue}", "status": "STUCK", "seconds": 0,
                        "commits": 0, "files": [], "flagged": [], "tests": "ikke kørt",
                        "summary": "[runner] Runneren blev stoppet, mens opgaven blev bygget."})
    with lock:
        save_state()


# ------------------------------------------------------------------ kommandoer

def run(args, cwd=None, timeout=300):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def git(*args, check=True):
    result = run(["git", "-c", "core.quotePath=false", *args], cwd=WORK_DIR)
    if check and result.returncode != 0:
        raise TaskError(f"git {args[0]} fejlede: {result.stderr.strip()[-500:]}")
    return result


def kill_tree(proc):
    """Stop agenten og alle de processer, den har startet."""
    if sys.platform == "win32":
        run(["taskkill", "/PID", str(proc.pid), "/T", "/F"])
    else:
        proc.kill()


def run_agent(command, prompt, timeout, env=None):
    """Returnerer (output, exit-kode). Exit-koden er None, hvis tiden løb ud."""
    proc = subprocess.Popen(command, cwd=WORK_DIR, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        output, _ = proc.communicate(prompt, timeout=timeout)
        return output, proc.returncode
    except subprocess.TimeoutExpired:
        sandbox.stop_agent()  # containeren kører videre, hvis kun docker-kommandoen stoppes
        kill_tree(proc)
        output, _ = proc.communicate()
        return output, None


# ------------------------------------------------------------------ opgaven

def gh_json(path):
    result = run(["gh", "api", "--paginate", "--slurp", path])
    if result.returncode != 0:
        raise TaskError(f"Kunne ikke læse fra GitHub: {result.stderr.strip()[-500:]}")
    return json.loads(result.stdout)


def build_prompt(issue, data, comments):
    """Repository'et er offentligt, så alle kan kommentere. Kun ejerens konto tæller
    (fabrikken skriver med samme konto og starter altid med 🤖)."""
    if data["user"]["login"] != OWNER:
        raise TaskError(f"Issue #{issue} er ikke skrevet af {OWNER}, så det bliver ikke bygget.")
    trusted = [c["body"] for c in comments if c["user"]["login"] == OWNER]
    specs = [body for body in trusted if body.startswith(SPEC_MARK)]
    if not specs:
        raise TaskError("Der er ingen opgave fra AI-trinnet på issue'et.")
    answers = [body for body in trusted if not body.startswith(FACTORY_MARK)]
    return PROMPT.format(issue=issue, title=data["title"], spec=specs[-1],
                         answers="\n\n---\n\n".join(answers) or "(ingen)")


def fetch_prompt(issue):
    data = gh_json(f"repos/{REPO}/issues/{issue}")[0]
    pages = gh_json(f"repos/{REPO}/issues/{issue}/comments?per_page=100")
    return build_prompt(issue, data, [c for page in pages for c in page])


def prepare_branch(branch):
    """Sørg for, at runnerens kopi står på branch, bygget oven på den nyeste main."""
    if not (WORK_DIR / ".git").exists():
        WORK_DIR.parent.mkdir(parents=True, exist_ok=True)
        clone = run(["git", "clone", f"https://github.com/{REPO}.git", str(WORK_DIR)])
        if clone.returncode != 0:
            raise TaskError(f"git clone fejlede: {clone.stderr.strip()[-500:]}")
    git("fetch", "--prune", "origin")
    git("reset", "--hard")
    git("clean", "-fd")
    if git("rev-parse", "--verify", f"origin/{branch}", check=False).returncode == 0:
        # Opgaven er sendt tilbage: fortsæt på den eksisterende branch
        git("checkout", "-B", branch, f"origin/{branch}")
        if git("merge", "--no-edit", "origin/main", check=False).returncode != 0:
            git("merge", "--abort", check=False)
            raise TaskError(f"{branch} har konflikter med main. Løs dem i hånden.")
    else:
        git("checkout", "--no-track", "-B", branch, "origin/main")


# ------------------------------------------------------------------ runnerens egne tjek

def find_status(output):
    """Agenten slutter med DONE, QUESTION eller STUCK. Alt andet tæller som STUCK."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    word = lines[-1].strip("*`. ").upper() if lines else ""
    return word if word in ("DONE", "QUESTION", "STUCK") else "STUCK"


def outside_shop(files):
    return [f for f in files if not f.startswith("shop/")]


def changed_existing_tests(name_status):
    """Tests, der fandtes i forvejen og er ændret, omdøbt eller slettet (ikke nye tests)."""
    flagged = []
    for line in name_status.splitlines():
        kind, *paths = line.split("\t")
        if kind != "A" and paths and paths[0].startswith(("shop/tests/", ".github/")):
            flagged.append(paths[0])
    return flagged


def run_tests():
    """Kør testene i en container uden netværk og med skrivebeskyttet kode.
    Agentens kode kører altså aldrig direkte på maskinen. Returnerer (bestået, output)."""
    if not list((WORK_DIR / "shop" / "tests").glob("*.test.js")):
        return False, "Der er ingen tests i shop/tests/."
    name = f"fabrik-test-{os.getpid()}"
    try:
        result = run(["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only",
                      "--cap-drop", "ALL", "--memory", "512m", "--pids-limit", "128",
                      "-v", f"{WORK_DIR / 'shop'}:/shop:ro", "-w", "/shop", "--entrypoint", "sh",
                      TEST_IMAGE, "-c", "node --test --test-reporter=spec tests/*.test.js"],
                     timeout=TEST_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        run(["docker", "kill", name])
        return False, f"Testene blev stoppet efter {TEST_TIMEOUT_SECONDS} sekunder."
    return result.returncode == 0, (result.stdout + result.stderr).strip()


def build(issue, result, log):
    """Byg opgaven. Udfylder result og kaster TaskError, hvis den går i stå."""
    branch = result["branch"]
    prompt = fetch_prompt(issue)
    prepare_branch(branch)

    shop = WORK_DIR / "shop"
    output, code = run_agent(sandbox.command(shop, "claude", "-p", *AGENT_FLAGS), prompt, TIMEOUT_SECONDS,
                             env={**os.environ, "CLAUDE_CODE_OAUTH_TOKEN": sandbox.claude_token()})
    log.append(output)
    result["summary"] = output.strip()[-3000:]
    if code is None:
        raise TaskError(f"Agenten blev stoppet efter {TIMEOUT_SECONDS} sekunder.")
    if code != 0:
        raise TaskError(f"Agenten stoppede med fejlkode {code}.")
    status = find_status(output)
    if status == "STUCK":
        raise TaskError("Agenten meldte STUCK eller sluttede uden DONE/QUESTION.")
    if status == "QUESTION":
        return "QUESTION"

    # Stol ikke på agenten, når den siger DONE: tjek ændringerne og kør testene selv
    if sandbox.unsafe_paths(shop):
        raise TaskError("Ikke tilladt i shop/: " + ", ".join(sandbox.unsafe_paths(shop)))
    git("add", "--all")
    result["files"] = git("diff", "--cached", "--no-renames", "--name-only").stdout.splitlines()
    if not result["files"]:
        raise TaskError("Agenten skrev DONE, men ændrede ingen filer.")
    if outside_shop(result["files"]):
        raise TaskError("Ændringer uden for shop/ er ikke tilladt: "
                        + ", ".join(outside_shop(result["files"])))

    passed, test_output = run_tests()
    log.append(test_output)
    result["tests"] = test_output[-2500:]
    if not passed:
        raise TaskError("Testene fejlede, da runneren kørte dem:\n" + test_output[-1500:])

    git("commit", "-m", f"Issue #{issue}: {result['title'][:60]}", "-m", output.strip()[-3000:])
    result["commits"] = 1
    result["flagged"] = changed_existing_tests(
        git("diff", "--no-renames", "--name-status", "origin/main...HEAD").stdout)
    git("push", "-u", "origin", branch)
    return "DONE"


def run_task(issue):
    global current
    started = datetime.datetime.now()
    result = {"issue": issue, "branch": f"issue-{issue}", "status": "STUCK", "started": now(),
              "title": "", "commits": 0, "files": [], "flagged": [], "tests": "ikke kørt", "summary": ""}
    log = []
    try:
        result["title"] = gh_json(f"repos/{REPO}/issues/{issue}")[0]["title"]
        result["status"] = build(issue, result, log)
    except Exception as e:  # runneren må aldrig gå ned på grund af én opgave
        result["summary"] = f"{result['summary']}\n\n[runner] {e}".strip()
        log.append(repr(e))
    result["finished"] = now()
    result["seconds"] = int((datetime.datetime.now() - started).total_seconds())
    with lock:
        results.append(result)
        current = None
        save_state()
    LOG_DIR.mkdir(exist_ok=True)
    log_file = LOG_DIR / f"{result['branch']}-{started:%Y%m%d-%H%M%S}.log"
    log_file.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n\n" + "\n".join(log),
                        encoding="utf-8")
    print(f"[{now()}] {result['branch']}: {result['status']} ({result['seconds']} s)", flush=True)


# ------------------------------------------------------------------ HTTP

class Handler(BaseHTTPRequestHandler):
    def send(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        if self.headers.get("X-Runner-Token") != TOKEN:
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
                self.send(200, results)
                results.clear()  # først når svaret er sendt
                save_state()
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
            # Kun én opgave ad gangen, og n8n skal have hentet det forrige resultat først
            busy = current if current is not None else (results[0]["issue"] if results else None)
            if busy is None:
                current = issue
                save_state()
        if busy is not None:
            self.send(409, {"error": f"er ikke færdig med issue #{busy}"})
            return
        threading.Thread(target=run_task, args=(issue,), daemon=True).start()
        self.send(202, {"ok": True, "issue": issue, "branch": f"issue-{issue}"})

    def log_message(self, fmt, *args):
        print(f"[{now()}] {self.address_string()} {fmt % args}", flush=True)


if __name__ == "__main__":
    if not TOKEN:
        sys.exit("Mangler RUNNER_TOKEN eller runner/.runner-token. Runneren starter ikke uden.")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    try:
        sandbox.claude_token()
        print("Gør agentens container klar (første gang tager det et par minutter) ...", flush=True)
        sandbox.prepare()
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:
        sys.exit(f"Runneren starter ikke uden agentens container: {e}")
    load_state()
    print(f"Runner lytter på http://127.0.0.1:{PORT} (arbejdsmappe: {WORK_DIR})", flush=True)
    server.serve_forever()
