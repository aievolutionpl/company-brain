# Company Brain Builder 2.0

**AI Evolution Polska** | A portable, evidence-first operating context for AI agents, with automatic visual brand guidelines.

Give your agent a website, brand manual, screenshots, logo or client documents. It researches and structures the business once, then builds a consistent pack for marketing, sales, content, design, web and automation. The deterministic CLI turns a validated JSON file into a brand board and machine-readable design tokens without burning image-generation credits or rewriting typography into pixels.

## Quick start

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
company-brain build examples/demo.json --out output/demo
company-brain audit examples/demo.json
```

CairoSVG requires Cairo on the operating system (for example `libcairo2` on Ubuntu or `brew install cairo` on macOS). DejaVu Sans fonts are used when available for predictable Polish/English text; install desired brand fonts separately. The board may use a fallback instead of the named brand font; source typography tokens are retained. The demo is fictional and contains no client data.

## Use with an AI agent

Load `SKILL.md` as a skill or explicitly ask the agent to read it. Example:

> BUILD: https://your-company.example. Research official sources, build an evidence-based Company Brain, extract Brand DNA from my attached references, run validation and render the brand guidelines. Do not publish anything. Keep missing data visible.

The host agent performs research and visual interpretation. This repository does not include an autonomous crawler, a proprietary model or an image-generation API. For original photography/concept assets, the host may use its own authorized image tool with the exported creative brief. The renderer works offline once the data is supplied.

## Outputs

| File | Purpose |
| --- | --- |
| `COMPANY_BRAIN.md` | Full operational business context and evidence register |
| `company_brain.json` | Portable structured data (original intake JSON is canonical) |
| `AGENT_CONTEXT.md` | Compact context and allowed marketing claims |
| `brand_tokens.json` / `brand_tokens.css` | Visual system for design and web agents |
| `brand_guidelines.svg` / `.png` | Automatically composed editable vector and shareable brand board |
| `creative_brief.md` | Rules for illustrations, motion and creative applications |
| `audit.json` | Coverage, evidence gaps, expired claims, contrast and asset notes |

## CLI

```bash
company-brain validate path/to/company_brain.json
company-brain audit path/to/company_brain.json
company-brain build path/to/company_brain.json --out path/to/client/output
company-brain build path/to/company_brain.json --out path/to/client/output --svg-only
```

The input contract lives in `schemas/company-brain.schema.json`. Keep approved assets next to the input JSON and use relative paths. A missing logo is not synthesized. Asset paths outside the client folder and unsafe SVG inputs are rejected. The board is a compact summary; details remain in the brain and creative brief. Use the same `--out` directory only for the same client. Build overwrites its generated filenames; preserve revisions in your own private client workspace.

## Safety and evidence

Confirmed facts need a source and verification date. Dynamic facts should have a TTL. The approved-claim export excludes stale, unresolved-conflict and unconfirmed facts. Brand guidance is APPROVED, OBSERVED or PROPOSED; the board prominently indicates the state. Generated photos are illustrative, not business proof. Do not put credentials, personal customer data or private assets in a public repo.

## Development

```bash
python -m unittest discover -s tests -v
```

Read `references/agent-integration.md` for chaining with other skills. Client PDFs are optional host-generated outputs, documented in `references/client-report.md`.

## Publish your own repository

This source tree is ready for version control. To create a new private repository with GitHub CLI after signing in:

```bash
git init -b main
git add .
git commit -m "Initial Company Brain Builder v2.0.0"
gh repo create aievolutionpl/company-brain-builder --private --source=. --remote=origin --push
```

Choose a public repository only after reviewing licensing and ensuring no client data is included. This release intentionally omits client screenshots and their derived previews. Add a license if you intend to distribute the code as open source.
