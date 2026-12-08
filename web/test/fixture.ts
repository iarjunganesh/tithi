// Test utility: the repository's synthetic v1 release fixture and its schemas, read fresh for each call.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const repo = (path: string) => fileURLToPath(new URL(`../../${path}`, import.meta.url));
const read = (path: string): any => JSON.parse(readFileSync(repo(path), "utf-8"));

export function syntheticFiles() {
  const dir = "data/fixtures/synthetic_release";
  return { manifest: read(`${dir}/manifest.json`), pakshas: read(`${dir}/pakshas.json`), tithis: read(`${dir}/tithis.json`) };
}

export function releaseSchemas() {
  return {
    manifest: read("schemas/release_manifest.schema.json"),
    pakshas: read("schemas/release_pakshas.schema.json"),
    tithis: read("schemas/release_tithis.schema.json"),
  };
}
