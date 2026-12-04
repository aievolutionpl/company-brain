# Integration

Install the repository as a skill in any host that reads `SKILL.md` (Hermes, Claude Code, Codex, OpenClaw…), then `pip install .` so the `company-brain` command is available. No API key is needed: capture uses the standard library, rendering is deterministic. The host agent supplies web search, browsing, vision and (when authorised) image generation.

## Pack → downstream agents (file contracts, not hard-wired integrations)
| Consumer | Reads |
|---|---|
| Any agent, every task | `AGENT_CONTEXT.md` |
| Dedicated company assistant / chatbot | `SYSTEM_PROMPT.md` + `approved_claims.json` |
| Content, social, newsletter | `CONTENT_PLAYBOOK.md`, `brand_tokens.json`, approved assets |
| Ads (Meta/Google) | `approved_claims.json`, `audience[]`, `creative_brief.md`, tokens |
| Web / landing page | `brand_tokens.css`, offer facts, CTAs, assets |
| Sales / outreach | `COMPETITORS.md`, audience objections, approved claims |
| Design / video | `brand_guidelines.png`, `brandbook.html`, photo + motion direction |

Each consumer checks its own permissions and still reviews before publishing.

## Workspace hygiene
- One folder per client; never point two clients at the same output (the CLI refuses a different slug).
- Private client packs stay local or in explicitly approved private storage.
- Version-control the skill code, not client data or unapproved assets.
