# N-central Direct REST MCP

Read-only access to a self-hosted N-central server using the official REST API and official MCP Go SDK. The connector never changes SSO providers, users, roles, devices or scripts. The service supports managed and per-user API readers. Entra/SSO accounts do not need duplicate local identities. REST token authentication is separate from interactive Entra SSO.

## Tools

- `ncentral_rest.servers.list`: configured servers; no credentials or network access.
- `ncentral_rest.org_units.list`: one page of organizations, including customers and sites.
- `ncentral_rest.customers.list`: all visible customers after complete organization pagination.
- `ncentral_rest.devices.list`: one page of devices, including `isProbe`.
- `ncentral_rest.devices.get`: exact device ID and its current inventory fields.
- `ncentral_rest.inventory.summary`: complete customer/site/device counts, with probes and non-probe devices counted separately.

The only POST route is `/api/auth/authenticate`, which exchanges a User-API JWT for a short-lived access token. All data routes are fixed GET endpoints. There is no generic HTTP, script, remote-control, mutation or write-mode tool. Redirects are rejected. Auth tokens are kept in memory per configured server. Expired access tokens are re-exchanged; one data HTTP 401 permits one reauthentication, while 403, 429 and server errors are surfaced without retries. Source warnings, malformed records, inconsistent counts, duplicate IDs and changed pagination totals fail closed. Collections are live reads, not atomic snapshots or billing artifacts.

## First-time setup

The launcher uses your existing `~/.codex/ncentral-mcp/config.json` or `NCENTRAL_MCP_CONFIG`. For a new machine, adapt [config.example.json](config.example.json) or use the managed profile and the approved `op-itecs` wrapper.

Place `ncentral.txt` under `~/.config/itecs-agent-skills/` with the service origin on line one and the credential reference on line two. An example profile looks like this.

```text
https://ncentral.example.test
op://Example/Inventory/credential
```

The first launch creates the default configuration from the profile without resolving a token. Existing or explicitly selected configurations take precedence.

### Custom configurations

Existing configuration files are preserved, including custom per-technician credentials and server scope. `NCENTRAL_MCP_CONFIG` selects an explicit config; a missing explicit path fails instead of creating defaults. To use a different server or a technician's own existing User-API JWT, copy `config.example.json`, set the HTTPS origin, and use an approved absolute credential command referencing the concealed `credential` field in credential manager. Never put JWTs, Entra passwords or access tokens in configuration, `.env`, source, logs or chat.

A valid token proves authentication, not complete fleet coverage. Compare the expected customer/device scope with the console. Do not treat missing access as an empty fleet.

## Install from marketplace

```bash
codex plugin marketplace upgrade itecs-agent-skills
codex plugin add itecs-ncentral-rest@itecs-agent-skills
```

Start a new chat after installation. The first MCP launch performs the automatic setup above. This plugin uses `ncentral_rest`; the separately available `itecs-ncentral` plugin uses the official hosted GraphQL MCP and has different identity prerequisites. Neither path is an automatic fallback for the other. Do not enable the hosted plugin for a direct-REST setup unless it is independently configured and needed.
