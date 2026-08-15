#!/bin/bash
# SessionStart: once a day, compare the installed plugin version against the
# repository's main branch and mention when an update exists. One small HTTPS
# fetch of plugin.json, hard 2s timeout, every failure silent — a slow network
# must never slow a session, and no update nudge is worth breaking startup.

set -u

EG_HOME="${EXPLAINGATE_HOME:-$HOME/.explaingate}"
root="${CLAUDE_PLUGIN_ROOT:-}"
[ -n "$root" ] && [ -f "$root/.claude-plugin/plugin.json" ] || exit 0

stamp="$EG_HOME/.version-check"
today=$(date +%Y-%m-%d)
[ -f "$stamp" ] && [ "$(cat "$stamp" 2>/dev/null)" = "$today" ] && exit 0
mkdir -p "$EG_HOME" 2>/dev/null && printf '%s' "$today" > "$stamp" 2>/dev/null

read -r installed repo <<EOF
$(python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
repo = d.get("repository", "")
if isinstance(repo, dict):
    repo = repo.get("url", "")
print(d.get("version", ""), repo)
' "$root/.claude-plugin/plugin.json" 2>/dev/null)
EOF
[ -n "${installed:-}" ] && [ -n "${repo:-}" ] || exit 0

raw=$(printf '%s' "$repo" | sed -E 's#(git\+)?https?://github.com/##; s#\.git$##; s#/$##')
[ -n "$raw" ] || exit 0

latest=$(curl -m 2 -fsSL "https://raw.githubusercontent.com/$raw/main/.claude-plugin/plugin.json" 2>/dev/null \
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null) || exit 0

# Both strings end up in the agent's context: refuse anything that isn't a
# plain version, so a hostile manifest can't inject instructions here.
printf '%s' "$latest" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+([.+-][0-9A-Za-z.-]+)?$' || exit 0
printf '%s' "$installed" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+([.+-][0-9A-Za-z.-]+)?$' || exit 0

if [ "$latest" != "$installed" ]; then
    echo "ExplainGate: installed version $installed, but $latest is on main. Suggest the human runs: claude plugin marketplace update explaingate && claude plugin update explaingate@explaingate (then restart the session)."
fi
exit 0
