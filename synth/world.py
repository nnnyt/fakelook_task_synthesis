"""Build a world: the base database plus the history that shows a set of conventions.

    python3 -m synth.world recipes [--area <area>]                # the recipes stage 1 wrote, with their arguments
    python3 -m synth.world build --world <world> [--task <task>] [--out <seed.db>]
    python3 -m synth.world check --world <world> [--keep <instance>]

A world is `worlds/<world>/patch.py` with a function `apply(w)`. `w` is a `World`: it
writes into a copy of the base database, before any instance starts. A task may add its
own `tasks/<task>/setup.py` with the same `apply(w)`; it runs after the world's patch.

`World` knows nothing of calendars, mails or channels. It has general methods for rows,
and it loads the recipes of each area (`envs/<env>/recipes/<area>.py`, written and tested
by stage 1): `w.calendar.add_event(...)`.

`check` builds the world, starts an instance from it and runs the probes of
`worlds/<world>/evidence.json` through the tools the solving agent has.
"""
import argparse, hashlib, importlib.util, inspect, json, os, re, shutil, sqlite3, sys, types
from datetime import datetime, timedelta
from . import config, env, mcp


def iso(value):
    """'2025-09-18 14:05' or '2025-09-18T14:05:00Z' -> '2025-09-18T14:05:00Z'."""
    s = value.strip().replace(" ", "T").rstrip("Z")
    if len(s) == 10:
        s += "T00:00"
    if len(s) == 16:
        s += ":00"
    datetime.strptime(s, "%Y-%m-%dT%H:%M:%S")
    return s + "Z"


def shift(value, minutes=0, days=0):
    """A time moved by minutes and days, in the same form as `iso`."""
    d = datetime.strptime(iso(value), "%Y-%m-%dT%H:%M:%SZ") + timedelta(minutes=minutes, days=days)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def recipe_modules():
    """{area: module} for every recipes file of the environment."""
    out = {}
    for path in sorted(config.RECIPES.glob("[a-z]*.py")):
        spec = importlib.util.spec_from_file_location(f"recipes_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)
        except Exception as e:            # another area's file may be half written; fail only when it is used
            mod = types.ModuleType(spec.name)
            mod.broken = f"{path.name} does not load: {type(e).__name__}: {e}"
        out[path.stem] = mod
    return out


def recipes_of(mod):
    return {n: f for n, f in vars(mod).items() if inspect.isfunction(f) and not n.startswith("_") and f.__module__ == mod.__name__}


class World:
    """Writes into a database file. Every method checks what it is given and raises ValueError
    with the reason, so a wrong patch fails when it is built."""

    today = config.TODAY          # the date inside the application
    me = config.ME                # the logged-in user: {id, email, name}
    iso, shift = staticmethod(iso), staticmethod(shift)

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.log = []
        self._broken = {}
        for area, mod in recipe_modules().items():       # w.<area>.<recipe>(...)
            if hasattr(mod, "broken"):
                self._broken[area] = mod.broken
            else:
                setattr(self, area, types.SimpleNamespace(**{n: self._bound(area, n, f) for n, f in recipes_of(mod).items()}))

    def __getattr__(self, name):
        if name in self.__dict__.get("_broken", {}):
            raise ValueError(self._broken[name])
        raise AttributeError(f"World has no method or area {name!r}; areas with recipes: {sorted(k for k, v in self.__dict__.items() if isinstance(v, types.SimpleNamespace))}")

    def _bound(self, area, name, f):
        def call(*args, **kwargs):
            out = f(self, *args, **kwargs)
            self.log.append(f"{area}.{name} -> {out}")
            return out
        call.__doc__ = f.__doc__
        return call

    # ---- reading -------------------------------------------------------------
    def q(self, sql, *params):
        """Rows of a query, as dicts."""
        return [dict(r) for r in self.db.execute(sql, params)]

    def one(self, sql, *params):
        """The single row of a query; raises when the query returns none or several."""
        rows = self.q(sql, *params)
        if len(rows) != 1:
            raise ValueError(f"{len(rows)} rows, not 1, for: {sql} {params}")
        return rows[0]

    def columns(self, table):
        cols = [r[1] for r in self.db.execute(f'pragma table_info("{table}")')]
        if not cols:
            raise ValueError(f"no table named {table}")
        return cols

    # ---- writing -------------------------------------------------------------
    def _check(self, table, columns):
        bad = set(columns) - set(self.columns(table))
        if bad:
            raise ValueError(f"{table} has no column {sorted(bad)}; its columns are {self.columns(table)}")

    def insert(self, table, like=None, **columns):
        """A new row. `like` is the id of an existing row of the table (or a SQL condition that
        matches one): the new row is a copy of it with `columns` changed and a new id. Without
        `like`, columns you do not give get the table's defaults. Returns the new id."""
        self._check(table, columns)
        info = list(self.db.execute(f'pragma table_info("{table}")'))
        pk = [r[1] for r in info if r[5]]
        row = {}
        if like is not None:
            by_id = not isinstance(like, str) or like.isdigit()
            src = self.q(f'select * from "{table}" where {pk[0] + " = ?" if by_id else like} limit 2', *([like] if by_id else []))
            if len(src) != 1:
                raise ValueError(f"insert({table}, like={like!r}): {len(src)} rows match, need exactly 1")
            row = {k: v for k, v in src[0].items() if not (len(pk) == 1 and k == pk[0])}
        row.update(columns)
        cols = ", ".join(f'"{c}"' for c in row)
        try:
            rid = self.db.execute(f'insert into "{table}" ({cols}) values ({", ".join("?" * len(row))})', list(row.values())).lastrowid
        except sqlite3.Error as e:
            raise ValueError(f"insert({table}): {e}")
        return rid

    def update(self, table, where, params=(), **columns):
        """Change columns of existing rows (`where` may use `?` with `params`). Returns the number
        of rows; raises when no row matches."""
        self._check(table, columns)
        sets = ", ".join(f'"{k}"=?' for k in columns)
        n = self.db.execute(f'update "{table}" set {sets} where {where}', [*columns.values(), *params]).rowcount
        if n == 0:
            raise ValueError(f"update({table}, {where!r}) matched no row")
        self.log.append(f"update {table} where {where}: {n} rows, {str(columns)[:120]}")
        return n

    def delete(self, table, where, params=()):
        """Delete rows. Returns the number of rows."""
        n = self.db.execute(f'delete from "{table}" where {where}', list(params)).rowcount
        self.log.append(f"delete {table} where {where}: {n} rows")
        return n

    def run(self, sql, *params):
        """Any other SQL statement (an UPDATE that computes the new value). Returns the row count."""
        n = self.db.execute(sql, params).rowcount
        self.log.append(f"run {sql[:120]}: {n} rows")
        return n

    def close(self):
        self.db.commit()
        bad = self.db.execute("pragma foreign_key_check").fetchall()
        ok = self.db.execute("pragma integrity_check").fetchone()[0]
        self.db.close()
        if bad or ok != "ok":
            raise ValueError(f"the database is broken after the patch: integrity {ok}, {len(bad)} foreign key violations, first {bad[:3]}")


def load(path):
    spec = importlib.util.spec_from_file_location(f"patch_{hashlib.md5(str(path).encode()).hexdigest()[:8]}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "apply"):
        raise ValueError(f"{path} has no function apply(w)")
    return mod.apply


def base_copy(name):
    """A fresh copy of the base database, to write into. Several agents build at the same time."""
    out = config.WORK / "_seeds" / f"{name}-{os.getpid()}.db"
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(config.BASE_WORLD / "seed.db", out)
    return out


def build(world, task=None, out=None, quiet=False):
    """Returns the path of the built seed database."""
    patches = [config.worlds_dir() / world / "patch.py"]
    if task and (config.tasks_dir() / task / "setup.py").exists():
        patches.append(config.tasks_dir() / task / "setup.py")
    if out:
        shutil.copyfile(config.BASE_WORLD / "seed.db", out)
    else:
        out = base_copy(f"{world}{'__' + task if task else ''}")
    w = World(out)
    for p in patches:
        if not p.exists():
            raise SystemExit(f"{p} does not exist")
        try:
            made = load(p)(w)
            if p.name == "setup.py":       # {"name": id} of the items the setup made; solutions say $name
                (p.parent / "setup_ids.json").write_text(json.dumps(made if isinstance(made, dict) else {}, indent=1) + "\n")
        except Exception as e:
            raise SystemExit(f"{p.relative_to(config.REPO)} failed: {type(e).__name__}: {e}")
    log = w.log
    try:
        w.close()
    except ValueError as e:
        raise SystemExit(str(e))
    if not quiet:
        print("\n".join("  " + l for l in log))
        print(f"built: {out}")
    return out


# ---- evidence probes ---------------------------------------------------------
def dig(item, path):
    for part in path.split("."):
        if isinstance(item, list):
            item = [dig(x, part) for x in item]
            continue
        if not isinstance(item, dict) or part not in item:
            return None
        item = item[part]
    return item


def holds(value, expect):
    if "equals" in expect:
        return value == expect["equals"]
    if "regex" in expect:
        return value is not None and re.search(expect["regex"], json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value) is not None
    if "contains" in expect:
        return value is not None and str(expect["contains"]).lower() in json.dumps(value, ensure_ascii=False).lower()
    raise ValueError("expect needs equals, regex or contains")


def probe_calls(probe):
    each = probe.get("each")            # {"argument": "emailId", "values": [...]}: one call per value
    base = probe.get("arguments", {})   # one object, or a list of objects: one call for each
    return [{**base, each["argument"]: v} for v in each["values"]] if each else base if isinstance(base, list) else [base]


def evaluate(probe, items):
    """Applies a probe's `select`, `exclude`, `field` and `expect` to items that some calls returned.
    Returns (chosen, good): the items the probe is about, and those with the expected value."""
    chosen = [i for i in items if all(holds(dig(i, f), {"contains": v}) for f, v in probe.get("select", {}).items())
              and not any(holds(dig(i, f), {"contains": v}) for f, v in probe.get("exclude", {}).items())]
    return chosen, [i for i in chosen if holds(dig(i, probe["field"]), probe["expect"])]


def run_probe(client, probe, reads=None, pool=None):
    """Returns (ok, message). A probe reads items with one or a few tool calls, keeps those that match
    `select`, and wants at least `min` of them, all with the expected value in `field`.
    `reads` collects {call: characters returned}: what an agent has to read to see this evidence."""
    if not probe.get("select"):
        return False, f"{probe.get('tool')}: the probe has no 'select'. It must pick the precedents by what they are (a word of the subject), because the same probe is later applied to whatever a solving agent reads"
    items, cut = [], 0
    for arguments in probe_calls(probe):
        ok, text = client.call(probe["tool"], arguments)
        if not ok:
            return False, f"{probe['tool']} failed: {text[:200]}"
        if reads is not None:
            reads[probe["tool"] + " " + json.dumps(arguments, sort_keys=True)] = len(text)
        if len(text) > config.TOOL_OUTPUT_LIMIT:      # the agent gets the first part only; so does the probe
            cut += 1
            text = text[:config.TOOL_OUTPUT_LIMIT]
        data = mcp.items_of(text)
        if data is None:
            return False, f"{probe['tool']} did not return JSON items: {text[:120]}"
        items += data
    if pool is not None:
        pool.setdefault(probe["tool"], []).extend(items)
    chosen, good = evaluate(probe, items)
    need = probe.get("min", 3)
    label = (f"{probe['tool']} {json.dumps(probe.get('arguments', {}))[:110]} select {probe.get('select', {})}: {len(chosen)} items (min {need}), "
             f"{len(good)} with {probe['field']} as expected" + (f" [{cut} result(s) cut off at {config.TOOL_OUTPUT_LIMIT:,} characters; only the first part counts]" if cut else ""))
    if len(chosen) < need:
        return False, label + f" (need at least {need} items; the tool returned {len(items)} in all)"
    if len(good) != len(chosen):
        bad = [dig(i, probe["field"]) for i in chosen if i not in good][:3]
        return False, label + f"; other values: {bad}"
    return True, label


def precedents_seen(spec, pool):
    """For each convention of a task spec: (precedents, counter-examples) among the items that some
    reading returned. `pool` is {tool: [items]}. A convention's probes of evidence.json say which
    items are its precedents (`select`) and what they must show (`field`, `expect`)."""
    ev = json.loads((config.worlds_dir() / spec["world"] / "evidence.json").read_text())
    by_rule = {c["rule"]: c for c in ev.get("conventions", [])}
    out = {}
    for r in spec["conventions"]:
        good_ids, bad = set(), 0
        for probe in by_rule.get(r["rule"], {}).get("probes", []):
            chosen, good = evaluate(probe, pool.get(probe["tool"], []))
            good_ids |= {json.dumps(i.get("id", i), sort_keys=True, default=str) for i in good}
            bad += len(chosen) - len(good)
        out[r["rule"]] = (len(good_ids), bad)
    return out


def span_days(arguments):
    """The length in days of the date range in a call's arguments, or None when it has no range."""
    days = sorted(datetime.strptime(v[:10], "%Y-%m-%d") for v in arguments.values() if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v))
    return (days[-1] - days[0]).days if len(days) >= 2 else None


def ways_problems(rule, probes):
    """A convention must be visible in more than one way of looking, because nobody knows how a
    solving agent will look. With a tool that lists a date range: a short look back and a long one."""
    out = []
    for pr in probes:
        if pr.get("min", 3) < 3:
            out.append(f"{rule}: a probe has min {pr.get('min')}. An agent needs at least 3 precedents in one look to see a convention; when a look shows fewer, put more precedents where that look finds them")
    if len(probes) < 2:
        out.append(f"{rule}: give at least 2 probes: two different ways in which an agent might look for these items")
    spans = [d for p in probes for a in probe_calls(p)[:1] for d in [span_days(a)] if d is not None and not isinstance(p.get("arguments"), list) and not p.get("each")]
    if any(span_days(a) is not None for p in probes for a in probe_calls(p)):
        if not any(d <= 8 for d in spans):
            out.append(f"{rule}: add a probe that is one call for the last week (a range of at most 8 days that ends today)")
        if not any(d >= 50 for d in spans):
            out.append(f"{rule}: add a probe that is one call for the last two months (a range of at least 50 days that ends today). "
                       "Its result is cut off, and the precedents must be in the part that is left")
    return out


def kinds_problems(spec, ev):
    """`kinds` names the kinds of item that tasks can ask for, and for each the conventions that
    cover it. Stage 5 plans the tasks from it."""
    out, rules = [], {c["rule"] for c in spec["conventions"]}
    kinds = ev.get("kinds") or []
    if not kinds:
        out.append("evidence.json has no 'kinds': the named kinds of item that a task can ask for, each with the conventions that cover it")
    for k in kinds:
        if not (isinstance(k.get("name"), str) and isinstance(k.get("is"), str) and k.get("conventions")):
            out.append(f"kind {k.get('name')!r}: needs name, is (one sentence) and conventions (rule ids)")
        elif set(k["conventions"]) - rules:
            out.append(f"kind {k['name']!r}: {sorted(set(k['conventions']) - rules)} are not conventions of this world")
    for r in sorted(rules - {c for k in kinds for c in k.get("conventions", [])}):
        out.append(f"{r}: no kind in 'kinds' is covered by it, so no task could need it")
    return out


def check(world, keep=None):
    wdir = config.worlds_dir() / world
    spec = json.loads((wdir / "world.json").read_text())
    try:
        ev = json.loads((wdir / "evidence.json").read_text())
    except (OSError, ValueError) as e:
        raise SystemExit(f"worlds/{world}/evidence.json: {e}")
    seed = build(world, quiet=True)
    name = keep or f"wcheck-{world}"
    env.down(name, quiet=True)
    env.up(name, seed, quiet=True)
    problems, lines, reads, pool = [], [], {}, {}
    try:
        client = mcp.Client(env.info(name)["mcp_url"])
        by_rule = {c["rule"]: c for c in ev.get("conventions", [])}
        problems += kinds_problems(spec, ev)
        for conv in spec["conventions"]:
            entry = by_rule.get(conv["rule"])
            if not entry or not entry.get("probes"):
                problems.append(f"{conv['rule']}: evidence.json has no probes for it")
                continue
            if conv["scope"] == "team" and not entry.get("contrast"):
                problems.append(f"{conv['rule']}: its scope is team, so it needs a contrast probe: items of the same kind in another team that do it differently")
            if conv.get("condition") and not entry.get("unless"):
                problems.append(f"{conv['rule']}: it is conditional, so it needs an 'unless' probe: items of the same kind in the scope that do not meet the condition and are done the ordinary way")
            problems += ways_problems(conv["rule"], entry.get("probes", []))
            mine = reads[conv["rule"]] = {}
            for kind in ("probes", "contrast", "unless"):
                for probe in entry.get(kind, []):
                    try:
                        ok, msg = run_probe(client, probe, mine if kind == "probes" else None, pool)
                    except (ValueError, KeyError) as e:
                        ok, msg = False, f"bad probe: {e}"
                    lines.append(f"{'ok ' if ok else 'BAD'} {conv['rule']} {kind}: {msg}")
                    if not ok:
                        problems.append(f"{conv['rule']} {kind}: {msg}")
            lines.append(f"    {conv['rule']}: {len(mine)} calls, {sum(mine.values()):,} characters to read")
        # A probe is used again on whatever a task's reading returns, to tell which items are
        # precedents. So it must say the same on the items that the other probes of this world
        # read with the same tool: whatever its `select` picks there must meet its `expect`.
        for conv in spec["conventions"]:
            for n, probe in enumerate(by_rule.get(conv["rule"], {}).get("probes", [])):
                try:
                    chosen, good = evaluate(probe, pool.get(probe["tool"], []))
                except (ValueError, KeyError):
                    continue
                bad = {json.dumps(i, sort_keys=True, default=str) for i in chosen if i not in good}
                if bad:
                    example = json.loads(sorted(bad)[0])
                    problems.append(f"{conv['rule']} probe {n}: among everything this world's probes read with {probe['tool']}, its select picks {len(bad)} items that do not meet its expect, "
                                    f"for example {json.dumps(dig(example, probe['field']), ensure_ascii=False)[:120]}. A task's reading will meet such items, and they will count as items that break the convention. "
                                    "Make `select` pick only items the convention is about, and `expect` what holds for every one of them (not the name of one company or one meeting)")
    finally:
        if not keep:
            env.down(name, quiet=True)
    digest = hashlib.sha256((wdir / "patch.py").read_bytes() + (wdir / "evidence.json").read_bytes()).hexdigest()[:16]
    (wdir / "check.json").write_text(json.dumps(dict(ok=not problems, digest=digest, problems=problems, probes=lines, reads=reads), indent=1))
    print("\n".join(lines))
    if problems:
        print(f"\n{len(problems)} problems:\n" + "\n".join("- " + p for p in problems))
        sys.exit(1)
    print("\nThe world is built and every convention can be read through the tools.")


def checked(world):
    """True when the world's last check passed and its files did not change since."""
    wdir = config.worlds_dir() / world
    try:
        c = json.loads((wdir / "check.json").read_text())
        digest = hashlib.sha256((wdir / "patch.py").read_bytes() + (wdir / "evidence.json").read_bytes()).hexdigest()[:16]
        return c["ok"] and c["digest"] == digest
    except (OSError, ValueError, KeyError):
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("recipes"); r.add_argument("--area")
    b = sub.add_parser("build"); b.add_argument("--world", required=True); b.add_argument("--task"); b.add_argument("--out")
    c = sub.add_parser("check"); c.add_argument("--world", required=True); c.add_argument("--keep")
    a = p.parse_args()
    if a.cmd == "recipes":
        for area, mod in recipe_modules().items():
            if a.area in (None, area):
                for n, f in recipes_of(mod).items():
                    print(f"w.{area}.{n}{inspect.signature(f)}".replace("(w, ", "(").replace("(w)", "()"))
                    print("    " + inspect.cleandoc(f.__doc__ or "(no description)").replace("\n", "\n    ") + "\n")
    elif a.cmd == "build":
        from pathlib import Path
        build(a.world, a.task, Path(a.out) if a.out else None)
    else:
        check(a.world, a.keep)


if __name__ == "__main__":
    main()
