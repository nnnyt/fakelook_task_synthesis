"""Fetches the database before and after from the service, grades with verify.py, writes the reward."""
import json, os, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
out = os.environ.get("VERIFIER_DIR", "/logs/verifier")
os.makedirs(out, exist_ok=True)


def finish(result):
    score = result.get("score") or 0
    json.dump(result, open(os.path.join(out, "grade.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(out, "reward.txt"), "w").write(f"{score}\n")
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
