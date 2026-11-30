import assert from "node:assert/strict";
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, relative } from "node:path";
import { test } from "node:test";
import register from "./extensions/export-to-browser.ts";

for (const command of ["export-to-browser", "export-session-to-browser"]) {
  for (const [supplied, expected] of [
    ['"review.v1/notes draft"', "review.v1/notes draft.html"],
    ["'review.v1/notes draft.htm'", "review.v1/notes draft.htm"],
  ]) {
    test(command + " writes and opens " + expected, async (t) => {
      const cwd = mkdtempSync(join(tmpdir(), "pi-comfort-path-"));
      t.after(() => rmSync(cwd, { recursive: true, force: true }));
      const commands = new Map();
      const handoffs = [];
      register({
        registerCommand: (name, spec) => commands.set(name, spec.handler),
        exec: async (_opener, args) => {
          // Record the file visible at handoff. No desktop program is launched.
          const filename = args.at(-1);
          handoffs.push({
            filename: relative(cwd, filename),
            containsReply: existsSync(filename) && readFileSync(filename, "utf8").includes("The ferry leaves at noon."),
          });
          return { code: 0 };
        },
      });
      await commands.get(command)(supplied, {
        cwd,
        hasUI: false,
        waitForIdle: async () => {},
        sessionManager: {
          getSessionId: () => "ferry-1",
          getBranch: () => [
            { type: "message", message: { role: "user", content: [{ type: "text", text: "When does the ferry leave?" }] } },
            { type: "message", message: { role: "assistant", content: [{ type: "text", text: "The ferry leaves at noon." }] } },
          ],
        },
      });
      assert.deepEqual(handoffs, [{ filename: expected, containsReply: true }]);
      assert.ok(readFileSync(join(cwd, expected), "utf8").includes("The ferry leaves at noon."));
    });
  }
}
