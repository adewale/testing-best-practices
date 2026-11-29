import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { company, fixture } from "./fixture.mjs";

const source = "src/app/contribute/add.tsx";
const f = fixture([source]);
const original = company("lantern-studio", "Lantern Studio");
const revised = { ...original, description: "Revised fixture draft" };
try {
  f.write("editor-boundaries.cjs", readFileSync(new URL("./editor-boundaries.cjs", import.meta.url)));
  await f.require("esbuild").build({
    entryPoints: [join(f.root, source)], outfile: join(f.root, "page.cjs"),
    bundle: true, platform: "node", format: "cjs", jsx: "automatic", packages: "external",
    plugins: [{
      name: "local-view-boundaries",
      setup(build) {
        build.onResolve({ filter: /^(@\/|@tanstack\/react-router$|lucide-react$)/ }, (arg) => {
          if (arg.importer === join(f.root, source)) return { path: join(f.root, "editor-boundaries.cjs") };
        });
      }
    }]
  });
  const domRequire = process.env.DIRECTORY_DOM_MODULES
    ? createRequire(join(resolve(process.env.DIRECTORY_DOM_MODULES), "..", "package.json"))
    : f.require;
  const { JSDOM } = domRequire("jsdom");
  const dom = new JSDOM("<main id='mount'></main>", { url: "https://directory.invalid/contribute/add" });
  globalThis.window = dom.window;
  globalThis.document = dom.window.document;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const { act, createElement } = f.require("react");
  const { createRoot } = f.require("react-dom/client");
  const { Route } = f.require("./page.cjs");
  const container = document.getElementById("mount");
  const submitText = "Submit & Create PR";
  const button = (text) => {
    const node = [...container.querySelectorAll("button")].find((b) => b.textContent === text);
    assert.ok(node, "Expected a button labeled " + text);
    return node;
  };
  const type = async (node, value) => {
    const setter = Object.getOwnPropertyDescriptor(dom.window.HTMLTextAreaElement.prototype, "value").set;
    await act(async () => {
      setter.call(node, value);
      node.dispatchEvent(new dom.window.Event("input", { bubbles: true }));
    });
  };
  const readFacts = (editor) => {
    let displayedTextParses = true;
    try {
      JSON.parse(editor.value);
    } catch {
      displayedTextParses = false;
    }
    return { displayedTextParses, submitEnabled: !button(submitText).disabled };
  };

  const observations = [];
  for (const repairFirst of [false, true]) {
    const root = createRoot(container);
    const requests = [];
    globalThis.fetch = async (path, opts) => {
      assert.equal(opts.method, "POST");
      requests.push({ path, body: opts.body && JSON.parse(opts.body) });
      if (path === "/api/github/fork") return Response.json({ isOwner: true });
      if (path === "/api/github/create-pr") return Response.json({ branch: "fixture-only" });
      throw Error("Unexpected request " + path);
    };
    await act(async () => root.render(createElement(Route.options.component)));
    assert.equal(button(submitText).disabled, true);
    await act(async () => button("Code Editor").click());
    const [logo, editor] = container.querySelectorAll("textarea");
    assert.ok(editor);
    await type(logo, '<svg xmlns="http://www.w3.org/2000/svg"><circle r="4"/></svg>');
    await type(editor, JSON.stringify(original));
    assert.equal(button(submitText).disabled, false);
    const steps = [{ state: "ready", facts: readFacts(editor) }];
    const incomplete = JSON.stringify(revised).slice(0, -1);
    await type(editor, incomplete);
    assert.equal(editor.value, incomplete);
    assert.ok(container.textContent.includes("Invalid JSON format"));
    steps.push({ action: "edit JSON", state: "unfinished", facts: readFacts(editor) });
    if (!repairFirst && process.argv[2]) {
      const trace = { source: "Mounted add-company page, JSON textarea value and native submit button disabled property", steps };
      writeFileSync(process.argv[2], JSON.stringify(trace, null, 2) + "\n");
    }
    if (repairFirst) await type(editor, JSON.stringify(revised));

    const currentText = editor.value;
    const errorShown = container.textContent.includes("Invalid JSON format");
    const enabled = !button(submitText).disabled;
    await act(async () => button(submitText).click());
    const record = {
      case: repairFirst ? "corrected text" : "unfinished edit",
      visibleDraftContainsRevision: currentText.includes(revised.description),
      errorShown, enabled,
      calls: requests.map(({ path }) => path),
      submittedDescription: requests.at(-1)?.body?.company?.description
    };
    observations.push(record);
    assert.equal(record.errorShown, !repairFirst);
    assert.equal(record.enabled, true);
    assert.equal(record.visibleDraftContainsRevision, true);
    assert.deepEqual(record.calls, ["/api/github/fork", "/api/github/create-pr"]);
    assert.equal(record.submittedDescription, repairFirst ? revised.description : original.description);
    await act(async () => root.unmount());
  }
  console.log(JSON.stringify(observations, null, 2));
  dom.window.close();
} finally {
  f.close();
}
