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
[ "$(cat "$stamp" 2>/dev/null)" = "$today" ] && exit 0
mkdir -p "$EG_HOME" 2>/dev/null && printf '%s' "$today" > "$stamp" 2>/dev/null

# The python emits the version plus an owner/repo slug normalized from the
# repository field — empty for anything that is not plain github.com, so a
# fork hosted elsewhere gets silence instead of a doomed fetch.
read -r installed slug <<EOF
$(python3 -c '
import json, re, sys
d = json.load(open(sys.argv[1]))
repo = d.get("repository", "")
if isinstance(repo, dict):
    repo = repo.get("url", "")
repo = re.sub(r"^git\+", "", repo).removesuffix(".git").rstrip("/")
m = re.fullmatch(r"(?:https?://github\.com/)?([\w.-]+/[\w.-]+)", repo)
print(d.get("version", ""), m.group(1) if m else "")
' "$root/.claude-plugin/plugin.json" 2>/dev/null)
EOF
[ -n "$installed" ] && [ -n "$slug" ] || exit 0

latest=$(curl -m 2 -fsSL "https://raw.githubusercontent.com/$slug/main/.claude-plugin/plugin.json" 2>/dev/null \
    | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null) || exit 0

# Both strings end up in the agent's context: refuse anything that isn't a
# plain version, so a hostile manifest can't inject instructions here.
is_version() { printf '%s' "$1" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+([.+-][0-9A-Za-z.-]+)?$'; }
is_version "$latest" && is_version "$installed" || exit 0

if [ "$latest" != "$installed" ]; then
    echo "ExplainGate: installed version $installed, but $latest is on main. Suggest the human updates the explaingate plugin in their client (Claude Code: claude plugin marketplace update explaingate, then claude plugin update explaingate@explaingate; Codex: codex plugin update explaingate@explaingate), then restarts the session."
fi
exit 0
