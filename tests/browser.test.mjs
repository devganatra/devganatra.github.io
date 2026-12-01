import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { join, extname } from "node:path";
import { chromium } from "playwright";
import { ROOT, htmlPages } from "./helpers.mjs";

const TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".pdf": "application/pdf",
  ".webmanifest": "application/manifest+json", ".xml": "application/xml", ".txt": "text/plain" };

let server, browser, base;

before(async () => {
  server = createServer(async (req, res) => {
    let path = join(ROOT, decodeURIComponent(new URL(req.url, "http://x").pathname));
    try { if ((await stat(path)).isDirectory()) path = join(path, "index.html"); } catch {}
    try {
      const body = await readFile(path);
      res.writeHead(200, { "content-type": TYPES[extname(path)] || "application/octet-stream" }).end(body);
    } catch { res.writeHead(404).end("not found"); }
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  base = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch();
});

after(async () => { await browser?.close(); server?.close(); });

// Third-party hosts (fonts, form captcha) may be unreachable in CI; only local failures count.
const isLocal = (url) => url.startsWith(base);

async function open(path, viewport) {
  const page = await browser.newPage({ viewport, serviceWorkers: "block" });
  const problems = [];
  page.on("pageerror", (e) => problems.push(`JS error: ${e.message}`));
  page.on("response", (r) => { if (isLocal(r.url()) && r.status() >= 400) problems.push(`${r.status()} ${r.url()}`); });
  await page.goto(base + path, { waitUntil: "load" });
  return { page, problems };
}

const VIEWPORTS = { desktop: { width: 1440, height: 900 }, mobile: { width: 390, height: 844 } };

for (const { url } of htmlPages()) {
  for (const [name, viewport] of Object.entries(VIEWPORTS)) {
    test(`${url} (${name}): loads without errors or horizontal scroll`, async () => {
      const { page, problems } = await open(url, viewport);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      await page.close();
      assert.deepEqual(problems, []);
      assert.ok(overflow <= 1, `page is ${overflow}px wider than the ${name} viewport`);
    });
  }
}

test("language switch translates the page and persists", async () => {
  const { page } = await open("/", VIEWPORTS.desktop);
  await page.locator('[data-language="de"]:visible').first().click();
  assert.equal(await page.evaluate(() => document.documentElement.lang), "de");
  const navText = await page.locator('.primary-nav a[href^="/case-studies/"]').first().textContent();
  assert.equal(navText.trim(), "Projekte");
  await page.reload();
  assert.equal(await page.evaluate(() => document.documentElement.lang), "de");
  await page.close();
});

test("?lang=de opens the German version", async () => {
  const { page } = await open("/?lang=de", VIEWPORTS.desktop);
  assert.equal(await page.evaluate(() => document.documentElement.lang), "de");
  await page.close();
});

test("mobile menu opens", async () => {
  const { page } = await open("/", VIEWPORTS.mobile);
  const toggle = page.locator("[data-menu-toggle]");
  await toggle.click();
  assert.equal(await toggle.getAttribute("aria-expanded"), "true");
  await page.close();
});
