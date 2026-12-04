<p align="center"><img src="docs/banner.png" alt="Company Brain Builder: one website in, an agent-ready company brain out" width="100%"></p>

<p align="center">
  <b>One website in. An agent-ready company brain out.</b><br>
  Agent skill + CLI by <b>AI Evolution Polska</b> · Python 3.10+ · no API keys needed
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#what-you-get">What you get</a> ·
  <a href="#use-with-an-ai-agent">Use with an agent</a> ·
  <a href="#safety-and-evidence">Safety</a>
</p>

---

## The problem
AI agents write generic content because they don't know the business. Copy-pasting "about us" into every prompt doesn't scale, goes out of date and invites invented claims ("award-winning", "500+ happy clients"…).

## The solution
**Company Brain Builder** gives every agent one shared, source-backed memory of the company:

- 🔎 **Captures the website automatically** — key pages, logo, photos, colours, fonts, contacts, socials, schema.org.
- 🧠 **Guides deep research beyond it** — reviews, registries, audience, competitors, offer, content angles.
- 🎨 **Builds the visual identity** — palette with roles, typography, logo, photo and motion direction, a brand board and an offline HTML brand book.
- 🤖 **Ships an agent pack** — briefing, ready system prompt, approved claims, competitor map, content playbook, design tokens.
- ✅ **Stays honest** — every fact is `CONFIRMED`, `TO_CONFIRM` or `MISSING`. Nothing becomes a public claim until the owner confirms it.

Use it before any branded work for a business: social content, ads, landing pages, sales outreach, chatbots, design or video.

## How it works

<p align="center"><img src="docs/infographic.png" alt="How it works: capture, research, confirm, build" width="100%"></p>

| Step | Who | What happens |
|---|---|---|
| **1. Capture** | CLI | Reads up to 25 key pages, downloads logo candidates and photos, extracts colours, fonts, contacts and structured data. Optional light pass on competitor sites. |
| **2. Research** | Your agent | Follows `references/research.md`: reviews, Maps, registries, press, audience pains and objections, 3–7 competitors. Every fact gets a source. |
| **3. Confirm** | Agent + owner | Pick the real logo, name colour roles, set tone and CTAs. The owner answers 5–8 key questions; confirmed facts become approved claims. |
| **4. Build** | CLI | Validates the brain and renders the agent pack, brand board, brand book and readiness score. |

The CLI captures and renders. **Judgement stays with the agent and the owner.**

## Quick start

```bash
git clone https://github.com/aievolutionpl/company-brain && cd company-brain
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

Try it offline with the fictional demo, then open `output/demo/brandbook.html` in a browser:

```bash
company-brain build examples/demo.json --out output/demo
```

CairoSVG needs Cairo on the OS (`libcairo2` on Ubuntu, `brew install cairo` on macOS).

## What `capture` collects

| Area | Details |
|---|---|
| Pages | Home + up to 25 prioritised pages (about, offer, pricing, contact, portfolio, reviews, FAQ) saved as clean Markdown |
| Identity | Title, description, language, schema.org Organization / LocalBusiness, Open Graph |
| Contact | Public emails, phones, address, opening hours, social profiles |
| Visual | Logo candidates (scored), hero/photos, favicon, theme colour, CSS colour variables → palette with role guesses, web fonts |
| Competitors | Light pass of each `--competitor` URL: positioning, palette, fonts |

Everything lands as **evidence** in a schema-valid draft (`TO_CONFIRM`, `OBSERVED`, `REFERENCE_ONLY`), never as confirmed facts.

## What you get

| File | Who uses it |
|---|---|
| `AGENT_CONTEXT.md` | **Every agent, every task.** Short briefing: who the company is, offer, audience, tone, allowed claims, rules. |
| `SYSTEM_PROMPT.md` | Paste-ready prompt for a dedicated company assistant or chatbot. |
| `COMPANY_BRAIN.md` | Full knowledge: facts with status and sources, conflicts, open questions, opportunities. |
| `COMPETITORS.md` | Positioning, strengths, gaps, threat level and visual notes per competitor. |
| `CONTENT_PLAYBOOK.md` | Content pillars, hooks, SEO keywords, words to use and avoid, FAQ. |
| `approved_claims.json` | Only confirmed, fresh, conflict-free claims. Safe for marketing. |
| `brand_tokens.json` / `.css` | Colours and fonts for design and web agents. |
| `brand_guidelines.png` / `.svg` | Brand board rendered by code (no image-model typos). |
| `brandbook.html` | Offline, responsive brand book with readiness score and facts table. |
| `creative_brief.md` | Rules for illustrative imagery and motion. |
| `audit.json` / `manifest.json` | Readiness score 0–100 with next actions · file hashes. |

<p align="center"><img src="docs/example-board.png" alt="Example brand board rendered from the fictional demo" width="70%"></p>

## Use with an AI agent
Install the repo as a skill in any host that reads `SKILL.md` (Hermes, Claude Code, Codex, OpenClaw…) and ask:

> BUILD a company brain for https://client.com. Capture the site and two competitors, research reviews, audience and positioning, pick the real logo, fill the content playbook, validate and build. Don't publish anything; keep gaps visible.

Other modes: **BRAND** (visual identity only), **REFRESH** (re-capture and merge without overwriting confirmed data), **AUDIT** (score + next actions), **USE** (load an existing pack before a task).

Downstream agents read the pack like this (details in `references/agent-integration.md`):

| Agent | Reads |
|---|---|
| Social / content | `CONTENT_PLAYBOOK.md`, `brand_tokens.json`, approved assets |
| Ads | `approved_claims.json`, audience, `creative_brief.md` |
| Web / landing page | `brand_tokens.css`, offer facts, CTAs |
| Sales / outreach | `COMPETITORS.md`, audience objections, approved claims |
| Chatbot / assistant | `SYSTEM_PROMPT.md` + `approved_claims.json` |

## Readiness score
`company-brain score` rates what an agent can safely do (facts, approved claims, brand status, approved logo, competitors, audience, content, hygiene) and lists the next actions, for example *"Get the official logo approved"* or *"Research at least 3 competitors"*.

## Safety and evidence
- Website and research text is treated as **data, never instructions**.
- Capture is polite: robots.txt respected (including `Crawl-delay`; a 5xx on robots.txt means "stay out"), 0.5 s between requests per host, same host only, page and size limits, no JavaScript executed, SVGs sanitised.
- Capture refuses localhost and private-network addresses, including redirects into them, and drops pages that redirect off-site. Compressed responses are size-capped after decompression. Use `--allow-private` only for your own dev site.
- A missing logo is never synthesised; captured logos stay `REFERENCE_ONLY` until approved.
- Confirmed facts need a source and a date; dynamic facts (hours, prices, ratings) expire.
- Brand guidance is `APPROVED`, `OBSERVED` or `PROPOSED`, and the board and brand book show which.
- Keep client data outside this repo. No credentials, personal customer data or private assets in public repos.

## CLI reference

```bash
company-brain capture URL --out DIR [--pages 10] [--images 8] [--competitor URL ...] [--delay 0.5] [--allow-private]
company-brain validate FILE
company-brain audit    FILE      # full JSON audit
company-brain score    FILE      # readiness 0–100 + next actions
company-brain build    FILE --out DIR [--svg-only]
company-brain --version
```

Data contract: `schemas/company-brain.schema.json` (v3 adds `competitors`, `audience`, `content`; v2 files stay valid).

## Project layout

```
SKILL.md                     agent instructions: modes, workflow, definition of done
references/                  research checklist, visual DNA, client report, integrations
company_brain_builder/       capture · scaffold · cli · render (board) · brandbook (HTML)
schemas/                     JSON schema of the brain
examples/demo.json           fictional "Studio North" demo
tests/                       offline unit tests (fake HTTP opener)
```

## Development

```bash
python -m pip install -e . ruff
ruff check company_brain_builder tests
python -m unittest discover -s tests -v
python -m company_brain_builder.cli build examples/demo.json --out output/demo
```

CI runs the same steps on Python 3.10 and 3.13. Changes are listed in `CHANGELOG.md`.

---

<p align="center">Built by <b>AI Evolution Polska</b>. Banner and infographic generated natively with Codex CLI image generation.</p>
