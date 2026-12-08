export const meta = {
  name: 'run-batch',
  description: 'Bring every unfinished task of the current run through write (with acceptance), trial and review, a fixed number at a time',
  whenToUse: 'After `python3 -m synth.sample tasks`: runs steps 4 to 7 of RUNNING.md for the sampled specs. Can be started again at any time; it goes on from what is on disk.',
  phases: [
    { title: 'Plan', detail: 'clear interrupted drafts, list the next step of each task' },
    { title: 'Write', detail: 'one fresh agent per task: stages/4-write-task.md (ends with the acceptance program)' },
    { title: 'Try', detail: 'the representative model attempts the task through the tools' },
    { title: 'Record', detail: 'grade and store the attempt' },
    { title: 'Review', detail: 'one fresh agent per task: stages/7-review-task.md' },
  ],
}

// args: {tasks: "t001-t050" (optional: only these), width: 10, author: "opus", solver: "haiku", runner: "sonnet"}
// author writes and reviews; solver makes the attempt; runner only runs the programs between the agent stages.
const A = args || {}
const WIDTH = A.width || 10
const AUTHOR = A.author
const SOLVER = A.solver || 'haiku'
const RUNNER = A.runner || 'sonnet'
const ONLY = A.tasks ? ` --tasks ${A.tasks}` : ''

const PLAN_SCHEMA = {
  type: 'object',
  properties: { tasks: { type: 'array', items: { type: 'object', properties: { task: { type: 'string' }, step: { type: 'string' } }, required: ['task', 'step'] } } },
  required: ['tasks'],
}
const START_SCHEMA = { type: 'object', properties: { started: { type: 'boolean' }, prompt: { type: 'string' }, note: { type: 'string' } }, required: ['started'] }
const RECORD_SCHEMA = { type: 'object', properties: { recorded: { type: 'boolean' }, score: { type: 'number' }, note: { type: 'string' } }, required: ['recorded'] }

const run = (label, phaseName, prompt, schema) =>
  agent(`You run programs and report what they print; you write no task file and change nothing else. Run every command from the root of the repository (the folder with RUNNING.md).\n` + prompt,
    { label, phase: phaseName, schema, agentType: 'general-purpose', model: RUNNER, effort: 'low' })

phase('Plan')
const plan = await run('plan', 'Plan',
  `1. Run \`python3 -m synth.sample clear${ONLY}\`.\n2. Run \`python3 -m synth.sample pending${ONLY}\`. It prints one JSON list. Return it, unchanged, as tasks.`, PLAN_SCHEMA)
if (!plan) return { error: 'the plan step returned nothing' }
const items = plan.tasks
log(`${items.length} unfinished tasks: ` + ['write', 'try', 'review'].map(s => `${items.filter(i => i.step === s).length} ${s}`).join(', '))

let stop = false
let fails = 0
const results = []

function nothing(what, task) {
  fails += 1
  log(`${task}: ${what} returned nothing (${fails} in a row)`)
  if (fails >= 3 && !stop) { stop = true; log('Three agents in a row returned nothing (a usage limit, most likely): no new task is started. Start this workflow again later; it goes on from what is on disk.') }
}

async function chain(item) {
  const t = item.task
  let step = item.step
  if (step === 'write') {
    const w = await agent(`Read stages/4-write-task.md and follow it with task=${t}.`, { label: `write ${t}`, phase: 'Write', agentType: 'general-purpose', model: AUTHOR })
    if (!w) { nothing('write', t); return { task: t, end: 'write: no result' } }
    fails = 0
    step = 'try'
  }
  if (step === 'try') {
    // `trial start` itself refuses a task that is not accepted, or whose files changed after its acceptance run.
    const s = await run(`start ${t}`, 'Try',
      `1. Run \`python3 -m synth.env down --name try-${t}\` and ignore what it prints.\n` +
      `2. Run \`python3 -m synth.trial start --task ${t} --name try-${t}\`. When its output begins with "NOT ACCEPTED" or it fails, return started=false with the output as note. Otherwise return started=true and prompt = the complete text it printed, unchanged.`, START_SCHEMA)
    if (!s) { nothing('trial start', t); return { task: t, end: 'trial start: no result' } }
    fails = 0
    if (!s.started || !s.prompt) return { task: t, end: 'not accepted', note: (s.note || '').slice(0, 300) }
    const said = await agent(s.prompt, { label: `try ${t}`, phase: 'Try', agentType: 'general-purpose', model: SOLVER })
    const r = await run(`record ${t}`, 'Record',
      `1. Write the text between the markers below, exactly, to the file /tmp/kimi_synth/report-${t}.txt (create the folder when it is missing).\n` +
      `2. Run \`python3 -m synth.trial finish --task ${t} --name try-${t} --label ${SOLVER} --report-file /tmp/kimi_synth/report-${t}.txt\`.\n` +
      `3. Return recorded=true and the score it printed; when the command fails, recorded=false with its error as note.\n` +
      `<<<REPORT\n${said || '(the solving agent returned nothing)'}\nREPORT>>>`, RECORD_SCHEMA)
    if (!r) { nothing('record', t); return { task: t, end: 'record: no result' } }
    fails = 0
    if (!r.recorded) return { task: t, end: 'trial not recorded', note: (r.note || '').slice(0, 300) }
    step = 'review'
  }
  if (step === 'review') {
    const v = await agent(`Read stages/7-review-task.md and follow it with task=${t}.`, { label: `review ${t}`, phase: 'Review', agentType: 'general-purpose', model: AUTHOR })
    if (!v) { nothing('review', t); return { task: t, end: 'review: no result' } }
    fails = 0
    return { task: t, end: 'reviewed' }
  }
  return { task: t, end: 'nothing to do' }
}

// Always WIDTH tasks under way: when one ends, the next one starts.
let next = 0
async function worker() {
  while (!stop && next < items.length) {
    const item = items[next]
    next += 1
    const out = await chain(item).catch(e => ({ task: item.task, end: 'error: ' + String(e).slice(0, 200) }))
    results.push(out)
    log(`${out.task}: ${out.end}  (${results.length} of ${items.length} ended)`)
  }
}

await parallel(Array.from({ length: WIDTH }, () => () => worker()))
const counts = {}
for (const r of results) counts[r.end.split(':')[0]] = (counts[r.end.split(':')[0]] || 0) + 1
return { ended: results.length, of: items.length, stopped_early: stop, counts, not_reviewed: results.filter(r => r.end !== 'reviewed') }
