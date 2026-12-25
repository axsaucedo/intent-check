# Run a downloaded program in the box: box.sh COMMAND...  It gets none of the caller's variables.
trials=tmp/trials
exec env -i HOME="$trials/home" USER="$USER" TERM=dumb LANG=en_GB.UTF-8 TMPDIR="$trials/tmp" DO_NOT_TRACK=1 \
    PATH="$trials/bin:$trials/cache/cargo/bin:~/.cargo/bin:~/.pixi/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" \
    RUSTUP_HOME="~/.rustup" CARGO_HOME="$trials/cache/cargo" CARGO_BUILD_JOBS=2 UV_CACHE_DIR="$trials/cache/uv" npm_config_cache="$trials/cache/npm" \
    sandbox-exec -f "$(dirname "$0")/box.sb" "$@"
