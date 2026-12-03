"""Grade one attempt at a task from two database snapshots.

    python3 -m synth.judge --task <task> --before <baseline.sqlite> --after <current.sqlite>

`tasks/<task>/rubric.json`:

    {"views": {"<name>": "<select ...>"},            temp views; tables are before.<t> and after.<t>
     "core": [{"id": "...", "says": "...", "sql": "<select that returns 1 or 0>"}],
     "conventions": [{"id": "conv:<rule>", "rule": "<rule>", "says": "...", "sql": "..."}],
     "allowed_changes": {"<table>": "insert" | "any"}}

The score is 0 when a core check fails. Otherwise each convention is one leaf, and
`no_collateral` is one more leaf; the core counts as one leaf too. `success` is true when
every leaf passes. The leaves are reported also when the core fails.
"""
import argparse, json, sqlite3, sys
from . import config, dbdiff

# Tables the application writes on its own whenever something changes.
LOGS = {"calendar_event_changes", "calendar_changes", "activities", "search_history", "login_activities", "teams_presence"}
# Columns that change when the agent only reads (opening a mail marks its conversation read),
# and the folder counters that the application keeps itself.
# Rows that the application creates by itself the first time an area is read: the to-do area has
# no list in the base data and makes the default one when its lists are listed. A careful agent
# that looks around must not fail "nothing else changed" for it.
ON_FIRST_READ = {"todo_task_lists"}
READ_STATE = {"messages": {"isRead", "lastModifiedDateTime"}, "email_folders": {"isRead"}, "folders": {"unreadItemCount", "totalItemCount", "childFolderCount"}}


def judge(task, before, after):
    try:
        rubric = json.loads((config.tasks_dir() / task / "rubric.json").read_text())
    except (OSError, ValueError) as e:
        return dict(score=None, error=f"rubric.json: {e}")
    db = sqlite3.connect("file::memory:", uri=True)
    db.execute("attach database ? as before", (f"file:{before}?mode=ro",))
    db.execute("attach database ? as after", (f"file:{after}?mode=ro",))
    try:
        for name, sql in rubric.get("views", {}).items():
            db.execute(f'create temp view "{name}" as {sql}')
    except sqlite3.Error as e:
        return dict(score=None, error=f"view: {e}")
    leaves, error = {}, None

    def run(check):
        try:
            row = db.execute(check["sql"]).fetchone()
            return bool(row and row[0])
        except sqlite3.Error as e:
            nonlocal error
            error = f"{check.get('id')}: {e}"
            return False
    core = {c["id"]: run(c) for c in rubric.get("core", [])}
    conv = {c["id"]: run(c) for c in rubric.get("conventions", [])}
    if error:
        return dict(score=None, error=error)
    allowed = rubric.get("allowed_changes", {})
    extra = []
    for ch in dbdiff.diff(before, after, max_rows=5):
        t = ch["table"]
        if t in LOGS:
            continue
        if ch["change"] == "update" and set(ch["columns"]) <= READ_STATE.get(t, set()):
            continue
        if t in ON_FIRST_READ and ch["change"] == "insert" and t not in allowed:
            continue                      # the application made it when the agent only looked
        mode = allowed.get(t)
        if mode == "any" or (mode == "insert" and ch["change"] == "insert"):
            continue
        extra.append(f"{ch['change']} {t} {ch.get('key') or ''}".strip())
    core_ok = bool(core) and all(core.values())
    leaves = {"core": core_ok, **conv, "no_collateral": not extra}
    score = sum(leaves.values()) / len(leaves) if core_ok else 0.0
    return dict(score=round(score, 3), success=all(leaves.values()), leaves=leaves, core=core, collateral=extra[:10])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--task", required=True); p.add_argument("--before", required=True); p.add_argument("--after", required=True)
    a = p.parse_args()
    out = judge(a.task, a.before, a.after)
    print(json.dumps(out, indent=1))
    sys.exit(2 if out["score"] is None else 0)


if __name__ == "__main__":
    main()
