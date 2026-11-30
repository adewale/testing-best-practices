// Node 24. Run directly, optionally passing the path to the pinned checkout.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import { extname, resolve, sep } from "node:path";
import { DatabaseSync } from "node:sqlite";
import { pathToFileURL } from "node:url";

const root = process.argv[2]
  ? pathToFileURL(resolve(process.argv[2]) + sep)
  : new URL("../../../sources/demoscene/", import.meta.url);
const binding = new URL("./sqlite-binding.mjs", import.meta.url).href;
const bindings = new Set(["drizzle-orm", "drizzle-orm/d1", "drizzle-orm/sqlite-core", "jsonc-parser", "smol-toml"]);
registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL?.startsWith(root.href)) {
      if (bindings.has(specifier)) return { url: binding, shortCircuit: true };
      if (specifier.startsWith(".") && !extname(specifier)) {
        return next(specifier + ".ts", context);
      }
    }
    return next(specifier, context);
  },
});
globalThis.fetch = () => { throw new Error("Unexpected network call"); };
const { runScheduledSync } = await import(new URL("src/scheduled.ts", root));
const { TEAM_MEMBERS } = await import(new URL("src/config/repositories.ts", root));
const roster = TEAM_MEMBERS.map((member) => member.login);
const firstOwner = roster[0];
assert.equal(roster.length, 11);
assert.equal(firstOwner, "craigsdennis");
const firstTick = Date.parse("2026-11-25T12:00:00Z");
const nextTick = Date.parse("2026-11-26T12:00:00Z");

function fixture(rejectFirst) {
  const db = new DatabaseSync(":memory:");
  for (const name of ["0005_sync_runs.sql", "0006_sync_operations.sql", "0007_queue_coordination.sql"]) {
    db.exec(readFileSync(new URL("migrations/" + name, root), "utf8"));
  }
  const attempts = [];
  const accepted = [];
  const env = {
    DB: db,
    QUEUE_SYNC_ENABLED: "true",
    OWNER_QUEUE: {
      async send(message) {
        attempts.push(message.owner);
        if (rejectFirst && attempts.length === 1) throw new Error("Queue unavailable before acceptance");
        accepted.push(message.owner);
      },
    },
    REPO_QUEUE: { async send() { throw new Error("Unexpected repository queue send"); } },
  };
  const trigger = (scheduledAt) => runScheduledSync({ cron: "0 12 * * *", env, scheduledAt });
  function observe(label) {
    const runs = db.prepare(`
      SELECT r.id, r.planned_owner_count AS planned, r.status, p.status AS planPhase,
             (SELECT COUNT(*) FROM sync_run_jobs j WHERE j.run_id = CAST(r.id AS TEXT)) AS savedJobs
      FROM sync_runs r JOIN sync_run_phases p ON p.run_id = CAST(r.id AS TEXT) AND p.phase = 'plan'
      ORDER BY r.id`).all().map((row) => ({ ...row }));
    const firstOwnerRows = db.prepare(`
      SELECT run_id AS run, status, attempt_count AS consumerAttempts
      FROM sync_run_jobs WHERE owner = ? ORDER BY id`).all(firstOwner).map((row) => ({ ...row }));
    const data = {
      label, runs, firstOwnerRows,
      queueAttempts: attempts.length,
      acceptedMessages: accepted.length,
      firstOwnerAccepted: accepted.includes(firstOwner),
    };
    console.log(JSON.stringify(data));
    return data;
  }
  return { db, trigger, attempts, accepted, observe };
}

const control = fixture(false);
await control.trigger(firstTick);
const healthy = control.observe("healthy send");
assert.deepEqual(control.accepted, roster);
assert.equal(healthy.runs[0].savedJobs, 11);
await control.trigger(firstTick);
const duplicate = control.observe("repeat completed planning");
assert.equal(duplicate.runs.length, 1);
assert.deepEqual(control.accepted, roster);
assert.equal(duplicate.queueAttempts, 11);
control.db.close();

const failed = fixture(true);
await assert.rejects(failed.trigger(firstTick), /Queue unavailable before acceptance/);
const stranded = failed.observe("send rejected");
assert.equal(stranded.runs.length, 1);
assert.equal(stranded.runs[0].planned, 11);
assert.equal(stranded.runs[0].savedJobs, 1);
assert.equal(stranded.runs[0].planPhase, "succeeded");
assert.deepEqual(stranded.firstOwnerRows, [{ run: "1", status: "queued", consumerAttempts: 0 }]);
assert.equal(stranded.acceptedMessages, 0);

await failed.trigger(firstTick);
const retry = failed.observe("same event, queue restored");
assert.deepEqual(retry.runs, stranded.runs);
assert.equal(retry.queueAttempts, 1);
assert.equal(retry.acceptedMessages, 0);

await failed.trigger(nextTick);
const later = failed.observe("next daily event, queue restored");
assert.equal(later.runs.length, 2);
assert.deepEqual(later.runs.map((run) => run.savedJobs), [1, 10]);
assert.deepEqual(later.firstOwnerRows, stranded.firstOwnerRows);
assert.deepEqual(failed.accepted, roster.slice(1));
assert.equal(later.firstOwnerAccepted, false);
failed.db.close();
console.log("Control and interrupted planner observations reproduced.");
