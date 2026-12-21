# Changelog

## 3.2.0 (2026-12-21)

- Default CLI build creates COMPANY_BRAIN.md and a 12-page PDF with five supporting folders. Use --flat for the previous layout.
- Added a fictional Polish VOLT example, offline interactive preview and bundled OFL fonts.

## 3.1.0 — 2026-12-04
Hardening and audit pass. No changes to the JSON data contract; v2/v3 brains stay valid.

### Security
- Capture refuses localhost, private, link-local and cloud-metadata addresses (SSRF guard), including redirects into them. `--allow-private` opts in for your own dev site.
- Gzip/deflate responses are capped after decompression, so a small compressed response can no longer inflate into gigabytes.
- Font names taken from websites are sanitised before they go into `brand_tokens.css`.

### Politeness and evidence quality
- Default 0.5 s delay between requests to the same host; robots.txt `Crawl-delay` is honoured (capped at 10 s). `--delay` overrides.
- robots.txt answering 5xx is treated as "disallow all" (RFC 9309); 4xx still means "no rules".
- Pages that redirect to another site are dropped and logged instead of being saved as the company's evidence. Redirect duplicates are skipped.
- The start URL must return HTML; a PDF or image start URL now gives a clear error.
- Small photos rejected after download no longer leave an orphaned `.svg` file behind.

### Pack
- `manifest.json` lists only files produced by the current build (no leftovers from earlier builds) and records `tool_version`.
- `company-brain --version`.

### Project
- Version strings aligned (package, CLI user agent, SKILL.md were 2.0.0/3.0.0).
- `Pillow>=10.1` (the renderer uses `ImageFont.load_default(size=...)`, added in 10.1).
- CI on Python 3.10 and 3.13 with `ruff`; `validate` on the demo.
- 16 new regression tests, including a check that both schema copies stay identical.
