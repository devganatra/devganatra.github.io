import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join, posix } from "node:path";
import { ROOT, htmlPages, existsOnDisk } from "./helpers.mjs";

const SITE = "https://devganatra.github.io";
const pages = htmlPages();

test("there are pages to check", () => {
  assert.ok(pages.length >= 10, `only found ${pages.length} pages`);
});

for (const { file, url, html } of pages) {
  test(`${file}: required head metadata`, () => {
    assert.match(html, /^<!doctype html>/i, "missing doctype");
    assert.match(html, /<html[^>]*\blang="/, "missing html lang");
    assert.match(html, /<meta charset="utf-8"/i, "missing charset");
    assert.match(html, /<meta name="viewport"/, "missing viewport");
    assert.match(html, /<title>[^<]{5,}<\/title>/, "missing or empty title");
    assert.match(html, /<meta name="description" content="[^"]{20,}"/, "missing description");
    assert.equal((html.match(/<h1[\s>]/g) || []).length, 1, "should have exactly one <h1>");
  });

  test(`${file}: ids are unique`, () => {
    const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]);
    const dupes = ids.filter((id, i) => ids.indexOf(id) !== i);
    assert.deepEqual([...new Set(dupes)], [], "duplicate ids");
  });

  test(`${file}: images have alt text`, () => {
    const missing = [...html.matchAll(/<img\b[^>]*>/g)].map((m) => m[0]).filter((t) => !/\balt="/.test(t));
    assert.deepEqual(missing, []);
  });

  test(`${file}: internal links and assets resolve`, () => {
    const refs = [...html.matchAll(/\b(?:href|src)="([^"]+)"/g)].map((m) => m[1]);
    const broken = [];
    for (let ref of refs) {
      if (ref.startsWith(SITE)) ref = ref.slice(SITE.length) || "/";
      if (/^(https?:|mailto:|tel:|data:|#|javascript:)/.test(ref) || ref.startsWith("//")) continue;
      const path = ref.startsWith("/") ? ref : posix.join(url, ref);
      if (!existsOnDisk(path)) broken.push(ref);
    }
    assert.deepEqual(broken, [], "broken internal references");
  });

  test(`${file}: in-page anchors exist`, () => {
    const ids = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
    const missing = [...html.matchAll(/href="#([^"]+)"/g)].map((m) => m[1]).filter((id) => !ids.has(id));
    assert.deepEqual(missing, []);
  });

  test(`${file}: external links opened in new tab are safe`, () => {
    const unsafe = [...html.matchAll(/<a\b[^>]*target="_blank"[^>]*>/g)]
      .map((m) => m[0]).filter((t) => !/rel="[^"]*\b(noopener|noreferrer)\b/.test(t));
    assert.deepEqual(unsafe, []);
  });

  test(`${file}: bilingual elements have both languages`, () => {
    const bad = [...html.matchAll(/<[^>]+\bdata-(en|de)="[^"]*"[^>]*>/g)]
      .map((m) => m[0]).filter((t) => !(/\bdata-en="/.test(t) && /\bdata-de="/.test(t)));
    assert.deepEqual(bad, [], "element has only one of data-en / data-de");
  });

  test(`${file}: JSON-LD is valid JSON`, () => {
    for (const m of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
      assert.doesNotThrow(() => JSON.parse(m[1]));
    }
  });
}

test("sitemap URLs all exist", () => {
  const xml = readFileSync(join(ROOT, "sitemap.xml"), "utf8");
  const locs = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
  assert.ok(locs.length > 0);
  const missing = locs.filter((l) => !existsOnDisk(l.replace(SITE, "")));
  assert.deepEqual(missing, []);
});

test("every page is listed in the sitemap", () => {
  const xml = readFileSync(join(ROOT, "sitemap.xml"), "utf8");
  const missing = pages.map((p) => p.url).filter((u) => !xml.includes(`<loc>${SITE}${u}</loc>`));
  assert.deepEqual(missing, []);
});

test("manifest is valid and its icons exist", () => {
  const manifest = JSON.parse(readFileSync(join(ROOT, "manifest.webmanifest"), "utf8"));
  for (const icon of manifest.icons) assert.ok(existsOnDisk("/" + icon.src.replace(/^\//, "")), icon.src);
});

test("service worker precaches only files that exist", () => {
  const sw = readFileSync(join(ROOT, "service-worker.js"), "utf8");
  const block = sw.match(/CORE_ASSETS\s*=\s*\[([\s\S]*?)\]/);
  assert.ok(block, "CORE_ASSETS not found");
  const assets = [...block[1].matchAll(/["']([^"']+)["']/g)].map((m) => m[1]);
  assert.deepEqual(assets.filter((a) => !existsOnDisk(a)), []);
});

test("data/projects.json is valid JSON", () => {
  assert.doesNotThrow(() => JSON.parse(readFileSync(join(ROOT, "data/projects.json"), "utf8")));
});

// The English text in the HTML is what crawlers, link previews and no-JS visitors see;
// site.js swaps in data-en on load, so the two must match or search results show stale copy.
for (const { file, html } of pages) {
  test(`${file}: visible English text matches data-en`, () => {
    const stale = [...html.matchAll(/<(\w+)\b[^>]*\bdata-en="([^"]*)"[^>]*>([^<]*)<\/\1>/g)]
      .filter((m) => m[2].trim() !== m[3].trim()).map((m) => m[2]);
    assert.deepEqual(stale, []);
  });
}
