import assert from "node:assert/strict";
import { resolve } from "node:path";
import { setImmediate as nextTurn } from "node:timers/promises";
import { pathToFileURL } from "node:url";

// Run from the pinned checkout, using its installed dependencies and tsx.
const source = (name) => pathToFileURL(resolve("src", name)).href;
const { runWorkflow } = await import(source("workflow.ts"));
const { WorkflowAgent } = await import(source("agent.ts"));
const { createWorkflowTool } = await import(source("workflow-tool.ts"));

const header = "export const meta = { name: 'fixture', description: 'Local lifecycle check' };";

async function budgetTrace(submitTogether, tokenBudget) {
  const script = header + `
    const first = () => agent("first", { label: "first" });
    const second = () => agent("second", { label: "second" });
    const results = args.together
      ? await parallel([first, second])
      : [await first(), ...(await parallel([second]))];
    return { results, spent: budget.spent(), remaining: budget.remaining() };`;
  const events = [];
  const run = await runWorkflow(script, {
    args: { together: submitTogether },
    concurrency: 1,
    tokenBudget,
    agent: { async run() { return "x"; } },
    onAgentStart({ prompt }) { events.push("start " + prompt); },
    onAgentEnd({ label }) { events.push("end " + label); },
  });
  return { events, agentCount: run.agentCount, ...run.result, logs: run.logs };
}

async function pipelineTrace(waitForBoth) {
  const script = header + `
    const quick = agent("quick", { label: "quick" });
    const stages = pipeline(["sample"],
      () => agent("first", { label: "first" }),
      () => agent("second", { label: "second" }));
    return args.waitForBoth
      ? await Promise.all([quick, stages])
      : await Promise.race([quick, stages]);`;
  const first = { start: Promise.withResolvers(), result: Promise.withResolvers() };
  const second = { start: Promise.withResolvers(), result: Promise.withResolvers() };
  const events = [];
  const originalRun = WorkflowAgent.prototype.run;
  let summary;
  try {
    // The Pi tool constructs WorkflowAgent internally. Replace only its external session run.
    WorkflowAgent.prototype.run = async function (prompt) {
      events.push("runner started " + prompt);
      if (prompt === "quick") return "quick";
      const stage = { first, second }[prompt];
      stage.start.resolve();
      const value = await stage.result.promise;
      events.push("runner ended " + prompt);
      return value;
    };
    const tool = createWorkflowTool({ concurrency: 2 });
    const execution = tool.execute("local", { script, args: { waitForBoth } }, undefined, (update) => {
      const status = update.content[0].text.split("\n")[0];
      const rows = update.details.agents.map((row) => row.label + "=" + row.status).join(",");
      events.push(status + " " + rows);
    }, { cwd: process.cwd() }).then((value) => {
      summary = {
        completionText: value.content[0].text.split("\n")[0],
        agentsAtReturn: value.details.agentCount,
        runningAtReturn: value.details.runningCount,
        result: value.details.result,
        rowsAtReturn: value.details.agents.map((row) => row.label + "=" + row.status),
      };
      events.push("tool returned");
    });
    await first.start.promise;
    // Allow all runnable promise continuations to finish while stage one is held.
    await nextTurn();
    first.result.resolve("first");
    await second.start.promise;
    await nextTurn();
    const returnedBeforeSecondEnded = Boolean(summary);
    second.result.resolve("second");
    await execution;
    await nextTurn();
    return { returnedBeforeSecondEnded, ...summary, events };
  } finally {
    WorkflowAgent.prototype.run = originalRun;
  }
}

const serial = await budgetTrace(false, 1);
const sufficient = await budgetTrace(true, 2);
const queued = await budgetTrace(true, 1);
const joined = await pipelineTrace(true);
const raced = await pipelineTrace(false);
console.log(JSON.stringify({ serial, sufficient, queued, joined, raced }, null, 2));

assert.equal(serial.agentCount, 1);
assert.equal(serial.spent, 1);
assert.deepEqual(Array.from(serial.results), ["x", null]);
assert.equal(sufficient.agentCount, 2);
assert.equal(sufficient.spent, 2);
assert.deepEqual(Array.from(sufficient.results), ["x", "x"]);
assert.equal(joined.returnedBeforeSecondEnded, false);
assert.equal(joined.runningAtReturn, 0);
assert.deepEqual(joined.rowsAtReturn, ["quick=done", "first=done", "second=done"]);
console.log("PASS controls: serial exhaustion, sufficient queued budget, fully joined pipeline");

const budgetOK = queued.agentCount === 1 && queued.spent === 1;
const pipelineOK = !raced.returnedBeforeSecondEnded && raced.runningAtReturn === 0;
console.log((budgetOK ? "PASS" : "FAIL") + " exhausted budget blocks the next queued start");
console.log((pipelineOK ? "PASS" : "FAIL") + " a completed tool has no running pipeline stage");
process.exitCode = budgetOK && pipelineOK ? 0 : 1;
