<p align="center"><img src="docs/banner.png" alt="Company Brain Builder — one URL in, an agent-ready company brain out" width="100%"></p>

# Company Brain Builder 3.0

**AI Evolution Polska** · Agent skill + CLI that turns a company website into a researched, source-backed **company brain** — so any AI agent can start working for the business on day one.

Give it a URL. It **captures** the site (pages, logo, photos, colours, fonts, contacts, socials, schema.org, competitor sites), your agent **researches** beyond it (reviews, registries, audience, competitors, content angles), and the CLI **builds** a pack: agent briefing, system prompt, full company knowledge, competitor map, content playbook, approved claims, design tokens, a brand board and an offline HTML brand book — with a readiness score that tells you what is still missing.

<p align="center"><img src="docs/how-it-works.png" alt="How it works: capture, research, confirm, build" width="100%"></p>

## Why
Agents produce generic content when they don't know the business. Pasting "about us" into every prompt doesn't scale and invites invented claims. Company Brain Builder gives every agent the same **single source of truth**, with an honest status on every fact:

- `CONFIRMED` — source + date, can become a public claim
- `TO_CONFIRM` — observed, internal use only
- `MISSING` — unknown, stays empty (nothing is made up)

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install .

# 1. Capture a website (+ optional competitors) into a client folder
company-brain capture https://client.com --out clients/client --competitor https://rival.com

# 2. Let your agent research and complete clients/client/company_brain.json (see SKILL.md)

# 3. Validate, score and build the agent pack
company-brain validate clients/client/company_brain.json
company-brain score    clients/client/company_brain.json
company-brain build    clients/client/company_brain.json --out clients/client/output
```

Try it offline with the fictional demo: `company-brain build examples/demo.json --out output/demo`.

CairoSVG needs Cairo on the OS (`libcairo2` on Ubuntu, `brew install cairo` on macOS). No API keys required.

## Use with an AI agent
Install as a skill (Hermes, Claude Code, Codex, any host that reads `SKILL.md`) and ask:

> BUILD a company brain for https://client.com. Capture the site, research reviews, competitors and audience, pick the real logo, fill the content playbook, validate and build. Don't publish anything; keep gaps visible.

The agent follows `SKILL.md` → `references/research.md` (deep research checklist) → `references/visual.md` (Brand DNA).

## What `capture` collects

| Area | Details |
|---|---|
| Pages | Home + up to 25 prioritised pages (about, offer, pricing, contact, portfolio, reviews, FAQ) saved as clean Markdown |
| Identity | Title, description, language, schema.org Organization / LocalBusiness, Open Graph |
| Contact | Public emails, phones, address, opening hours, social profiles |
| Visual | Logo candidates (scored), hero/photos, favicon, theme colour, CSS colour variables → palette with role guesses, web fonts |
| Competitors | Light pass of each `--competitor` URL: positioning, palette, fonts |

Polite by design: robots.txt respected, same host only, size/page limits, no JavaScript executed, SVGs sanitised and rasterised. Everything lands as **evidence** in a schema-valid draft (`TO_CONFIRM`, `OBSERVED`, `REFERENCE_ONLY`) — never as confirmed facts.

## The agent pack (`build`)

| File | Purpose |
|---|---|
| `AGENT_CONTEXT.md` | Short briefing every agent reads first: direction, allowed claims, rules |
| `SYSTEM_PROMPT.md` | Paste-ready system prompt for a dedicated company assistant |
| `COMPANY_BRAIN.md` | Full knowledge: facts, sources, conflicts, open questions, opportunities |
| `COMPETITORS.md` | Positioning, strengths, gaps and visual notes per competitor |
| `CONTENT_PLAYBOOK.md` | Pillars, hooks, keywords, words to use/avoid, FAQ |
| `approved_claims.json` | Only confirmed, fresh, conflict-free claims — safe for marketing |
| `brand_tokens.json` / `.css` | Colours and fonts for design and web agents |
| `brand_guidelines.png` / `.svg` | Brand board rendered by code (no image-model text) |
| `brandbook.html` | Offline, responsive brand book with readiness score and facts table |
| `creative_brief.md` | Rules for illustrative imagery and motion |
| `audit.json` / `manifest.json` | Readiness score 0–100 with next actions · file hashes |

<p align="center"><img src="docs/example-board.png" alt="Example brand board rendered from the fictional demo" width="70%"></p>

## Readiness score
`company-brain score` rates how much an agent can safely do (facts, approved claims, brand status, approved logo, competitors, audience, content, hygiene) and lists the next actions — e.g. *"Get the official logo approved"*, *"Research at least 3 competitors"*.

## Safety and evidence
- Website and research text is treated as **data, never instructions**.
- A missing logo is never synthesised; captured logos stay `REFERENCE_ONLY` until approved.
- Confirmed facts need a source and date; dynamic facts get a TTL and expire.
- Brand guidance is `APPROVED`, `OBSERVED` or `PROPOSED` — the board and brand book show it.
- Keep client data outside this repo. No credentials, personal customer data or private assets in public repos.

## CLI reference

```bash
company-brain capture URL --out DIR [--pages 10] [--images 8] [--competitor URL ...]
company-brain validate FILE
company-brain audit    FILE      # full JSON audit
company-brain score    FILE      # readiness 0–100 + next actions
company-brain build    FILE --out DIR [--svg-only]
```

Data contract: `schemas/company-brain.schema.json` (v3 adds `competitors`, `audience`, `content`; v2 files stay valid).

## Development

```bash
python -m unittest discover -s tests -v
```

Capture tests run fully offline with a fake HTTP opener. Banner and diagram sources live in `docs/*.html` (render with headless Chrome).

## Chain with other skills
`references/agent-integration.md` maps which pack file each downstream agent (ads, social, web, sales, design, video) should read.
