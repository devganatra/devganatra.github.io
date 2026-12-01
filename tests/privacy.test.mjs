import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { ROOT } from "./helpers.mjs";

// The repository and site are public. Personal details (phone, street address, date of
// birth) belong only in the git-ignored scripts/private_details.json. The public résumé
// PDFs are generated from scripts/generate_resumes.py, and CI checks they match it, so
// scanning tracked text files covers the PDFs too.
const PATTERNS = {
  "phone number": /(?:\+49[\s-]?|\b0)1[5-7]\d[\s\d]{6,}/,
  "street address": /\b[A-ZÄÖÜ][a-zäöüß-]+(?:\s?(?:Str\.|Straße|Weg|Allee|Platz)|str\.|straße|weg|allee|platz)\s+\d+/,
  "postcode + city": /(?<!\d)\d{5}\s+[A-ZÄÖÜ][a-zäöü]+/,
  "date of birth": /\b(?:born|geboren)\b[^\n]{0,20}\d{4}|\b\d{2}\.\d{2}\.(?:19|20)\d{2}\b/i,
};
const SKIP = [/^scripts\/private_details\.example\.json$/, /^tests\/privacy\.test\.mjs$/, /\.(png|jpe?g|pdf|ico|woff2?|ttf|otf)$/, /^package-lock\.json$/];

const tracked = execFileSync("git", ["ls-files"], { cwd: ROOT, encoding: "utf8" })
  .split("\n").filter((f) => f && !SKIP.some((re) => re.test(f)));

test("no personal details in tracked files", () => {
  const found = [];
  for (const file of tracked) {
    const text = readFileSync(join(ROOT, file), "utf8");
    for (const [kind, re] of Object.entries(PATTERNS)) {
      const m = text.match(re);
      if (m) found.push(`${file}: ${kind} (${m[0].trim()})`);
    }
  }
  assert.deepEqual(found, []);
});

test("private details file is git-ignored", () => {
  const ignored = execFileSync("git", ["check-ignore", "scripts/private_details.json", "output/private/x.pdf"], { cwd: ROOT, encoding: "utf8" });
  assert.equal(ignored.trim().split("\n").length, 2);
});
