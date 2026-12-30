# Toolbox

Third-party Claude Code tools, set up from a list of 48 shared on Instagram.
Each GitHub plugin is pinned to the commit that was checked on 30 December 2026,
so a later change by its author does not reach you until you update the pin.

## Install

```bash
bash toolbox/install.sh            # the default set of 30
bash toolbox/install.sh caveman    # one tool by name
claude plugin uninstall caveman@jelly-toolbox
```

Cloud sessions do not load plugins that a repository declares. There, the
environment's setup script has to run `install.sh` before Claude starts.

## Available, but not installed by default

| Tool | Why it is off |
|---|---|
| `caveman` | Makes every reply terse, in every session |
| `ponytail` | Changes how Claude codes in every session |
| `session-memory` (Claude-Mem) | Records your sessions, private ones included |
| `mcp-search-console` | Needs your Google credentials first |

## Not in the toolbox

| Tool | Reason |
|---|---|
| Claude SEO | This repository |
| Firecrawl, Google Workspace | Use the claude.ai connectors |
| Resend, PostHog, ElevenLabs | Need your account; available as claude.ai connectors |
| DataForSEO | Needs a paid account; see `extensions/dataforseo` |
| Google Ads, Google Analytics, Meta Ads, Facebook Ads | Need your ad or analytics credentials |
| Ads Audit | Older copy of Claude Ads, with the same skill names |
| Postiz, Activepieces | Full apps that need their own server |

## Before you use these

- `agent-reach`, `graphify` and `browser-use` also need their own command-line
  program. Do not run `pip install agent-reach`: that name on PyPI belongs to a
  different project. Follow the Agent Reach README instead.
- `last30days` can read your browser's login cookies for X and Reddit. It asks
  first. Say no if you do not want that.
- `impeccable` and `graphify` are installed as skills only. Their hooks, which
  run on every edit or search, are left out.
- `exa` and `context7` need `mcp.exa.ai` and `mcp.context7.com` to be reachable.
