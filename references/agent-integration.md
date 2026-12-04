# Integration

Install the repository as a skill in any host that reads SKILL.md; the exact discovery path depends on the host. For Codex/Claude-style agent setups, place or link this skill in your configured skills directory and ensure the Python dependencies are available. No provider API key is required for deterministic rendering. The host supplies web research and image-generation capabilities when authorized.

Suggested chained workflow: Company Brain Builder -> Design Canvas / design-system agent (tokens) -> Meta Ads Designer (approved claims + audience + creative brief) -> Social Motion Agent (motion and voice) -> website or SEO agent (offer + CTA + tokens). These are file contracts, not hardwired integrations. Each consumer reads AGENT_CONTEXT.md and brand_tokens.json, and checks its own permissions and output.

Never point two clients at the same output directory. Review before publishing. Private client packs should remain local or in explicitly approved private storage. Use version control for the skill code, not for unapproved client assets.
