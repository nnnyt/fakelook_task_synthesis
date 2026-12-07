"""Build a task's world: the base database plus the history that shows the task's conventions.

    python3 -m synth.world recipes [--area <area>]                # the recipes stage 1 wrote, with their arguments
    python3 -m synth.world build --task <task> [--out <seed.db>]

A world is `tasks/<task>/patch.py` with a function `apply(w)`. `w` is a `World`: it
writes into a copy of the base database, before any instance starts.

`World` knows nothing of calendars, mails or channels. It has general methods for rows,
and it loads the recipes of each area (`envs/<env>/recipes/<area>.py`, written and tested
by stage 1): `w.calendar.add_event(...)`.

This file also holds how a task's `evidence.json` is read: for each convention, what a
precedent looks like in the result of a tool. The acceptance program and the trial
program use it to count the precedents in what was read.
"""
import argparse, hashlib, importlib.util, inspect, json, os, re, shutil, sqlite3, types
from datetime import datetime, timedelta
from . import config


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


def build(task, out=None, quiet=False):
    """Returns the path of the built seed database."""
    p = config.tasks_dir() / task / "patch.py"
    if not p.exists():
        raise SystemExit(f"{p} does not exist")
    if out:
        shutil.copyfile(config.BASE_WORLD / "seed.db", out)
    else:
        out = base_copy(task)
    w = World(out)
    try:
        made = load(p)(w)       # {"name": id} of the items that solutions name as $name
        (p.parent / "ids.json").write_text(json.dumps(made if isinstance(made, dict) else {}, indent=1) + "\n")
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


# ---- evidence: what a precedent looks like ------------------------------------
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


def evaluate(mark, items):
    """Applies a mark's `select`, `exclude`, `field` and `expect` to items that a tool returned.
    Returns (chosen, good): the items the mark is about, and those with the expected value."""
    chosen = [i for i in items if all(holds(dig(i, f), {"contains": v}) for f, v in mark.get("select", {}).items())
              and not any(holds(dig(i, f), {"contains": v}) for f, v in mark.get("exclude", {}).items())]
    return chosen, [i for i in chosen if holds(dig(i, mark["field"]), mark["expect"])]


def marks(entry, key):
    """The marks of one convention under `key`, as a list (one mark may be written without the list)."""
    m = entry.get(key) or []
    return m if isinstance(m, list) else [m]


def evidence(task):
    """(evidence.json as a dict, problems of its form)."""
    tdir = config.tasks_dir() / task
    spec = json.loads((tdir / "spec.json").read_text())
    try:
        ev = json.loads((tdir / "evidence.json").read_text())
    except (OSError, ValueError) as e:
        return {}, [f"evidence.json: {e}"]
    problems, by_rule = [], {c.get("rule"): c for c in ev.get("conventions", [])}
    for conv in spec["conventions"]:
        entry = by_rule.get(conv["rule"])
        if not entry or not marks(entry, "precedents"):
            problems.append(f"evidence.json: {conv['rule']} has no 'precedents': what a past item that shows the convention looks like in a tool's result")
            continue
        if conv["scope"] == "team" and not marks(entry, "contrast"):
            problems.append(f"evidence.json: {conv['rule']} has scope team, so it needs 'contrast': items of the same kind in another team that do it the ordinary way")
        if conv.get("condition") and not marks(entry, "unless"):
            problems.append(f"evidence.json: {conv['rule']} is conditional, so it needs 'unless': items of the same kind that do not meet the condition and are done the ordinary way")
        if conv.get("action") and not isinstance(entry.get("lead"), str):
            problems.append(f"evidence.json: {conv['rule']} is a process convention, so it needs 'lead': one sentence on how the agent gets from the item to the second step")
        for key in ("precedents", "contrast", "unless"):
            for m in marks(entry, key):
                missing = [k for k in ("tool", "select", "field", "expect") if not m.get(k)]
                if missing:
                    problems.append(f"evidence.json: {conv['rule']} {key}: a mark needs {missing}. `select` picks the items by what they are, because the mark is applied to whatever is read with the tool")
    return ev, problems


def seen(task, spec, pool):
    """For each convention: what the marks find among the items that some reading returned.
    `pool` is {tool: [items]}. Returns {rule: {precedents, differ, contrast, unless}}: items that
    show the convention, items of the kind that do it differently, and how many items the
    contrast and unless marks find done the ordinary way."""
    ev, _ = evidence(task)
    by_rule = {c["rule"]: c for c in ev.get("conventions", [])}
    out = {}
    for r in spec["conventions"]:
        entry = by_rule.get(r["rule"], {})
        good_ids, bad, other = set(), 0, {}
        for m in marks(entry, "precedents"):
            try:
                chosen, good = evaluate(m, pool.get(m["tool"], []))
            except (ValueError, KeyError):
                continue
            good_ids |= {json.dumps(i.get("id", i), sort_keys=True, default=str) for i in good}
            bad += len(chosen) - len(good)
        for key in ("contrast", "unless"):
            n = 0
            for m in marks(entry, key):
                try:
                    n += len(evaluate(m, pool.get(m["tool"], []))[1])
                except (ValueError, KeyError):
                    pass
            other[key] = n if marks(entry, key) else None
        out[r["rule"]] = dict(precedents=len(good_ids), differ=bad, **other)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("recipes"); r.add_argument("--area")
    b = sub.add_parser("build"); b.add_argument("--task", required=True); b.add_argument("--out")
    a = p.parse_args()
    if a.cmd == "recipes":
        for area, mod in recipe_modules().items():
            if a.area in (None, area):
                for n, f in recipes_of(mod).items():
                    print(f"w.{area}.{n}{inspect.signature(f)}".replace("(w, ", "(").replace("(w)", "()"))
                    print("    " + inspect.cleandoc(f.__doc__ or "(no description)").replace("\n", "\n    ") + "\n")
    else:
        from pathlib import Path
        build(a.task, Path(a.out) if a.out else None)


if __name__ == "__main__":
    main()
