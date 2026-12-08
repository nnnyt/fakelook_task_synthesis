# Harbor tasks (stage 8)

`python3 -m synth.harbor --kept` writes every task that passed acceptance and was kept in
review as a task in the format of [Harbor](https://harborframework.com), into `harbor/`.
It is a conversion only: it changes nothing in the stages before it.

```
harbor/<run>-<task>/
  instruction.md          what the agent is told: who it works for, the date, the request
  task.toml               limits, the MCP server the agent gets, and what the task is about (k, conventions)
  environment/
    Dockerfile            the agent's container (service `main`): an empty workspace
    docker-compose.yaml   adds the service `fakelook`: the application with this task's world
    fakelook/             builds that service from the Fakelook image; patch.py is applied to its database at build time
  solution/               solve.sh: the reference solution as calls of the MCP tools; variant-*.json: the wrong solutions
  tests/                  test.sh: fetches the database before and after from the service, runs verify.py,
                          writes the score to /logs/verifier/reward.txt and every check to /logs/verifier/grade.json
```

## Running one

You need Harbor, Docker with Compose, and the image
`docker.io/fleet-interview/fakelook:20261119` loaded locally (it is not on a registry;
load it from the Fakelook package, which is not in this repository: see the README).

```bash
docker load -i <package>/images/runtime.tar.gz
docker load -i <package>/images/fakelook.tar.gz
harbor run -p harbor -a oracle -n 4                  # every task; each reward should be 1.0
```

```bash
harbor run -p harbor/<run>-<task> -a oracle          # the reference solution; the reward should be 1.0
harbor run -p harbor/<run>-<task> -a <agent> -m <model>
```

## Isolation

The agent's container holds no file of the task and has no access to the database. It
reaches the application only through the MCP address `http://fakelook:3003/mcp`. The
service gives the two database snapshots only with a token that is in `tests/` (Harbor
copies it in after the agent has finished) and in the service's own image.
