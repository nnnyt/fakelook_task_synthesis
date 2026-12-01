"""Start and stop isolated Fakelook instances (rootless podman).

    python3 -m synth.env up   --name <instance> [--seed <seed.db>]
    python3 -m synth.env down --name <instance>
    python3 -m synth.env list

An instance is one container with its own database. `--seed` starts it from a modified
copy of the base database (a "world"); without it, the instance starts from the base world.
"""
import argparse, json, shutil, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path
from . import config


def podman(*args, check=True):
    r = subprocess.run(["podman", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"podman {' '.join(args[:3])} failed: {r.stderr.strip()[-500:]}")
    return r


def info(name):
    path = config.WORK / name / "instance.json"
    if not path.exists():
        raise SystemExit(f"No instance named {name}. Start it with: python3 -m synth.env up --name {name}")
    return json.loads(path.read_text())


def instances():
    return [json.loads(p.read_text()) for p in sorted(config.WORK.glob("*/instance.json"))]


def ensure_image():
    if podman("image", "exists", config.IMAGE, check=False).returncode == 0:
        return
    print("Loading the Fakelook image (first time on this machine, takes a few minutes)...", flush=True)
    for tar in config.IMAGE_TARS:
        podman("load", "-i", str(tar))


def up(name, seed=None, quiet=False):
    home = config.WORK / name
    if home.exists():
        raise SystemExit(f"Instance {name} exists already. Use it, or run `down` first.")
    ensure_image()
    # Several agents start instances at the same time: take a slot by making its folder, which only one can do.
    (config.WORK / "_slots").mkdir(parents=True, exist_ok=True)
    for slot in range(1, 200):
        try:
            (config.WORK / "_slots" / str(slot)).mkdir()
            break
        except FileExistsError:
            continue
    else:
        raise SystemExit("199 instances are running; stop some with `python3 -m synth.env down`")
    data = home / "data"
    data.mkdir(parents=True)
    (home / "slot").write_text(str(slot))
    world = config.BASE_WORLD
    if seed:
        world = home / "world"
        world.mkdir()
        seed = Path(seed)
        if seed.parent == config.WORK / "_seeds":      # a built world: it is 200 MB, so move it
            shutil.move(seed, world / "seed.db")
        else:
            shutil.copyfile(seed, world / "seed.db")
        shutil.copyfile(config.BASE_WORLD / "schema.sql", world / "schema.sql")
    net, port = f"synth-{name}", 18200 + slot
    podman("network", "create", "--disable-dns", "--subnet", f"10.92.{slot}.0/24", net)
    envs = [x for k, v in config.APP_ENV.items() for x in ("-e", f"{k}={v}")]
    podman("run", "-d", "--name", f"synth-{name}", "--network", f"{net}:ip=10.92.{slot}.10",
           "-v", f"{data}:/alloc/data", "-v", f"{world}:/interview/world:ro", *envs,
           "-p", f"127.0.0.1:{port}:3003", config.IMAGE)
    meta = dict(name=name, slot=slot, mcp_url=f"http://127.0.0.1:{port}/mcp",
                db=str(data / "current.sqlite"), baseline=str(data / "baseline.sqlite"),
                seed=str(world / "seed.db"))
    deadline = time.time() + 240
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while time.time() < deadline:
        if (data / "ready").exists():
            try:
                opener.open(urllib.request.Request(meta["mcp_url"], data=b"{}", headers={"Content-Type": "application/json"}), timeout=3)
                break
            except urllib.error.HTTPError:
                break                       # the MCP server answers, even if with an error
            except Exception:
                pass
        time.sleep(1)
    else:
        logs = podman("logs", "--tail", "20", f"synth-{name}", check=False)
        down(name, quiet=True)
        raise SystemExit("The instance did not become ready in 240 s.\n" + logs.stdout[-1500:] + logs.stderr[-1500:])
    (home / "instance.json").write_text(json.dumps(meta, indent=1))
    if not quiet:
        print(json.dumps(meta, indent=1))
    return meta


def down(name, quiet=False):
    podman("rm", "-f", f"synth-{name}", check=False)
    podman("network", "rm", "-f", f"synth-{name}", check=False)
    home = config.WORK / name
    if (home / "slot").exists():
        try:
            (config.WORK / "_slots" / (home / "slot").read_text()).rmdir()
        except OSError:
            pass
    if home.exists():
        try:
            shutil.rmtree(home)
        except OSError:
            podman("unshare", "rm", "-rf", str(home), check=False)
    if not quiet:
        print(f"Instance {name} removed.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("up"); u.add_argument("--name", required=True); u.add_argument("--seed")
    d = sub.add_parser("down"); d.add_argument("--name", required=True)
    sub.add_parser("list")
    a = p.parse_args()
    if a.cmd == "up":
        up(a.name, a.seed)
    elif a.cmd == "down":
        down(a.name)
    else:
        for i in instances():
            print(i["name"], i["mcp_url"])


if __name__ == "__main__":
    main()
