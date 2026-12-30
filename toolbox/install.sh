#!/usr/bin/env bash
# Install the toolbox plugins for Claude Code. Safe to run again.
# Usage: toolbox/install.sh              install the default set
#        toolbox/install.sh caveman ...  install only the named plugins
# A plugin that fails is reported and skipped, so a cloud session still starts.
set -u
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
default="ui-ux-pro-max taste-skill impeccable archify understand-anything diagram-design
agent-reach last30days graphify exa context7 superpowers example-skills blog-writer geo-seo
open-seo marketing-skills humanizer ai-marketing ai-marketing-skills paid-ads
social-media-skills hyperframes remotion viral-content n8n-skills n8n-mcp composio
browser-use playwright"
[ "$#" -gt 0 ] && default="$*"
command -v claude >/dev/null || { echo "Claude Code is not installed; skipping toolbox"; exit 0; }
claude plugin marketplace add "$root" || { echo "Could not add the toolbox"; exit 0; }
ok=0; failed=""
for name in $default; do
  if claude plugin install "$name@jelly-toolbox" --scope user </dev/null >/dev/null 2>&1; then
    ok=$((ok + 1))
  else
    failed="$failed $name"
  fi
done
echo "Toolbox: $ok installed${failed:+, failed:$failed}"
exit 0
