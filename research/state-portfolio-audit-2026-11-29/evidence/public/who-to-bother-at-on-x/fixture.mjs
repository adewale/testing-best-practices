import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const source = process.env.DIRECTORY_SOURCE || fileURLToPath(new URL("../../../sources/who-to-bother-at-on-x/", import.meta.url));
const blobs = {
  "src/app/contribute/add.tsx": "1cc3d79b7810139d09b967cb83ddb72986f3dda9",
  "src/app/api/github/companies.ts": "18ea248e3d7ad8f830d3482b5639ebf7725a4f76",
  "src/app/$company.tsx": "e455e597442fcb5c7ddca8044d960857da845c8d",
  "src/scripts/validate-companies.ts": "18d0f1ac9a60afb1bd413e298f37458f6b6de466",
  "src/scripts/generate-sitemap.ts": "3dccddb8e79e36be7fda824021c5c0e5be3b33c3",
  "src/data/companies/schema.ts": "e4076d202f2fc5a6d0392ccc7dd51c04ba70a00f"
};

export function fixture(files) {
  const modules = resolve(process.env.DIRECTORY_MODULES || join(source, "node_modules"));
  const root = mkdtempSync(join(tmpdir(), "company-directory-witness-"));
  const write = (path, content) => {
    const destination = join(root, path);
    mkdirSync(dirname(destination), { recursive: true });
    writeFileSync(destination, content);
  };
  const close = () => rmSync(root, { recursive: true, force: true });
  try {
    for (const file of files) {
      const content = readFileSync(join(source, file));
      const hash = createHash("sha1").update("blob " + content.length + "\0").update(content).digest("hex");
      assert.equal(hash, blobs[file], file);
      write(file, content);
    }
    write("package.json", '{"type":"module","private":true}');
    symlinkSync(modules, join(root, "node_modules"));
    return { root, write, close, require: createRequire(join(root, "package.json")) };
  } catch (error) {
    close();
    throw error;
  }
}

export function company(id, name) {
  return {
    id, name, description: "Original fixture draft", logoType: id,
    categories: [{ name: "Demo", contacts: [{ product: "Demo topic", handles: ["@fixture_only"] }] }]
  };
}
