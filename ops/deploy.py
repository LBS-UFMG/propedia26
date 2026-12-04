"""Rubisco's pull-based release worker. Run once per minute as deploy."""
import fcntl
import json
from pathlib import Path
import subprocess
import time
from urllib.request import Request, urlopen

from check_site import check_site

BASE = Path("/home/deploy/deployments/lbs-rna-propedia")
REPO = BASE / "code/propedia26"
STATE = BASE / "runtime/propedia-cd"
SITE = "https://bioinfo.dcc.ufmg.br/propedia/"
COMPOSE = ["docker", "compose", "-f", str(BASE / "compose.json")]
API = "https://api.github.com/repos/LBS-UFMG/propedia26/actions/workflows/propedia-ci.yml/runs"


def command(*args):
    return subprocess.check_output(args, text=True, timeout=180).strip()


def git(*args):
    return command("git", "-C", str(REPO), *args)


def save(name, value):
    tmp = STATE / (name + ".tmp")
    tmp.write_text(json.dumps(value) + "\n")
    tmp.replace(STATE / name)


def read(name):
    file = STATE / name
    return json.loads(file.read_text()) if file.exists() else {}


def activate(revision):
    command(*COMPOSE, "stop", "-t", "20", "propedia")
    git("switch", "-C", "main", revision)
    git("branch", "--set-upstream-to=origin/main", "main")
    command(*COMPOSE, "up", "-d", "--no-deps", "--force-recreate", "--wait",
            "--wait-timeout", "75", "propedia")
    for attempt in range(5):
        try:
            check_site(SITE, production=True)
            break
        except Exception:
            if attempt == 4:
                raise
            time.sleep(3)


def last_ci(revision):
    url = f"{API}?branch=main&event=push&head_sha={revision}&per_page=10"
    request = Request(url, headers={"Accept": "application/vnd.github+json",
                                    "User-Agent": "rubisco-propedia-cd"})
    with urlopen(request, timeout=20) as response:
        runs = json.load(response)["workflow_runs"]
    return next((run for run in runs if run["head_sha"] == revision
                 and run["head_branch"] == "main" and run["event"] == "push"
                 and run["head_repository"]["full_name"].lower() == "lbs-ufmg/propedia26"), {})


def release():
    if git("status", "--porcelain") or git("branch", "--show-current") != "main":
        raise RuntimeError("Production checkout must be clean and on main")
    pending = read("pending.json")
    if pending:
        print("Recovering interrupted deployment", pending, flush=True)
        activate(pending["previous"])
        (STATE / "pending.json").unlink()

    git("fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main")
    target, previous = git("rev-parse", "origin/main"), git("rev-parse", "HEAD")
    if target == previous:
        return
    run = last_ci(target)
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        return
    failed = read("failure.json")
    if (failed.get("sha"), failed.get("attempt")) == (target, run["run_attempt"]):
        if time.time() - failed["time"] < 1800:
            return
    tasks = command("docker", "top", "lbs-site-propedia", "-eo", "pid,comm")
    if any(line.split()[-1] not in ("apache2", "tini") for line in tasks.splitlines()[1:]):
        print("Waiting for an active application job", flush=True)
        return
    pending = {"previous": previous, "sha": target, "run": run["html_url"]}
    save("pending.json", pending)
    print("Deploying", target, flush=True)
    try:
        activate(target)
    except Exception:
        save("failure.json", {"sha": target, "attempt": run["run_attempt"], "time": time.time()})
        activate(previous)
        (STATE / "pending.json").unlink()
        print("Restored", previous, flush=True)
        raise
    save("deployed.json", {**pending, "time": time.time()})
    (STATE / "pending.json").unlink()
    print("Deployed", target, flush=True)


if __name__ == "__main__":
    STATE.mkdir(exist_ok=True)
    with (STATE / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(0)
        release()
