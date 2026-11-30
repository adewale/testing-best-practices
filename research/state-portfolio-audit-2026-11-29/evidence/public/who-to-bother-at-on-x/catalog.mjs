import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { company, fixture } from "./fixture.mjs";

const validator = "src/scripts/validate-companies.ts";
const sitemap = "src/scripts/generate-sitemap.ts";
const api = "src/app/api/github/companies.ts";
const detail = "src/app/$company.tsx";
const f = fixture([validator, sitemap, api, detail, "src/data/companies/schema.ts"]);
try {
  const rows = [
    company("lantern-studio", "Lantern Studio"),
    company("schema-lantern", "Schema Lantern")
  ];
  for (const row of rows) {
    f.write("src/data/companies/" + row.id + ".json", JSON.stringify(row));
  }
  mkdirSync(join(f.root, "public"));
  const run = (script) => execFileSync(process.execPath, [f.require.resolve("tsx/cli"), script], {
    cwd: f.root, encoding: "utf8", env: { ...process.env, TSX_DISABLE_CACHE: "1" }
  });
  const validation = run(validator);
  for (const row of rows) assert.ok(validation.includes("✅ " + row.id + ".json"));
  run(sitemap);
  const xml = readFileSync(join(f.root, "public/sitemap.xml"), "utf8");

  // The loader does not use these query-string or UI helpers.
  f.write("view.mjs", [
    "export const parseAsString = { withDefault: () => ({}) };",
    "export const createStandardSchemaV1 = () => ({});",
    "export const companyLogos = {};",
    "export const ContactsList = () => { throw Error('Unexpected render'); };",
    "export const seo = ContactsList, throttle = ContactsList, useQueryState = ContactsList;"
  ].join("\n"));
  const { build } = await import(pathToFileURL(f.require.resolve("vite")));
  await build({
    root: f.root, logLevel: "silent", configFile: false, publicDir: false,
    resolve: { alias: ["nuqs", "@/components/company-logos", "@/components/contacts-list", "@/lib/seo"]
      .map((find) => ({ find, replacement: join(f.root, "view.mjs") })) },
    build: {
      ssr: true,
      rollupOptions: {
        input: { catalog: join(f.root, api), detail: join(f.root, detail) },
        output: { entryFileNames: "[name].mjs" }
      }
    }
  });
  const { Route } = await import(pathToFileURL(join(f.root, "dist/catalog.mjs")));
  const { Route: detailRoute } = await import(pathToFileURL(join(f.root, "dist/detail.mjs")));
  const get = (query) => Route.options.server.handlers.GET({
    request: new Request("http://directory.invalid/api/github/companies" + query)
  });
  const listing = await get("").json();
  const observations = [];
  for (const row of rows) {
    const response = get("?id=" + row.id);
    const body = await response.json();
    let routeResult;
    try {
      routeResult = detailRoute.options.loader({ params: { company: row.id } }).name;
    } catch (error) {
      routeResult = error.message;
    }
    observations.push({
      id: row.id, validated: true,
      inSitemap: xml.includes("<loc>https://who-to-bother-at.com/" + row.id + "</loc>"),
      inListing: listing.companies.some((item) => item.id === row.id),
      lookupStatus: response.status, lookupValue: body.company?.name || body.error, routeResult
    });
  }
  console.log(JSON.stringify(observations, null, 2));
  assert.deepEqual(observations, [
    { id: "lantern-studio", validated: true, inSitemap: true, inListing: true,
      lookupStatus: 200, lookupValue: "Lantern Studio", routeResult: "Lantern Studio" },
    { id: "schema-lantern", validated: true, inSitemap: false, inListing: false,
      lookupStatus: 404, lookupValue: "Company not found", routeResult: 'Company "schema-lantern" not found' }
  ]);
} finally {
  f.close();
}
