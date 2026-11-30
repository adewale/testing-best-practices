import { spawn } from "node:child_process";
import { Miniflare } from "miniflare";

const output = process.env.LEMPICKA_TEST_OUTPUT;
const providerStatus = Number(process.env.LEMPICKA_TEST_PROVIDER_STATUS || 200);
let predictions = 0;
const mf = new Miniflare({
  host: "127.0.0.1",
  port: 0,
  scriptPath: "src/index.js",
  modules: true,
  modulesRules: [
    { type: "ESModule", include: ["**/*.js"] },
    { type: "Text", include: ["**/*.html"] },
  ],
  compatibilityDate: "2024-12-01",
  kvNamespaces: ["GALLERY"],
  bindings: { REPLICATE_API_TOKEN: "fixture" },
  outboundService: async (request) => {
    if (request.url !== "https://api.replicate.com/v1/predictions" || request.method !== "POST") {
      throw new Error("Unexpected request to outbound fixture");
    }
    predictions++;
    if (providerStatus !== 200) {
      return new Response("fixture unavailable", { status: providerStatus });
    }
    return Response.json({ id: "local", status: "succeeded", output });
  },
});
try {
  const endpoint = await mf.ready;
  if (endpoint.hostname !== "127.0.0.1") throw new Error("Expected loopback Worker");
  const command = spawn("npm", ["test"], {
    stdio: "inherit",
    env: { ...process.env, WORKER_URL: endpoint.href },
  });
  const status = await new Promise((resolve, reject) => {
    command.once("error", reject);
    command.once("close", resolve);
  });
  console.log("Smoke exit", status, "outbound creates", predictions);
  if (predictions !== 1) throw new Error("Expected one provider fixture call");
  process.exitCode = status ?? 1;
} finally {
  await mf.dispose();
}
