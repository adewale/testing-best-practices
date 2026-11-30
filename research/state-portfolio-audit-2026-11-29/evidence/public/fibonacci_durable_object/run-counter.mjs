import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const [repository, workerd] = process.argv.slice(2);
if (!repository || !workerd) throw new Error("Usage: node run-counter.mjs REPOSITORY WORKERD_BINARY");
const binary = resolve(workerd);
const entry = readFileSync(join(repository, "src/index.ts"));
const hash = createHash("sha1").update("blob " + entry.length + "\0").update(entry).digest("hex");
assert.equal(hash, "3f092ad464d379861d4bf3e63bab3097010a7827");

const scratch = mkdtempSync(join(tmpdir(), "fibonacci-state-witness-"));
try {
  writeFileSync(join(scratch, "worker.mjs"), stripTypeScriptTypes(entry.toString("utf8")));
  copyFileSync(new URL("counter-check.mjs", import.meta.url), join(scratch, "counter-check.mjs"));
  mkdirSync(join(scratch, "storage"));
  const template = readFileSync(new URL("counter.capnp", import.meta.url), "utf8");
  const version = spawnSync(binary, ["--version"], { encoding: "utf8" });
  if (version.error) throw version.error;
  assert.equal(version.status, 0);
  console.log(version.stdout.trim());

  // Each process reopens the same SQLite directory after the preceding process exits.
  for (const [start, end] of [[1, 76], [77, 1475], [1476, 1476]]) {
    const config = template.replace("START_VISIT", String(start)).replace("END_VISIT", String(end));
    writeFileSync(join(scratch, "test.capnp"), config);
    const run = spawnSync(binary, ["test", "test.capnp", "observer"], { cwd: scratch, stdio: "inherit" });
    if (run.error) throw run.error;
    assert.equal(run.status, 0, "workerd test for visits " + start + " through " + end);
  }
} finally {
  rmSync(scratch, { recursive: true, force: true });
}
