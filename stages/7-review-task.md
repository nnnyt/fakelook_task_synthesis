---
name: 7-review-task
description: Task synthesis, stage 7. Review one accepted task with the record of a model's attempt as evidence, and decide whether the task has a fault - an unfair grader, evidence out of reach, an unclear or leaking request. Arguments - task=<task id>.
---

# Review a task

A task passed the acceptance program: its files are complete, a path leads from its
request to the precedents, its reference solution scores 1.0 and its wrong variants fail
what they should. That the evidence can be reached is settled there, by design. The
program cannot see what its author did not foresee: a grader that is unfair to a correct
answer nobody thought of, a request that reads differently to someone who did not write
it, one item that gives the answer away, data of the environment that gets in the way.

A model has now tried the task once, through the tools only, without knowing any of
this. Its attempt is your evidence. **You do not judge the model, and its score decides
nothing.** A low score is no fault of the task when the model did not look; a full score
is no proof that the task is good. You ask one thing: does what happened show a fault of
the task? You did not write the task, and you owe its author nothing.

**Arguments** (`key=value`):

- `task`: the task id, for example `t007`.

Run every command from the root of the repository. `<run>` is the one line of
`runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- In `runs/<run>/tasks/<task>/`:
  - `instruction.md`: all that the solving agent was told;
  - `spec.json`: the conventions the task grades (`says`, `applies_to`, `naive`);
  - `verify.py`: the grader; `notes.md`: what the author says is correct, and their
    doubts; `patch.py` and `evidence.json`: the history and where it can be read;
  - `trials/*.json`: one record for each attempt:
    - `score`, `leaves` (each leaf passed or not), `core` (each check of the business
      goal), `unexpected` (the changes the grader counted as faults);
    - `calls`: every tool call in order, with its arguments and what came back
      (`characters` is the full length; over 100,000 the agent got only the first
      part; a long result is shortened in the record);
    - `changes`: every row the attempt changed;
    - `conventions`: for each convention, whether the attempt followed it, and how many
      of its precedents were in the results the agent got (`precedents_seen`,
      `items_that_differ`, `cut_off`);
    - `report`: the agent's last message.

## 2. Go through the attempt

Follow the calls in order and say for yourself what the agent knew at each point. Then
answer these questions. For each one, look at the record first, and at the world when
the record is not enough (section 3).

**The grader**

1. For every leaf that failed and every change in `unexpected`: is what the agent did
   really wrong for this request? Read `changes`. When a careful colleague would call
   the result correct (another correct time, a courteous extra mail, a field that
   nothing fixes), the grader is unfair.
2. For every leaf that passed: did it pass for the right reason? A convention leaf that
   passes although the agent did what `naive` describes means that the grader does not
   test the convention.
3. Did a core check fail because the request can be read in two ways, or because a fact
   it needs cannot be looked up? Then the request is at fault, not the agent.

**The evidence**

4. For every convention the attempt did not follow, take `precedents_seen`:
   - 3 or more: the evidence was in front of the agent. Check `items_that_differ` and
     the results themselves: did it also see items of the same kind, from the base
     data, that do it another way? Then the history has two readings.
   - fewer than 3: the agent did not get to the precedents. That alone is no fault:
     the task promises one way from the request to the precedents (`discovery` in
     `solutions.json`), not that every way arrives. Compare the agent's way with it.
     - When the agent never looked at the past of this kind of work, that is the
       agent's doing.
     - When the agent took the plain look that the request's own wording leads to (the
       tool's default arguments, a search for the words the request or its mail uses)
       and the precedents were not in what came back, while the author's path gets
       there only with a word or an argument that the request does not suggest, the
       evidence is out of reach. Repeat both looks in the world to be sure.
5. For every convention the attempt followed with fewer than 3 precedents seen: where
   did it get the answer? When the request, a text of `patch.py` or the item it worked
   on gave it away, the convention is no longer implicit.

6. Is there one past item that the business goal itself sends every agent to (the card
   to take an address from, the last round to take the recipients from, the item to
   change), and does that item show what a convention decides? Then an agent that
   copies it scores on that convention without seeing that it is a convention, also
   when this attempt happened to read more. Check it in `patch.py` and in the calls,
   whatever the score was.

**The request**

7. Does the instruction read as a colleague would write it, and does it leave open
   exactly what the conventions decide?
8. Did a tool fail, or return something misleading, in a way that the task's own data
   caused?

## 3. Look at the world when you need to

```bash
python3 -m synth.world build --task <task>                      # the last line is the path of the built database
python3 -m synth.env up --name <task>-review --seed <that path>
```

Call the read tools as the agent did, and in the ways you think a reasonable agent
would. Use this to settle a question of section 2, for example whether a look of the
last two weeks shows the precedents. Do not solve the task again. Stop the instance.

## 4. Decide and write

`runs/<run>/tasks/<task>/review.json`:

```json
{
  "verdict": "keep",
  "reason": "one sentence",
  "findings": [
    {"question": 4, "about": "meeting_start_offset",
     "saw": "calls 3 and 4 list the calendar of 21 October only; no call reads a past week",
     "means": "the agent did not look; the evidence is reachable: a list of the last week returns 4 Engineering meetings",
     "fault": "none"}
  ],
  "stage_to_repair": null
}
```

- `verdict`: `keep` or `reject`.
- Reject only for a fault of the task that you can show: a call, a row, a line of
  `verify.py`. "It seems hard" and "the model failed" are no reasons.
- `findings`: one entry for each thing you checked that matters, also when it shows no
  fault. `fault` is `grader`, `evidence`, `request`, `leak` or `none`. `saw` is what
  the record or the world shows; `means` is your reading of it.
- A fault that makes a correct answer lose points, or a convention impossible to find,
  or no longer implicit (questions 5 and 6: `leak`), is a reason to reject. A weakness that does not change any
  score (an awkward sentence) is a finding with `verdict: keep`.
- `stage_to_repair`: for a reject, the stage whose skill or check should have prevented
  the fault: `explore`, `rules`, `sampling` or `write`.

Do not change any other file of the task.

Return: the verdict, the findings that matter, and what you would tell the author.
