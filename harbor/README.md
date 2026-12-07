# Harbor tasks

Each folder is one task in the format of [Harbor](https://harborframework.com): the
tasks of runs `v5` and `v6` that passed acceptance and were kept in review, written by
`python3 -m synth.harbor --kept`.

```
<run>-<task>/
  instruction.md          what the agent is told: who it works for, the date, the request
  task.toml               limits, the MCP server the agent gets, and what the task is about (k, conventions)
  environment/
    Dockerfile            the agent's container (service `main`): an empty workspace
    docker-compose.yaml   adds the service `fakelook`: the application with this task's world
    fakelook/             builds that service from the Fakelook image; patch.py is applied to its database at build time
  solution/               solve.sh: the reference solution as calls of the MCP tools; variant-*.json: the wrong solutions
  tests/                  test.sh: fetches the database before and after from the service, runs verify.py,
                          writes the score to /logs/verifier/reward.txt and every leaf to /logs/verifier/grade.json
```

**What you need**: Harbor, Docker with Compose, and the image
`docker.io/fleet-interview/fakelook:20261119` loaded locally (it is not on a registry;
load it from the delivered package).

```bash
harbor run -p harbor/v6-t004 -a oracle          # the reference solution; the reward should be 1.0
harbor run -p harbor/v6-t004 -a <agent> -m <model>
```

**Isolation.** The agent's container holds no file of the task and has no access to the
database. It reaches the application only through the MCP address
`http://fakelook:3003/mcp`. The service gives the two database snapshots only with a
token that is in `tests/` (Harbor copies it in after the agent has finished) and in the
service's own image.

**The score** (`reward.txt`): 0 when the business goal fails; otherwise
(1 + conventions followed) / (1 + k); minus 0.1 when the attempt made a change that a
correct solution does not make. `grade.json` has every check.

**What was verified, and what was not.** For `v6-t004` the service image was built and
run with podman, and the files of `solution/` and `tests/` were run against it from
outside: doing nothing scored 0, the reference solution 1.0, the `naive` variant 0.5,
and a snapshot request without the token was refused. **No task has been run through
Harbor itself yet**: Harbor and Docker Compose are not installed on the machine these
were made on. The first run under Harbor may need small changes (the Compose
healthcheck, how the agent's container resolves `fakelook`).
