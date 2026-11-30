import assert from "node:assert/strict";
import test from "node:test";
import { parseWorkflowScript } from "./src/index.js";

function readPhase(phase: Record<string, unknown>) {
  const header = { name: "example", description: "Metadata only", phases: [phase] };
  const { meta } = parseWorkflowScript("export const meta = " + JSON.stringify(header));
  assert.ok(meta.phases);
  assert.equal(meta.phases.length, 1);
  return meta.phases[0];
}

test("preserves a title alone and distinct optional strings", () => {
  assert.deepEqual(readPhase({ title: "Read" }), { title: "Read" });
  const annotated = { model: "local-model", title: "Read", detail: "Check the agenda" };
  assert.deepEqual(readPhase(annotated), annotated);
});

for (const [field, value] of [["detail", 17], ["model", false]] as const) {
  test("never returns a non-string phase " + field, () => {
    const phase = { title: "Read", [field]: value };
    let result;
    try {
      const header = { name: "example", description: "Metadata only", phases: [phase] };
      result = parseWorkflowScript("export const meta = " + JSON.stringify(header));
    } catch (error) {
      console.log(field, "rejected", String(error));
      assert.ok(error instanceof Error);
      assert.match(error.message, new RegExp(field, "i"));
      return;
    }
    assert.ok(result.meta.phases?.length);
    const actual = result.meta.phases[0][field];
    console.log(field, "returned", typeof actual, JSON.stringify(actual));
    assert.ok(actual === undefined || typeof actual === "string",
      field + " returned a " + typeof actual + " value");
  });
}
