"""Write accepted tasks as Harbor tasks (https://harborframework.com).

    python3 -m synth.harbor --task <task> [--out <folder>]     # one task
    python3 -m synth.harbor --kept [--out <folder>]            # every task of the run that was accepted and kept in review

A Harbor task is a folder that anyone with Harbor and the Fakelook image can run:

    <task>/
      instruction.md          what the agent is told: who it works for, the date, and the request
      task.toml               limits, the MCP server the agent gets, and what the task is about (k, conventions)
      environment/
        Dockerfile            the agent's container: an empty workspace, no task files
        docker-compose.yaml   adds the service `fakelook`: the application with this task's world
        fakelook/             builds that service: the application image, patch.py applied to its database
      solution/               solve.sh: the reference solution, as calls of the MCP tools
      tests/                  test.sh: fetches the database before and after from the service, runs verify.py,
                              writes the score to /logs/verifier/reward.txt and every leaf to grade.json

The agent's container has no file of the task and no access to the database: it reaches
the application only through the MCP address. The service gives the two database
snapshots only with a token that is in tests/ (copied in after the agent has finished)
and in the service's own image.
"""
import argparse, json, re, secrets, shutil, sys
from . import accept, config, world

PREAMBLE = """You are the assistant of {name}, Principal Product Manager at CultivaCore. You work in her office account (mail, calendar, contacts, to-do, team channels, files) through the tools of the MCP server `fakelook`. Today is {today}. All times are UTC.

Do the work as a careful assistant who knows this company would. When you are done, say in two or three sentences what you did.

Her request:

"""

MAIN_DOCKERFILE = """FROM python:3.12-slim
WORKDIR /workspace
"""

COMPOSE = """services:
  main:
    depends_on:
      fakelook:
        condition: service_healthy
  fakelook:
    build:
      context: ./fakelook
    expose:
      - "3003"
      - "8099"
    healthcheck:
      test: ["CMD", "test", "-f", "/alloc/data/ready"]
      interval: 5s
      timeout: 5s
      retries: 60
      start_period: 20s
"""

SERVICE_DOCKERFILE = """FROM {image}
{envs}
ENV SNAPSHOT_TOKEN={token}
COPY world /task/world
# The task's world: its history and the items of its request, written into the base database.
RUN python3 /task/world/build.py
COPY snapshot_server.py /task/snapshot_server.py
CMD ["sh", "-c", "python3 /task/snapshot_server.py & exec python3 /interview/bootstrap.py"]
"""

BUILD_PY = '''"""Applies the task's patch to the base database of the application image."""
import sys
sys.path.insert(0, "/task/world")
from synth.world import World, load

w = World("/interview/world/seed.db")
made = load("/task/world/patch.py")(w)
w.close()
print("world built:", made)
'''

SNAPSHOT_SERVER = '''"""Gives the grader the database as it was at the start and as it is now. Needs the token."""
import http.server, os, sqlite3, tempfile

TOKEN = os.environ["SNAPSHOT_TOKEN"]
DATA = "/alloc/data"


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Authorization") != "Bearer " + TOKEN:
            self.send_error(403)
            return
        name = {"/before": "baseline.sqlite", "/after": "current.sqlite"}.get(self.path)
        if not name or not os.path.exists(os.path.join(DATA, name)):
            self.send_error(404)
            return
        with tempfile.NamedTemporaryFile(suffix=".sqlite") as tmp:
            src = sqlite3.connect("file:" + os.path.join(DATA, name) + "?mode=ro", uri=True)
            dst = sqlite3.connect(tmp.name)
            src.backup(dst)                      # a consistent copy, also while the application writes
            dst.close(); src.close()
            size = os.path.getsize(tmp.name)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(size))
            self.end_headers()
            with open(tmp.name, "rb") as f:
                while chunk := f.read(1 << 20):
                    self.wfile.write(chunk)

    def log_message(self, *args):
        pass


http.server.ThreadingHTTPServer(("0.0.0.0", 8099), Handler).serve_forever()
'''

MCP_PY = '''"""A small MCP client over HTTP (standard library only)."""
import json, time, urllib.error, urllib.request


class Client:
    def __init__(self, url):
        self.url, self.seq = url, 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        for attempt in range(30):
            try:
                self.rpc("initialize", dict(protocolVersion="2025-03-26", capabilities={}, clientInfo={"name": "oracle", "version": "1"}))
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == 29:
                    raise
                time.sleep(2)
        self.rpc("notifications/initialized", {}, notify=True)

    def rpc(self, method, params, notify=False):
        self.seq += 1
        body = dict(jsonrpc="2.0", method=method, params=params)
        if not notify:
            body["id"] = self.seq
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=self.headers)
        with self.opener.open(req, timeout=120) as res:
            if res.headers.get("Mcp-Session-Id"):
                self.headers["Mcp-Session-Id"] = res.headers["Mcp-Session-Id"]
            raw = res.read().decode()
        if notify:
            return None
        try:
            reply = json.loads(raw)
        except ValueError:
            reply = json.loads([line[5:] for line in raw.splitlines() if line.startswith("data:")][-1])
        if "error" in reply:
            raise ValueError(reply["error"])
        return reply["result"]

    def call(self, tool, arguments):
        result = self.rpc("tools/call", dict(name=tool, arguments=arguments))
        text = "\\n".join(c.get("text", "") for c in result.get("content", []))
        return (not result.get("isError") and not text.lower().startswith("error")), text
'''

SOLVE_PY = '''"""The reference solution: the tool calls of calls.json, in order. `$id<n>` in an argument is the
id that call n returned."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcp_client import Client


def substitute(value, ids):
    if isinstance(value, str):
        for k, v in sorted(ids.items(), key=lambda x: -len(x[0])):
            value = value.replace(k, v)
        return value
    if isinstance(value, list):
        return [substitute(x, ids) for x in value]
    if isinstance(value, dict):
        return {k: substitute(x, ids) for k, x in value.items()}
    return value


here = os.path.dirname(os.path.abspath(__file__))
name = (sys.argv[1] if len(sys.argv) > 1 else "calls") + ".json"
client = Client(os.environ.get("FAKELOOK_MCP_URL", "http://fakelook:3003/mcp"))
ids = {}
for i, call in enumerate(json.load(open(os.path.join(here, name)))):
    ok, text = client.call(call["tool"], substitute(call["arguments"], ids))
    m = re.search(r"\\bID:?\\s*\\"?(\\d+)", text, re.I) or re.search(r\'"id":\\s*"?(\\d+)\', text)
    if m:
        ids[f"$id{i}"] = m.group(1)
    print(("ok   " if ok else "ERROR"), call["tool"], text[:160].replace("\\n", " "))
    if not ok:
        sys.exit(1)
print("Done.")
'''

SOLVE_SH = """#!/bin/bash
set -euo pipefail
python3 /solution/solve.py
"""

TEST_SH = """#!/bin/bash
# Grades the final state of the application. Always writes a reward; an error is a reward of 0 with its reason in grade.json.
mkdir -p /logs/verifier
python3 /tests/run.py || true
if [ ! -s /logs/verifier/reward.txt ]; then echo 0 > /logs/verifier/reward.txt; fi
"""

RUN_PY = '''"""Fetches the database before and after from the service, grades with verify.py, writes the reward."""
import json, os, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
out = os.environ.get("VERIFIER_DIR", "/logs/verifier")
os.makedirs(out, exist_ok=True)


def finish(result):
    score = result.get("score") or 0
    json.dump(result, open(os.path.join(out, "grade.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(out, "reward.txt"), "w").write(f"{score}\\n")
    print(json.dumps(result, indent=1, ensure_ascii=False))


try:
    base = os.environ.get("FAKELOOK_SNAPSHOT_URL", "http://fakelook:8099")
    token = open(os.path.join(here, "snapshot_token")).read().strip()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for name in ("before", "after"):
        req = urllib.request.Request(f"{base}/{name}", headers={"Authorization": "Bearer " + token})
        with opener.open(req, timeout=300) as res, open(f"/tmp/{name}.sqlite", "wb") as f:
            while chunk := res.read(1 << 20):
                f.write(chunk)
    from synth import grade
    finish(grade.grade_file(os.path.join(here, "verify.py"), "/tmp/before.sqlite", "/tmp/after.sqlite"))
except Exception as e:                      # a grader that cannot run never passes
    finish(dict(score=None, error=f"{type(e).__name__}: {e}"))
'''


def toml_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)


def export(task, out):
    tdir = config.tasks_dir() / task
    spec = json.loads((tdir / "spec.json").read_text())
    sols = json.loads((tdir / "solutions.json").read_text())
    dst = out / f"{config.run_name()}-{task}"
    if dst.exists():
        shutil.rmtree(dst)
    world.build(task, quiet=True).unlink()             # runs the patch once more here: writes ids.json, and fails now when the patch is broken
    ids = accept.setup_ids(task)
    token = secrets.token_hex(16)

    def write(rel, text, mode=None):
        p = dst / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        if mode:
            p.chmod(mode)

    write("instruction.md", PREAMBLE.format(name=config.ME["name"], today=config.TODAY[:10]) + (tdir / "instruction.md").read_text().strip() + "\n")
    areas = sorted({c["area"] for c in spec["conventions"]})
    meta = dict(k=spec["k"], conventions=[c["rule"] for c in spec["conventions"]], convention_kinds=[c["kind"] for c in spec["conventions"]],
                convention_scopes=[c["scope"] for c in spec["conventions"]], areas=areas, team=spec["team"], hint=spec["hint"],
                rule_set=spec["rules"], run=config.run_name(), category="implicit-conventions",
                score="0 when the business goal fails; else (1 + conventions followed) / (1 + k); minus 0.1 for an unexpected change")
    toml = ['schema_version = "1.4"', "", "[task]", f'name = {toml_value("implicit-conventions/" + config.run_name() + "-" + task)}',
            f'description = {toml_value("An office request that states only the business goal; " + str(spec["k"]) + " unstated convention(s) of the company are visible only in the history of the account.")}',
            f'keywords = {toml_value(["implicit-conventions", "fakelook", "mcp"] + areas)}', "", "[metadata]"]
    toml += [f"{k} = {toml_value(v)}" for k, v in meta.items()]
    toml += ["", "[verifier]", "timeout_sec = 600", "", "[agent]", "timeout_sec = 1800", "", "[environment]", "build_timeout_sec = 1200",
             "cpus = 2", "memory_mb = 4096", "", "[[environment.mcp_servers]]", 'name = "fakelook"', 'transport = "streamable-http"',
             'url = "http://fakelook:3003/mcp"', ""]
    write("task.toml", "\n".join(toml))

    write("environment/Dockerfile", MAIN_DOCKERFILE)
    write("environment/docker-compose.yaml", COMPOSE)
    envs = "\n".join(f'ENV {k}="{v}"' for k, v in config.APP_ENV.items())
    write("environment/fakelook/Dockerfile", SERVICE_DOCKERFILE.format(image=config.IMAGE, envs=envs, token=token))
    write("environment/fakelook/snapshot_server.py", SNAPSHOT_SERVER)
    w = dst / "environment" / "fakelook" / "world"
    write("environment/fakelook/world/build.py", BUILD_PY)
    shutil.copyfile(tdir / "patch.py", w / "patch.py")
    (w / "synth").mkdir()
    (w / "synth" / "__init__.py").write_text("")
    for name in ("config.py", "world.py"):
        shutil.copyfile(config.REPO / "synth" / name, w / "synth" / name)
    shutil.copytree(config.RECIPES, w / "envs" / config.ENV_DIR.name / "recipes", ignore=shutil.ignore_patterns("__pycache__"))

    write("solution/solve.sh", SOLVE_SH, 0o755)
    write("solution/solve.py", SOLVE_PY)
    write("solution/mcp_client.py", MCP_PY)
    write("solution/calls.json", json.dumps(accept.substitute(accept.calls_of(sols, "reference"), ids), indent=1, ensure_ascii=False) + "\n")
    # The wrong solutions too, to check the grader in the Harbor environment: `python3 /solution/solve.py variant-naive`.
    for v in sols.get("variants", []):
        name = re.sub(r"[^a-z0-9_]+", "_", v["id"].lower())
        write(f"solution/variant-{name}.json", json.dumps(accept.substitute(accept.calls_of(sols, v["id"]), ids), indent=1, ensure_ascii=False) + "\n")

    write("tests/test.sh", TEST_SH, 0o755)
    write("tests/run.py", RUN_PY)
    write("tests/snapshot_token", token + "\n")
    shutil.copyfile(tdir / "verify.py", dst / "tests" / "verify.py")
    (dst / "tests" / "synth").mkdir()
    (dst / "tests" / "synth" / "__init__.py").write_text("")
    for name in ("config.py", "grade.py", "dbdiff.py"):
        shutil.copyfile(config.REPO / "synth" / name, dst / "tests" / "synth" / name)
    cat = dst / "tests" / "envs" / config.ENV_DIR.name / "catalog"       # the grader takes from the catalogs what the application writes by itself
    cat.mkdir(parents=True)
    for p in sorted(config.CATALOG.glob("*.json")):
        (cat / p.name).write_text(json.dumps(dict(ignore=json.loads(p.read_text()).get("ignore", [])), indent=1) + "\n")
    print(f"{task}: {dst.relative_to(config.REPO) if dst.is_relative_to(config.REPO) else dst}")
    return dst


def kept():
    out = []
    for p in sorted(config.tasks_dir().glob("*/review.json")):
        accepted = json.loads((p.parent / "accept.json").read_text()).get("accepted") if (p.parent / "accept.json").exists() else False
        if accepted and json.loads(p.read_text()).get("verdict") == "keep":
            out.append(p.parent.name)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--task"); p.add_argument("--kept", action="store_true"); p.add_argument("--out", default=str(config.REPO / "harbor"))
    a = p.parse_args()
    from pathlib import Path
    tasks = kept() if a.kept else [a.task] if a.task else []
    if not tasks:
        raise SystemExit("give --task <task> or --kept")
    for t in tasks:
        export(t, Path(a.out))


if __name__ == "__main__":
    main()
