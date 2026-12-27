#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
PLATFORM="${1:-Darwin}"
case "$PLATFORM" in
  Darwin) ENTRYPOINT=macos ;;
  Linux) ENTRYPOINT=linux ;;
  *) printf 'Unsupported test platform.\n' >&2; exit 2 ;;
esac
CONFIGURATOR="$ROOT/scripts/configure-halopsa-mcp-$ENTRYPOINT.sh"
TEST_ROOT=$(mktemp -d "${TMPDIR:-/tmp}/halopsa-config-test.XXXXXX")
cleanup() {
  rm -rf "$TEST_ROOT"
}
trap cleanup EXIT

export HOME="$TEST_ROOT/home"
mkdir -p "$HOME/.config/itecs-agent-skills"
printf 'https://halo.example.test\nop://Example/Test {technician}\n' > "$HOME/.config/itecs-agent-skills/halopsa.txt"
FAKE_BIN="$TEST_ROOT/bin"
mkdir -p "$FAKE_BIN"

cat >"$FAKE_BIN/uname" <<EOF
#!/usr/bin/env bash
printf '%s\\n' '$PLATFORM'
EOF
chmod +x "$FAKE_BIN/uname"

cat >"$FAKE_BIN/op-itecs" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
[[ "$1" == read ]]
case "$2" in
  */HALO_CLIENT_ID) printf 'test-client-id' ;;
  */HALO_CLIENT_SECRET) printf 'test-client-secret' ;;
  */HALO_SCOPE) printf '%s' "${TEST_HALO_SCOPE:-read:tickets edit:tickets}" ;;
  */HALO_AGENT) printf '%s' "${TEST_HALO_AGENT:-Example Technician}" ;;
  */HALO_BASE_URL) printf 'https://halo.example.test/api' ;;
  */HALO_TOKEN_URL) printf 'https://halo.example.test/auth/token' ;;
  *) exit 1 ;;
esac
EOF

cat >"$FAKE_BIN/curl" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
while IFS= read -r _; do :; done
printf '%s' "${TEST_HTTP_CODE:-200}"
EOF
chmod +x "$FAKE_BIN/op-itecs" "$FAKE_BIN/curl"

CONFIG_PATH="$TEST_ROOT/config.json"
PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" \
  --technician "Example Technician" \
  --op-command "$FAKE_BIN/op-itecs" \
  --config "$CONFIG_PATH" >/dev/null

node - "$CONFIG_PATH" "$FAKE_BIN/op-itecs" <<'EOF'
const fs = require('fs');
const [configPath, opPath] = process.argv.slice(2);
const raw = fs.readFileSync(configPath, 'utf8');
const config = JSON.parse(raw);
const server = config.servers?.[0];
if (!server) throw new Error('missing server config');
const prefix = 'op://Example/Test Example Technician';
const expected = {
  client_id_command: [opPath, 'read', `${prefix}/HALO_CLIENT_ID`],
  client_secret_command: [opPath, 'read', `${prefix}/HALO_CLIENT_SECRET`],
  scope_command: [opPath, 'read', `${prefix}/HALO_SCOPE`]
};
for (const [key, value] of Object.entries(expected)) {
  if (JSON.stringify(server[key]) !== JSON.stringify(value)) {
    throw new Error(`${key} does not match the command-backed reference`);
  }
}
if (raw.includes('test-client-id') || raw.includes('test-client-secret')) {
  throw new Error('config contains a resolved credential');
}
if (server.base_url !== 'https://halo.example.test/api' || server.token_url !== 'https://halo.example.test/auth/token') {
  throw new Error('config contains an unexpected HaloPSA endpoint');
}
EOF

node - "$CONFIG_PATH" <<'EOF'
const fs = require('fs');
if ((fs.statSync(process.argv[2]).mode & 0o777) !== 0o600) throw new Error('config mode is not 600');
EOF

if PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --op-command "$FAKE_BIN/op-itecs" --config "$CONFIG_PATH" >/dev/null 2>&1; then
  printf 'expected existing config protection to fail\n' >&2
  exit 1
fi

PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --op-command "$FAKE_BIN/op-itecs" --config "$CONFIG_PATH" --force >/dev/null

MISMATCH_CONFIG="$TEST_ROOT/mismatch.json"
if TEST_HALO_AGENT="Another Technician" PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --op-command "$FAKE_BIN/op-itecs" --config "$MISMATCH_CONFIG" >/dev/null 2>&1; then
  printf 'expected HALO_AGENT mismatch to fail\n' >&2
  exit 1
fi
[[ ! -e "$MISMATCH_CONFIG" ]] || { printf 'mismatch config was written\n' >&2; exit 1; }

SALES_CONFIG="$TEST_ROOT/sales.json"
TEST_HALO_SCOPE="read:tickets edit:tickets read:customers edit:customers read:sales edit:sales" PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --op-command "$FAKE_BIN/op-itecs" --config "$SALES_CONFIG" >/dev/null
[[ -s "$SALES_CONFIG" ]] || { printf 'sales scope config was not written\n' >&2; exit 1; }

SCOPE_CONFIG="$TEST_ROOT/scope.json"
if TEST_HALO_SCOPE="read:tickets edit:tickets read:distributionlists" PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --op-command "$FAKE_BIN/op-itecs" --config "$SCOPE_CONFIG" >/dev/null 2>&1; then
  printf 'expected prohibited scope to fail\n' >&2
  exit 1
fi
[[ ! -e "$SCOPE_CONFIG" ]] || { printf 'scope config was written\n' >&2; exit 1; }

OAUTH_CONFIG="$TEST_ROOT/oauth.json"
if TEST_HTTP_CODE=401 PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --op-command "$FAKE_BIN/op-itecs" --config "$OAUTH_CONFIG" >/dev/null 2>&1; then
  printf 'expected OAuth rejection to fail\n' >&2
  exit 1
fi
[[ ! -e "$OAUTH_CONFIG" ]] || { printf 'OAuth failure config was written\n' >&2; exit 1; }

# Linux should use the existing prompt-free wrapper on PATH without a new secret store.
if [[ "$PLATFORM" == Linux ]]; then
  DEFAULT_CONFIG="$TEST_ROOT/default-linux.json"
  PATH="$FAKE_BIN:$PATH" "$CONFIGURATOR" --technician "Example Technician" --config "$DEFAULT_CONFIG" >/dev/null
  node - "$DEFAULT_CONFIG" "$FAKE_BIN/op-itecs" <<'EOF'
const fs = require('fs');
const server = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).servers[0];
if (server.client_secret_command[0] !== process.argv[3]) throw new Error('Linux did not resolve op-itecs from PATH');
EOF
fi

printf '%s HaloPSA configurator tests passed\n' "$PLATFORM"
