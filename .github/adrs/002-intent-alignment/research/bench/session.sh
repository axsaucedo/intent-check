# One trial as a Claude session of its own: session.sh NAME FOLDER PROMPT-FILE [options for claude]
# The session gets none of the caller's variables and none of the owner's settings. Its commands run in the sandbox of settings.json.
set -eu
trials=tmp/trials
name=$1; folder=$2; prompt=$3; shift 3
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$trials/runs/$name"
# Each session sees its own folder and the tools, and not the other trials.
sed "s|@FOLDER@|$folder|g" "$here/settings.json" > "$trials/runs/$name/settings.json"
cd "$folder"
start=$(date +%s)
env -i HOME="$HOME" USER="$USER" TERM=dumb LANG=en_GB.UTF-8 TMPDIR="$trials/tmp" \
    PATH="$trials/bin:$HOME/.cargo/bin:$HOME/.pixi/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" \
    CARGO_HOME="$trials/cache/cargo" UV_CACHE_DIR="$trials/cache/uv" npm_config_cache="$trials/cache/npm" XDG_CONFIG_HOME="$trials/home" \
    CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=3600000 CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 GIT_CONFIG_GLOBAL="$trials/home/gitconfig" CLAUDE_CODE_TMPDIR="$trials/tmp" DO_NOT_TRACK=1 OPENSPEC_TELEMETRY=0 \
    "$HOME/.local/bin/claude" -p --model opus --setting-sources project --settings "$trials/runs/$name/settings.json" --strict-mcp-config \
    --permission-mode dontAsk --no-session-persistence --verbose --output-format stream-json "$@" \
    < "$prompt" > "$trials/runs/$name/stream.jsonl" 2> "$trials/runs/$name/stderr.txt" || echo "exit $?" >> "$trials/runs/$name/stderr.txt"
echo "$name $(( $(date +%s) - start )) s" | tee "$trials/runs/$name/seconds.txt"
