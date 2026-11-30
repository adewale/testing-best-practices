import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

// Run from an installed checkout, or pass its root as the first argument.
const root = pathToFileURL(resolve(process.argv[2] || ".") + "/");
globalThis.fetch = () => { throw Error("Unexpected fetch during import"); };
const { runDailyMaintenance } = await import(new URL("src/maintenance/daily.ts", root));
const { default: statusWorker } = await import(new URL("workers/status.ts", root));

const project = "example/library";
const projectPrefix = "contexts/projects/example__library";
const firstPush = "2026-11-01T09:00:00Z";
const nextPush = "2026-11-05T09:00:00Z";
const firstTodo = "- [ ] Document the first release";
const nextTodo = "- [ ] Document the second release";

class MemoryBucket {
  objects = new Map();
  async get(key) {
    const value = this.objects.get(key);
    return value === undefined ? null : { text: async () => value };
  }
  async put(key, value) {
    this.objects.set(key, value);
  }
  json(key) {
    assert.ok(this.objects.has(key), `Missing fixture object ${key}`);
    return JSON.parse(this.objects.get(key));
  }
}

// Only the HTTP, R2 and clock boundaries are synthetic. Source under root is unchanged.
async function run(bucket, id, day, options = {}) {
  const { listStatus = 200, hasReadme = true, pushedAt = firstPush, todo = firstTodo } = options;
  let rootReads = 0;
  globalThis.fetch = async (input, init) => {
    const url = new URL(input instanceof Request ? input.url : input);
    assert.equal(url.hostname, "api.github.com");
    assert.equal(init?.method ?? "GET", "GET");
    if (url.pathname === "/users/example/repos") {
      return Response.json([{
        name: "library", full_name: project, html_url: "https://example.invalid/library",
        description: "Fixture library", language: "TypeScript", default_branch: "main",
        pushed_at: pushedAt, open_issues_count: 0, fork: false, archived: false,
      }]);
    }
    if (url.pathname === "/search/issues") return Response.json({ items: [] });
    const repoPath = "/repos/" + project + "/contents";
    if (url.pathname === repoPath) {
      rootReads++;
      if (listStatus !== 200) return Response.json({ message: "Unavailable" }, { status: listStatus });
      const names = hasReadme ? ["README.md", "LICENSE", "TODO.md"] : ["LICENSE", "TODO.md"];
      return Response.json(names.map(name => ({ name })));
    }
    if (url.pathname === repoPath + "/TODO.md") {
      return Response.json({ content: Buffer.from(todo + "\n").toString("base64") });
    }
    if ([repoPath + "/.github/workflows", repoPath + "/package.json"].includes(url.pathname)) {
      return Response.json({ message: "Not Found" }, { status: 404 });
    }
    throw Error("Unexpected fixture request: " + url.pathname);
  };
  const generatedAt = day + "T12:00:00.000Z";
  Date.now = () => Date.parse(generatedAt);
  const env = { GITHUB_OWNER: "example", MAINTAINERBOT_R2: bucket };
  const report = await runDailyMaintenance(env, { runId: id, generatedAt });
  assert.equal(report.ok, true);
  const response = await statusWorker.fetch(new Request("https://example.invalid/json"), env);
  assert.equal(response.status, 200);
  const published = await response.json();
  assert.equal(published.runId, id);

  return {
    run: id,
    rootReads,
    reused: published.contextSummary.reusedContextBundles.includes(project),
    recommendsReadme: published.recommendations.some(item => item.title === "Add README documentation"),
  };
}

const cache = new MemoryBucket();
const unavailable = await run(cache, "unavailable", "2026-11-02", { listStatus: 503 });
const healthy = await run(cache, "healthy-again", "2026-11-03");
const cold = await run(new MemoryBucket(), "cold-healthy", "2026-11-03");
const absent = await run(new MemoryBucket(), "confirmed-absent", "2026-11-03", { hasReadme: false });
const afterPush = await run(cache, "after-push", "2026-11-06", { pushedAt: nextPush });
assert.equal(unavailable.rootReads, 1);
assert.equal(unavailable.recommendsReadme, true);
assert.equal(healthy.rootReads, 0);
assert.equal(healthy.reused, true);
assert.equal(healthy.recommendsReadme, true);
assert.equal(cold.rootReads, 1);
assert.equal(cold.recommendsReadme, false);
assert.equal(absent.recommendsReadme, true);
assert.equal(afterPush.rootReads, 1);
assert.equal(afterPush.recommendsReadme, false);

const history = new MemoryBucket();
await run(history, "built", "2026-11-02");
const reused = await run(history, "reused", "2026-11-03");
const runKey = "contexts/runs/reused.json";
const saved = history.json(runKey);
const [reference] = saved.projectBundles;
assert.equal(reused.reused, true);
assert.equal(reference.rebuiltThisRun, false);
const before = history.json(reference.r2Key);
assert.equal(before.inputHash, reference.inputHash);
assert.deepEqual(before.openTodos, [firstTodo]);
await run(history, "changed", "2026-11-06", { pushedAt: nextPush, todo: nextTodo });
assert.deepEqual(history.json(runKey), saved);
const followed = history.json(reference.r2Key);
const originalHistory = history.json(projectPrefix + "/history/built.json");
const ownHistoryExists = history.objects.has(projectPrefix + "/history/reused.json");
assert.notEqual(followed.inputHash, reference.inputHash);
assert.deepEqual(followed.openTodos, [nextTodo]);
assert.equal(originalHistory.inputHash, reference.inputHash);
assert.deepEqual(originalHistory.openTodos, [firstTodo]);
assert.equal(ownHistoryExists, false);
console.log(JSON.stringify({
  cache: [unavailable, healthy, cold, absent, afterPush],
  replay: {
    archivedRun: saved.runId, reference, before: before.openTodos, after: followed.openTodos,
    afterHash: followed.inputHash, originalHistoryHash: originalHistory.inputHash, ownHistoryExists,
  },
}, null, 2));
