import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

// Node 24 strips TypeScript. Redirect only the source tree's compiled import suffixes.
const entry = pathToFileURL(resolve(process.argv[2], "src/index.ts"));
const sourceDirectory = new URL("./", entry).href;
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (context.parentURL?.startsWith(sourceDirectory) && specifier.startsWith("./") && specifier.endsWith(".js")) {
      return nextResolve(specifier.slice(0, -3) + ".ts", context);
    }
    return nextResolve(specifier, context);
  },
});
const { extractFromDocuments, extractFromDocumentStream } = await import(entry.href);

function* stopwords() {
  yield "ORCHID";
}

function documents(languages) {
  return languages.map((language, i) => ({ id: String(i), body: "orchid cedar", language }));
}

function options(words) {
  return { n: 1, top: 10, dedupLim: 1, stopwords: words };
}

function summarize(results) {
  return results.map(({ language, keywords }) => ({
    language,
    words: keywords.map(({ normalizedKeyword }) => normalizedKeyword).sort(),
  }));
}

async function* asStream(rows) {
  yield* rows;
}

const rows = documents(["en", "fr", "en", "fr"]);
const reversed = documents(["fr", "en"]);
const arrayControl = summarize(extractFromDocuments(rows, options(["ORCHID"])));
const sameLanguage = summarize(extractFromDocuments(documents(["en", "en"]), options(stopwords())));
const batch = summarize(extractFromDocuments(rows, options(stopwords())));
const reversedBatch = summarize(extractFromDocuments(reversed, options(stopwords())));
const stream = summarize(await Array.fromAsync(extractFromDocumentStream(asStream(rows), options(stopwords()))));

for (const [name, results] of Object.entries({ arrayControl, sameLanguage, batch, reversedBatch, stream })) {
  console.log(name, JSON.stringify(results));
}

const expected = (docs) => docs.map(({ language }) => ({ language, words: ["cedar"] }));
assert.deepEqual(arrayControl, expected(rows));
assert.deepEqual(sameLanguage, expected(documents(["en", "en"])));

let failures = 0;
for (const [name, results, inputs] of [["batch", batch, rows], ["reversedBatch", reversedBatch, reversed], ["stream", stream, rows]]) {
  try {
    assert.deepEqual(results, expected(inputs));
  } catch (error) {
    if (!(error instanceof assert.AssertionError)) throw error;
    failures += 1;
    console.error(name + " violated the explicit stopword override");
  }
}
process.exitCode = failures > 0 ? 1 : 0;
