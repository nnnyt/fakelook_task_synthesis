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
load it from the delivered package).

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

## What is verified, and what is not

Verified on 2026-12-08 on an EC2 machine (Ubuntu 26.04, 4 CPUs, 15 GB) with Docker 29.10.1,
Compose v5.8.1 and Harbor 0.28.0, with the default Docker environment (`-e docker`).

| Step | State |
| --- | --- |
| The exported files, outside Harbor: the service image built and run with podman; `solution/` and `tests/` run against it from outside (one task) | verified: doing nothing scored 0, the reference solution 1.0, the `naive` variant 0.5; a snapshot request without the token was refused |
| Harbor reads the task folder and `task.toml` | verified |
| Harbor builds both images through Compose: the agent's, and the service with the task's world | verified, all 44 tasks |
| Harbor starts the containers; `main` waits for the healthcheck of `fakelook` and resolves the host name `fakelook` | verified, all 44 tasks (under Docker; the earlier failure was rootless podman on the development machine) |
| The oracle runs `solution/solve.sh` in the agent's container and reaches `http://fakelook:3003/mcp` | verified, all 44 tasks; no tool call returned an error |
| The verifier runs `tests/test.sh`, reaches `http://fakelook:8099` and writes the reward | verified: `harbor run -p harbor -a oracle -n 4` gave 44 trials, 0 exceptions, every reward 1.0 (14.5 minutes) |
| Under Harbor, the reward separates solutions (`final-t001`) | verified: `nop` 0.0, oracle 1.0, the `naive` variant (`solve.py variant-naive`) 0.5 |
| Isolation (`final-t001`, the task's Compose file brought up by hand) | verified: from `main`, `/before` and `/after` on port 8099 answer 403 without the token; `/solution`, `/tests` and `/task` do not exist in `main` |
| A model agent receives the MCP server of `task.toml` | **not verified**: it needs an agent with an API key (`harbor run -p harbor -a <agent> -m <model>`) |

What to check first when a run fails on another machine:

- the Compose healthcheck of `fakelook` (`test -f /alloc/data/ready`) and `main`'s
  `depends_on: condition: service_healthy`;
- that `main` resolves the host name `fakelook`;
- that the Fakelook image can bind its ports in the Compose network;
- the time the service needs to start (the build writes a 200 MB database; the start
  takes 10 to 30 seconds).

One fault that the run under Harbor showed is already fixed: Harbor passes the task's
Compose file twice, and podman-compose then doubled the list form of the healthcheck;
it is now written as one string.
