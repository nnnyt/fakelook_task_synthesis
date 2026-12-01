export const meta = {
  name: 'convention-task-synthesis',
  description: 'Write the worlds and tasks that synth.sample planned: one agent per world, then one agent per task, twins after their originals',
  whenToUse: 'After `python3 -m synth.sample new`. args: {repo, worlds: ["w01a","w01b"], tasks: ["w01a-t1", ...], model?: "sonnet"}',
  phases: [
    { title: 'Worlds', detail: 'one agent per world; the b world of a pair after its a world' },
    { title: 'Tasks', detail: 'one agent per task; the task of a b world after its twin' },
  ],
}

// NOT RUN YET. Before a real run: do not trust an agent's `ok`. After each task agent, run
// `python3 -m synth.accept --task <id>` from the orchestrator and read accept.json (see
// docs/BUILD_LOG.md, F5).
//
// NOT RUN YET. The first worlds and tasks were dispatched by hand with the same prompts
// (docs/BUILD_LOG.md). The script follows the workflow of the other project
// (task_synthesis/workflows/apps.js); check it on a small args before a large run.
//
// args: {repo, worlds: [...], tasks: [...], model?: 'sonnet'}
const A = args
const ask = (prompt, opts) => agent(prompt, { ...opts, ...(A.model ? { model: A.model } : {}) })
const COMMON = `Work in the repository ${A.repo} (run every command from its root). Do not read docs/. Do not edit programs in synth/; when a program is wrong or lacks something you need, work around it if you can and report it.`
const SKILL = (name, argv) => `Read stages/${name}.md and follow it with ${argv}.`
const DONE = { type: 'object', properties: { ok: { type: 'boolean' }, summary: { type: 'string' } }, required: ['ok', 'summary'] }

// A pair is w01a and w01b: b copies a's patch and changes only the values, so a goes first.
const base = id => id.replace(/b(?=$|-)/, 'a')
const isTwin = id => base(id) !== id
const world = id => ask(`${COMMON}\n${SKILL('4-write-world', `world=${id}`)}\nWrite only files in worlds/${id}/. If worlds/${id}/check.json exists and says ok, the world is done: change nothing and return at once.\nReturn ok true when \`python3 -m synth.world check --world ${id}\` passed.`,
  { label: `world:${id}`, phase: 'Worlds', schema: DONE })
const task = id => ask(`${COMMON}\n${SKILL('5-write-task', `task=${id}`)}\nWrite only files in tasks/${id}/. If tasks/${id}/accept.json exists, the task is done: change nothing and return at once.\nReturn ok true when the task was ACCEPTED.`,
  { label: `task:${id}`, phase: 'Tasks', schema: DONE })

// Worlds: every a world at once, each b world after its a world.
const firsts = A.worlds.filter(w => !isTwin(w))
const worldDone = {}
for (const w of firsts) worldDone[w] = world(w)
for (const w of A.worlds.filter(isTwin)) worldDone[w] = (worldDone[base(w)] || Promise.resolve()).then(() => world(w))

// Tasks: after their world; the task of a b world also after its twin.
const worldOf = t => t.split('-')[0]
const taskDone = {}
for (const t of A.tasks.filter(t => !isTwin(t))) taskDone[t] = worldDone[worldOf(t)].then(r => (r && r.ok ? task(t) : { ok: false, summary: 'its world failed' }))
for (const t of A.tasks.filter(isTwin)) taskDone[t] = Promise.all([worldDone[worldOf(t)], taskDone[base(t)] || Promise.resolve()]).then(([r]) => (r && r.ok ? task(t) : { ok: false, summary: 'its world failed' }))

const worlds = {}, tasks = {}
for (const w of A.worlds) worlds[w] = await worldDone[w]
for (const t of A.tasks) tasks[t] = await taskDone[t]
return { worlds, tasks }
