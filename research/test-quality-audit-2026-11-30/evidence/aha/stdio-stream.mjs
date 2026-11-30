import assert from "node:assert/strict";
import { PassThrough, Writable } from "node:stream";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

const [root, event] = process.argv.slice(2);
assert.ok(["end", "error"].includes(event));
const from = (file) => pathToFileURL(resolve(root, "clients/typescript", file));
const { aha } = await import(from("aha-mcp.ts"));
const { connectStdio, AhaMcpError } = await import(from("transports/stdio.ts"));
const output = new PassThrough();
const names = ["aha_capabilities", "analyse_failure_trajectory", "analyse_failures",
  "overview", "search", "show", "status", "workspace_conflicts", "workspace_size", "workspace_verify"];
let statusCalls = 0;
const input = new Writable({
  write(chunk, _encoding, done) {
    const request = JSON.parse(chunk.toString());
    const reply = (result) => queueMicrotask(() => {
      output.write(JSON.stringify({ jsonrpc: "2.0", id: request.id, result }) + "\n");
    });
    const content = (value) => ({ content: [{ type: "text", text: JSON.stringify(value) }] });
    if (request.method === "initialize") {
      reply({ protocolVersion: "2024-11-05" });
    } else if (request.method === "tools/list") {
      reply({ tools: names.map((name) => ({ name })) });
    } else if (request.params?.name === "aha_capabilities") {
      reply(content({ schema: "aha.mcp.v2", http_schema: "aha.http.v2", tools: names,
        required_features: ["read-only-v1", "strict-input-v1", "structured-errors-v1"] }));
    } else if (request.params?.name === "status") {
      statusCalls++;
      if (statusCalls === 1) reply(content({ sessions: 17 }));
    }
    done();
  },
});
const tools = aha(await connectStdio(input, output));
const first = await tools.status();
assert.equal(first.sessions, 17);
const results = Promise.allSettled([tools.status(), tools.status()]);
assert.equal(statusCalls, 3);
if (event === "end") output.end();
else output.destroy(Object.assign(new Error("controlled read failure"), { code: "EIO" }));
const settled = await results;
const received = settled.map((entry) => entry.status === "rejected"
  ? { name: entry.reason.name, code: entry.reason.code, typed: entry.reason instanceof AhaMcpError }
  : { unexpectedValue: entry.value });
console.log(JSON.stringify({ event, first, pendingCalls: 2, received }));
assert.deepEqual(received.map(({ code, typed }) => ({ code, typed })),
  Array.from({ length: 2 }, () => ({ code: "transport_closed", typed: true })));
