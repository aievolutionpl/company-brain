# Integration

Install the repository as a skill in any host that reads `SKILL.md` (Hermes, Claude Code, Codex, OpenClaw…), then `pip install .` so the `company-brain` command is available. No API key is needed: capture uses the standard library, rendering is deterministic. The host agent supplies web search, browsing, vision and (when authorised) image generation.

## Pack → downstream agents (file contracts, not hard-wired integrations)
| Consumer | Reads |
|---|---|
| Any agent, every task | `COMPANY_BRAIN.md` or the short `AI/AGENT_CONTEXT.md` |
| Dedicated company assistant / chatbot | `AI/SYSTEM_PROMPT.md` + `Data/approved_claims.json` |
| Content, social, newsletter | `AI/CONTENT_PLAYBOOK.md`, `Branding/brand_tokens.json`, approved assets |
| Ads (Meta/Google) | `Data/approved_claims.json`, `audience[]`, `AI/creative_brief.md`, tokens |
| Web / landing page | `Branding/brand_tokens.css`, offer facts, CTAs, assets |
| Sales / outreach | `Research/COMPETITORS.md`, audience objections, approved claims |
| Design / video | `Branding/brand_guidelines.png`, `Branding/brandbook.html`, photo + motion direction |

Each consumer checks its own permissions and still reviews before publishing.

## Workspace hygiene
- One folder per client; never point two clients at the same output (the CLI refuses a different slug).
- Private client packs stay local or in explicitly approved private storage.
- Version-control the skill code, not client data or unapproved assets.
