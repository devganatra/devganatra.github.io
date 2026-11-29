import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, relative, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SKIP = new Set([".git", "node_modules", "tests", ".github"]);

export function walk(dir = ROOT, out = []) {
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name)) continue;
    const full = join(dir, name);
    if (statSync(full).isDirectory()) walk(full, out);
    else out.push(full);
  }
  return out;
}

export const htmlPages = () =>
  walk().filter((f) => f.endsWith(".html")).map((f) => ({
    file: relative(ROOT, f),
    url: "/" + relative(ROOT, f).replace(/index\.html$/, ""),
    html: readFileSync(f, "utf8"),
  }));

// Resolve a site-absolute path ("/notes/") to a file on disk.
export function existsOnDisk(path) {
  const clean = decodeURIComponent(path.split(/[?#]/)[0]);
  const target = join(ROOT, clean);
  if (clean.endsWith("/")) return existsSync(join(target, "index.html"));
  return existsSync(target) && statSync(target).isFile();
}
