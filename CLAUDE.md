# Working on this repo

- Never commit directly to `main`. Work on a branch and open a pull request.
- Run `npm test` before pushing; CI (`.github/workflows/test.yml`) runs the same tests on every branch push and PR, and a PR should only be merged when it is green.
- Tests live in `tests/`: `static.test.mjs` (links, metadata, sitemap, manifest, bilingual attributes) and `browser.test.mjs` (Playwright: every page on desktop + mobile, language switch, mobile menu).
- When adding a page, add it to `sitemap.xml` — a test enforces this.
- Résumé PDFs in `output/pdf/` are generated: edit `scripts/generate_resumes.py`, run `python3 scripts/generate_resumes.py` (needs `reportlab`), and commit both. CI fails if they are out of date.
