#!/bin/bash
# Install a native git pre-push hook in the current repo so pushes from a
# plain terminal are gated too, not just pushes made through a coding agent.
# Escape hatch: git push --no-verify.

set -eu

git_dir=$(git rev-parse --git-dir)
hook="$git_dir/hooks/pre-push"

if [ -e "$hook" ]; then
    echo "A pre-push hook already exists at $hook — not overwriting." >&2
    echo "Append the ExplainGate check yourself if you want both." >&2
    exit 1
fi

cat > "$hook" <<'HOOK'
#!/bin/bash
# ExplainGate: you can't push what you can't explain. (git push --no-verify skips.)
git_dir=$(git rev-parse --git-dir)
head_sha=$(git rev-parse HEAD)
marker="$git_dir/explaingate/passed"
if [ -f "$marker" ] && [ "$(cat "$marker" 2>/dev/null)" = "$head_sha" ]; then
    exit 0
fi
echo "" >&2
echo "ExplainGate: HEAD hasn't been explained yet." >&2
echo "Run the ExplainGate quiz in your coding agent, pass it, then push." >&2
echo "(Deliberate skip: git push --no-verify)" >&2
exit 1
HOOK

chmod +x "$hook"
echo "Installed ExplainGate pre-push hook at $hook"
