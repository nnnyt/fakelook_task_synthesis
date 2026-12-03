"""Paths and constants. Override with environment variables when the layout differs."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# The delivered environment package (images/ and candidate_hh/); it is not part of this repo.
PACKAGE = Path(os.environ.get("FAKELOOK_PACKAGE", "/fs/ess/PAA0201/yuting/kimi_interview/笔试题目及说明_hh"))
APP_SRC = PACKAGE / "candidate_hh" / "environments" / "fakelook"
BASE_WORLD = APP_SRC / "interview-world"          # seed.db + schema.sql
IMAGE = "docker.io/fleet-interview/fakelook:20261119"
IMAGE_TARS = [PACKAGE / "images" / "runtime.tar.gz", PACKAGE / "images" / "fakelook.tar.gz"]
# Instance data must be on a local disk: SQLite on a network file system is slow and unsafe.
WORK = Path(os.environ.get("SYNTH_WORK", "/tmp/kimi_synth"))
APP_ENV = {
    "SEED_ROOT": "/alloc/data", "ENV_DB_DIR": "/alloc/data", "CURRENT_DATE": "2025-10-14",
    "LOGGED_IN_NAME": "Deborah Hamilton", "LOGGED_IN_USER": "deborah.hamilton@cultivacore.com",
    "LOGGED_IN_EMAIL": "deborah.hamilton@cultivacore.com", "LOGGED_IN_USER_ID": "24",
    "SNAPSHOT_INTERVAL_MINUTES": "0",
}

ME = dict(id=24, email="deborah.hamilton@cultivacore.com", name="Deborah Hamilton")      # the logged-in user
TODAY = "2025-10-14T00:00:00Z"                                                             # the date inside the application

# What stage 1 writes about the environment: one catalog and one file of recipes per area.
ENV_DIR = REPO / "envs" / "fakelook"
CATALOG = ENV_DIR / "catalog"
RECIPES = ENV_DIR / "recipes"

# Rule sets are versioned: rules/<set>/<rule>.json. A set is not changed after a run used it.
RULES = REPO / "rules"

# What one generation run produces is in runs/<run>/: worlds/, tasks/, run.json. The run that
# the programs work on is named in runs/CURRENT (or SYNTH_RUN).
RUNS = REPO / "runs"


def run_name():
    return os.environ.get("SYNTH_RUN") or (RUNS / "CURRENT").read_text().strip()


def run_dir():
    return RUNS / run_name()


def worlds_dir():
    return run_dir() / "worlds"


def tasks_dir():
    return run_dir() / "tasks"


# One tool result longer than this is cut off for a solving agent (the stock limit of the Kimi
# CLI, MCP_MAX_OUTPUT_CHARS). Every check that reads through the tools cuts at the same place.
TOOL_OUTPUT_LIMIT = int(os.environ.get("SYNTH_TOOL_OUTPUT_LIMIT", 100_000))
