"""The reference solution: the tool calls of calls.json, in order. `$id<n>` in an argument is the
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
    m = re.search(r"\bID:?\s*\"?(\d+)", text, re.I) or re.search(r'"id":\s*"?(\d+)', text)
    if m:
        ids[f"$id{i}"] = m.group(1)
    print(("ok   " if ok else "ERROR"), call["tool"], text[:160].replace("\n", " "))
    if not ok:
        sys.exit(1)
print("Done.")
