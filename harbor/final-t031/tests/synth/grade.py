"""Grade one attempt at a task from two database snapshots.

    python3 -m synth.grade --task <task> --before <baseline.sqlite> --after <current.sqlite>

A task's grader is code: `tasks/<task>/verify.py` with one function

    def verify(s):
        ...
        return {"core": {"<name>": bool, ...},           # the business goal, as named checks
                "conventions": {"<rule id>": bool, ...},  # one entry for each convention of the task
                "unexpected": [...]}                      # the changes that a correct solution does not make

`s` gives the two snapshots:

    s.rows(sql, *params)    rows as dicts; the tables are before.<table> and after.<table>
    s.value(sql, *params)   the first column of the first row, or None
    s.changes               what the attempt changed, one dict per row:
                            {"table", "change": "insert", "row": {...}}
                            {"table", "change": "update", "key": {...}, "columns": {name: [old, new]}}
                            {"table", "change": "delete", "key": {...}}
                            Changes that the application makes by itself (its logs, read marks,
                            counters; the `ignore` lists of the catalog) are left out.

The score:

    a core check fails                       0
    otherwise                                (1 + conventions followed) / (1 + k)
    and with an unexpected change            that, minus 0.1

So the business goal and each of the k conventions weigh the same, and an unexpected
change costs a fixed tenth: a fully correct attempt with one scores 0.9. `success` means
a score of 1. `leaves` reports `core`, each convention and `nothing_else` (no unexpected
change) on their own, also when the core fails.
"""
import argparse, importlib.util, json, sqlite3, sys
from . import config, dbdiff


EXTRA_PENALTY = 0.1        # what an unexpected change costs


def ignore_list():
    """[{table, change, columns}] from every area's catalog: what the application writes by itself."""
    out = []
    for path in sorted(config.CATALOG.glob("*.json")):
        out += json.loads(path.read_text()).get("ignore", [])
    return out


def ignored(ch, rules):
    for r in rules:
        if r["table"] != ch["table"] or r.get("change", "any") not in ("any", ch["change"]):
            continue
        if not r.get("columns") or (ch["change"] == "update" and set(ch["columns"]) <= set(r["columns"])):
            return True
    return False


class Snapshots:
    def __init__(self, before, after):
        self.db = sqlite3.connect("file::memory:", uri=True)
        self.db.row_factory = sqlite3.Row
        self.db.execute("attach database ? as before", (f"file:{before}?mode=ro",))
        self.db.execute("attach database ? as after", (f"file:{after}?mode=ro",))
        rules = ignore_list()
        self.changes = [c for c in dbdiff.diff(before, after, max_rows=50) if not ignored(c, rules)]

    def rows(self, sql, *params):
        return [dict(r) for r in self.db.execute(sql, params)]

    def value(self, sql, *params):
        row = self.db.execute(sql, params).fetchone()
        return row[0] if row else None


def describe(ch):
    return f"{ch['change']} {ch['table']} {ch.get('key') or {'id': ch.get('row', {}).get('id')}}"


def grade(task, before, after):
    return grade_file(config.tasks_dir() / task / "verify.py", before, after)


def grade_file(path, before, after):
    """Grades with the `verify.py` at `path`."""
    try:
        spec = importlib.util.spec_from_file_location("verify_task", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out = mod.verify(Snapshots(before, after))
        core = {k: bool(v) for k, v in out["core"].items()}
        conv = {k: bool(v) for k, v in out["conventions"].items()}
        extra = [x if isinstance(x, str) else describe(x) for x in out["unexpected"]]
    except Exception as e:
        return dict(score=None, error=f"verify.py: {type(e).__name__}: {e}")
    if not core:
        return dict(score=None, error="verify.py returned no core check")
    core_ok = all(core.values())
    leaves = {"core": core_ok, **conv, "nothing_else": not extra}
    score = max(0.0, (1 + sum(conv.values())) / (1 + len(conv)) - (EXTRA_PENALTY if extra else 0)) if core_ok else 0.0
    return dict(score=round(score, 3), success=all(leaves.values()), leaves=leaves, core=core, unexpected=extra[:10])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--task", required=True); p.add_argument("--before", required=True); p.add_argument("--after", required=True)
    a = p.parse_args()
    out = grade(a.task, a.before, a.after)
    print(json.dumps(out, indent=1))
    sys.exit(2 if out["score"] is None else 0)


if __name__ == "__main__":
    main()
