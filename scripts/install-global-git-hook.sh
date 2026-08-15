#!/bin/bash
# Enforce the ExplainGate push gate for EVERY repo this user touches, including
# pushes from a plain terminal. Uses git's global core.hooksPath, and the
# installed hook delegates to any repo-local pre-push hook so repos with their
# own hooks (husky, lefthook, ...) keep working.
# Escape hatch: git push --no-verify.

set -eu

hooks_dir="${EXPLAINGATE_HOME:-$HOME/.explaingate}/git-hooks"
mkdir -p "$hooks_dir"

existing=$(git config --global core.hooksPath || true)
if [ -n "$existing" ] && [ "$existing" != "$hooks_dir" ]; then
    echo "core.hooksPath is already set to: $existing — not overwriting." >&2
    echo "Merge the ExplainGate pre-push into that directory yourself." >&2
    exit 1
fi

cat > "$hooks_dir/pre-push" <<'HOOK'
#!/bin/bash
# ExplainGate: you can't push what you can't explain. (git push --no-verify skips.)

# Delegate to the repo's own pre-push hook first, so core.hooksPath doesn't
# silently disable husky/lefthook/local hooks.
git_dir=$(git rev-parse --git-dir)
local_hook="$git_dir/hooks/pre-push"
if [ -x "$local_hook" ]; then
    "$local_hook" "$@" || exit $?
fi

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

chmod +x "$hooks_dir/pre-push"
git config --global core.hooksPath "$hooks_dir"
echo "Installed global ExplainGate pre-push gate at $hooks_dir"
echo "Every repo now requires an ExplainGate pass to push. Undo with:"
echo "  git config --global --unset core.hooksPath"
