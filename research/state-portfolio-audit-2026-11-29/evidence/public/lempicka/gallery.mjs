import assert from "node:assert/strict";
import { createRequire } from "node:module";
import path from "node:path";

// Use the checkout's installed Miniflare, or an already-installed copy.
const source = path.resolve(process.argv[2]);
const require = createRequire(path.join(source, "package.json"));
const miniflare = process.env.LEMPICKA_MINIFLARE || "miniflare";
const { Miniflare } = require(miniflare);
console.log("Miniflare", require(miniflare + "/package.json").version);

const PREDICTIONS = "https://api.replicate.com/v1/predictions";
const input = {
  A: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGO4o6EBAAMQAS0ujiXaAAAAAElFTkSuQmCC",
  B: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGPQ0LgDAAGoAS01II8gAAAAAElFTkSuQmCC",
};
const ids = Object.keys(input);
const output = { A: "https://gallery.test/A.png", B: "https://gallery.test/B.png" };

async function exercise(together) {
  const polls = new Set();
  const gate = Promise.withResolvers();
  let deadline;
  const worker = new Miniflare({
    modules: true,
    modulesRoot: source,
    scriptPath: path.join(source, "src/index.js"),
    modulesRules: [
      { type: "ESModule", include: ["**/*.js"] },
      { type: "Text", include: ["**/*.html"] },
    ],
    compatibilityDate: "2024-12-01",
    kvNamespaces: ["GALLERY"],
    bindings: { REPLICATE_API_TOKEN: "unused-local-token" },
    outboundService: async (request) => {
      if (request.url === PREDICTIONS && request.method === "POST") {
        const body = await request.json();
        const id = ids.find((key) => body.input.image_input[0] === input[key]);
        assert.ok(id);
        return Response.json({ id, status: "starting", urls: { get: PREDICTIONS + "/" + id } });
      }

      const id = ids.find((key) => request.url === PREDICTIONS + "/" + key);
      assert.ok(id && request.method === "GET", "unexpected outbound request");
      if (together) {
        polls.add(id);
        if (polls.size === 1) {
          deadline = setTimeout(() => gate.reject(new Error("second prediction did not poll")), 5000);
        } else {
          clearTimeout(deadline);
          gate.resolve();
        }
        await gate.promise;
      }
      return Response.json({ id, status: "succeeded", output: output[id] });
    },
  });

  async function transform(id) {
    const response = await worker.dispatchFetch("http://localhost/transform", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: input[id] }),
    });
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), { output: output[id] });
    return id;
  }

  try {
    const completed = together
      ? await Promise.all(ids.map(transform))
      : [await transform("A"), await transform("B")];
    const feed = await worker.dispatchFetch("http://localhost/feed");
    assert.equal(feed.status, 200);
    const { images } = await feed.json();
    const observed = images.map(({ output: url }) => ids.find((id) => output[id] === url));
    console.log(JSON.stringify({ together, completed, feed: observed }));
    if (together) {
      assert.deepEqual([...polls].sort(), ids);
      assert.equal(observed.length, 1, "expected one lost gallery entry in this schedule");
      assert.ok(ids.includes(observed[0]));
    } else {
      assert.deepEqual(observed, ["B", "A"]);
    }
  } finally {
    clearTimeout(deadline);
    await worker.dispose();
  }
}

await exercise(false);
await exercise(true);
