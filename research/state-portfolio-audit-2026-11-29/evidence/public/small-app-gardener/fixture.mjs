import { appendFileSync } from "node:fs";
import { registerHooks } from "node:module";

// Node's built-in TypeScript loader needs explicit source extensions.
const sources = new Map([
  ["./schema", "./schema.ts"],
  ["./schema.js", "./schema.ts"],
  ["./website/src/lib/scores", "./website/src/lib/scores.ts"],
]);
registerHooks({
  resolve(specifier, context, next) {
    return next(sources.get(specifier) ?? specifier, context);
  },
});

const garden = "https://developers.cloudflare.com/garden/";
const repos = "https://api.github.com/repos/garden-fixture/";
const fixture = process.env.GARDENER_CASE;
const listed = fixture === "removed" ? ["sage"] : ["sage", "fern"];

function reply(url, status, body) {
  appendFileSync(process.env.GARDENER_REQUESTS, JSON.stringify({ url, status }) + "\n");
  return new Response(body, { status });
}

globalThis.fetch = async (url) => {
  if (url === garden) {
    return reply(url, 200, listed.map(slug => '<a href="/garden/' + slug + '">App</a>').join("\n"));
  }
  for (const slug of listed) {
    if (url === garden + slug) {
      if (slug === "fern" && fixture === "detail-down") return reply(url, 503, "");
      const html = '<h1>' + slug + '</h1><a href="https://github.com/garden-fixture/' + slug + '">Repository</a>';
      return reply(url, 200, html);
    }
    if (url === repos + slug) {
      if (slug === "fern" && fixture === "metadata-down") return reply(url, 503, "");
      const zero = slug === "fern" && fixture === "observed-zero";
      const metadata = {
        description: zero ? null : "Fixture repository",
        homepage: zero ? null : "https://example.org/",
        license: null,
        stargazers_count: zero ? 0 : (slug === "fern" ? 24 : 1),
        forks_count: zero ? 0 : (slug === "fern" ? 6 : 1),
      };
      return reply(url, 200, JSON.stringify(metadata));
    }
  }
  throw new Error("Unexpected fixture request: " + url);
};
