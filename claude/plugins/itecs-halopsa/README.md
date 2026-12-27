# ITECS HaloPSA

Use the [technician skill](skills/halopsa-mcp/SKILL.md) for tool selection, [ticket actions](skills/halopsa-mcp/references/ticket-actions.md) for changes and the [opportunity workflow](skills/sales-opportunity-workflow/SKILL.md) for sales. See the [client support skill](skills/service-desk-client-troubleshooting/SKILL.md) and [RELAY runtime](runtime/itecs-relay/README.md) for optional support conversations.

## What changed in 0.19.1

The ticket lookup help uses a fictional reference, `ITECS-0000123`. All 67 tools and existing connection settings work as before.

Verify `connector_version: 0.19.1` in a new session.

## What changed in 0.19.0

- Use `halopsa.search` for a cross-entity query. Identify the match by its table and ID. Different record types can share an ID.
- Find saved reports with `halopsa.reports.list` and run one by ID with `halopsa.reports.run` (`read:reporting`). The report definition determines which client, invoice and period filters apply. Halo returns all rows on each run. The connector returns one page of rows and the total. Use a consistent period when paging.
- Use `halopsa.invoices.update` for a one-time invoice header and `halopsa.invoices.update_lines` for specific line edits and additions. Read the detailed invoice for line IDs. The invoice lists forward `contract_id`, `datesearch` and `ready_for_invoicing`. Halo can return the same one-time records with the readiness flag set. Confirm eligibility from the record or a saved report.
- Create a recurring invoice with `halopsa.recurring_invoices.create`, a client, a name, lines and an optional schedule. Use a stable `idempotency_key` to find an earlier creation. Use `halopsa.recurring_invoices.update` with the negative recurring invoice ID to change its header, disabled state or recurrence. Use the detailed schedule for tenant-specific values. Supply only changes, for example `nextcreationdate`. The connector retains the schedule ID and recurrence fields. Use `halopsa.recurring_invoices.update_lines` for lines.
- Use `halopsa.contracts.close` with the numeric terminal status from this tenant, end timestamp and current `last_modified`. This immediately deactivates the agreement, stops rolling renewal and turns off contract invoicing. Check the linked recurring invoices returned in the result. Closing the contract leaves those separate schedules unchanged.
- Use `halopsa.projects.update_status` to set an available closed status. Check the saved ID and status in the readback. For a workflow resolution, use the native ticket action when available.
- For project and opportunity time, pass the record ID as `ticket_id` to `halopsa.ticket_actions.create_time_entry`. To email an opportunity's sales contact, set `opportunity_contact` on `halopsa.ticket_actions.send_email`. Supply an available email-capable `outcome_id` if Email User is absent. An outbound action confirms Halo recorded the send. Delivery requires separate evidence.
- Use `halopsa.opportunities.close` for a direct closed status and sales disposition. Read the applicable closed status and the tenant's won or lost category first. Zero is a valid category. For workflow transitions or delivery handoff use `halopsa.opportunities.execute_workflow_action`. The tool recognizes actions offered at every step and checks for a newly linked project after a configured child-project action.
- Resolve charge rates with `halopsa.metadata.list` and `kind: charge_rates`. Include the client and contract IDs for overrides. Archive a company or contact by setting `inactive: true` with `halopsa.clients.update` or `halopsa.users.update`.

## Install From The ITECS Marketplace

Register the GitHub marketplace once and install the plugin. The commands work on macOS, Linux and Windows 11.

Codex:

```bash
codex plugin marketplace add ITECS-Dallas/agent-skills
codex plugin add itecs-halopsa@itecs-agent-skills
```

Claude Code:

```bash
claude plugin marketplace add ITECS-Dallas/agent-skills
claude plugin install itecs-halopsa@itecs-agent-skills
```

Run the platform setup above on a fresh machine. Both hosts use the same command-backed config. Start a new session after setup.

## Refresh an existing installation

Before updating HaloPSA in Codex on Windows 11, quit Codex Desktop if open and close Codex CLI sessions running HaloPSA. Run the Codex update commands from a separate PowerShell terminal. Windows can lock the connector executable while a session uses it.

Codex:

```bash
codex plugin marketplace upgrade itecs-agent-skills
codex plugin add itecs-halopsa@itecs-agent-skills
```

Claude Code:

```bash
claude plugin marketplace update itecs-agent-skills
claude plugin update itecs-halopsa@itecs-agent-skills
```

If the marketplace list points to a local folder, pull that checkout before updating the plugin or switch to the [GitHub registration](https://github.com/ITECS-Dallas/agent-skills#get-the-plugins-and-keep-them-updated). Claude Code's marketplace includes the native plugin manifest and launcher.

If Codex reports `failed to back up plugin cache entry: Access is denied. (os error 5)` during `codex plugin add`, close any remaining sessions running the HaloPSA connector and retry `codex plugin add itecs-halopsa@itecs-agent-skills` from PowerShell. Keep the existing HaloPSA config and 1Password setup. If a Claude Code update independently reports a cache or file lock while a session is using HaloPSA, close the affected Claude Code app or session and retry from PowerShell.

Once the update succeeds, start a new Codex or Claude Code session. Call `halopsa.servers.list` with `include_status: true` to verify the connector version, authenticated agent and scope coverage. Use `check_updates: true` to compare with the published marketplace. The optional `scripts/doctor --discover` checks the package's MCP tool surface, and `scripts/doctor` reports the local package version. Marketplace updates preserve the external 1Password configuration.

## Runtime Configuration

Store live HaloPSA config and credentials outside this repository:

```text
~/.codex/halopsa-mcp/config.json
```

The launcher uses this config path by default:

```bash
~/.codex/halopsa-mcp/config.json
```

Set `HALOPSA_MCP_CONFIG` in the environment that starts Codex or Claude Code to use another config file. For macOS or Linux:

```bash
export HALOPSA_MCP_CONFIG=/absolute/path/to/config.json
```

For Windows PowerShell:

```powershell
$env:HALOPSA_MCP_CONFIG = 'C:/path/to/config.json'
```

Launch the host from that environment. Restart the host if it was already running.

### First-time setup

Existing configurations remain in place. For a new managed configuration, place the supplied `halopsa.txt` in `~/.config/itecs-agent-skills/`. Its first line is the approved HTTPS origin without a trailing slash. The second is a command-backed credential reference with a `{technician}` placeholder. For example, a synthetic profile could contain

```text
https://halo.example.test
op://Example/Helpdesk {technician}
```

Run the appropriate script from the installed plugin with your own technician name. The script checks the agent, configured endpoints, scopes and OAuth response before writing command references. Existing configurations require an explicit `--force` or `-Force` for replacement.

```bash
scripts/configure-halopsa-mcp-macos.sh --technician "Example Technician"
scripts/configure-halopsa-mcp-linux.sh --technician "Example Technician"
```

```powershell
.\scripts\configure-halopsa-mcp-windows.ps1 -TechnicianName "Example Technician"
```

## Supported Platforms

The launcher downloads and verifies the runtime for the following targets:

- macOS Apple Silicon: `darwin-arm64`
- macOS Intel: `darwin-amd64`
- Linux x64: `linux-amd64`
- Linux ARM64: `linux-arm64`
- Windows 11 x64: `windows-amd64.exe`
- Windows 11 ARM64: `windows-arm64.exe`

The plugin launcher uses Git's own `/bin/bash`. Windows 11 machines need Git for Windows available as `git` on PATH; a WSL `bash.exe` earlier on PATH is not selected. It resolves the default config from `%USERPROFILE%`, so PowerShell setup and both hosts use the same file.

## Tool Surface

The MCP server exposes the current HaloPSA tools:

- `halopsa.servers.list`
- `halopsa.search`
- `halopsa.reports.list`
- `halopsa.reports.run`
- `halopsa.metadata.list`
- `halopsa.agents.me`
- `halopsa.clients.list`
- `halopsa.clients.get`
- `halopsa.invoices.list`
- `halopsa.invoices.get`
- `halopsa.invoices.update`
- `halopsa.invoices.update_lines`
- `halopsa.recurring_invoices.list`
- `halopsa.recurring_invoices.get`
- `halopsa.recurring_invoices.create`
- `halopsa.recurring_invoices.update`
- `halopsa.contracts.list`
- `halopsa.contracts.get`
- `halopsa.contracts.create`
- `halopsa.contracts.update`
- `halopsa.contracts.close`
- `halopsa.purchase_orders.list`
- `halopsa.purchase_orders.get`
- `halopsa.projects.list`
- `halopsa.projects.get`
- `halopsa.projects.create`
- `halopsa.projects.update`
- `halopsa.projects.update_status`
- `halopsa.tickets.list`
- `halopsa.tickets.get`
- `halopsa.ticket_statuses.list`
- `halopsa.ticket_actions.list`
- `halopsa.ticket_outcomes.list`
- `halopsa.ticket_outcomes.get`
- `halopsa.ticket_actions.start_work`
- `halopsa.ticket_actions.resolve`
- `halopsa.ticket_actions.send_email`
- `halopsa.ticket_actions.create_public_note`
- `halopsa.ticket_actions.create_private_note`
- `halopsa.ticket_actions.create_time_entry`
- `halopsa.tickets.create`
- `halopsa.tickets.update`
- `halopsa.tickets.update_status`
- `halopsa.opportunities.list`
- `halopsa.opportunities.create`
- `halopsa.opportunities.update`
- `halopsa.opportunities.close`
- `halopsa.opportunities.execute_workflow_action`
- `halopsa.clients.create`
- `halopsa.users.create`
- `halopsa.attachments.list`
- `halopsa.attachments.upload`
- `halopsa.tickets.audit`
- `halopsa.time_entries.list`
- `halopsa.assets.list`
- `halopsa.assets.get`
- `halopsa.ticket_actions.update`
- `halopsa.ticket_actions.delete`
- `halopsa.clients.update`
- `halopsa.users.update`
- `halopsa.sites.update`
- `halopsa.assets.create`
- `halopsa.assets.update`
- `halopsa.invoices.sync_to_accounting`
- `halopsa.invoices.create`
- `halopsa.invoices.approve`
- `halopsa.recurring_invoices.update_lines`

Exact ticket reads accept ITECS references such as `ITECS-0000123`. For a status change, native closure, screenshot upload, or a standalone email to the designated contact, see [ticket actions](skills/halopsa-mcp/references/ticket-actions.md).

Ticket action reads support conversation/public filters, date windows and optional email HTML. Keep `agent_only` false to include client replies, and preserve action IDs/authorship when continuing a conversation.

Technicians can request a ticket or project in ordinary chat. The agent resolves supplied names to HaloPSA IDs and asks concise follow-up questions only when required values remain missing; technicians do not compose tool payloads. Ticket and project creation require at least one category ID plus positive HaloPSA impact and urgency values. Opportunities use `halopsa.opportunities.create` instead, which needs no support classification and enforces the opportunity type's own mandatory fields.

## Packaged reporting and diagnostics

ITECS Billing Audit provides source Excel/JSON reports and the staged reconciliation commands without Go or a developer checkout. Use its `scripts/run-source-report halopsa -month YYYY-MM -json-only=false -out-dir /absolute/output/path`. Ordinary lookups continue to use this plugin's MCP tools.

Run `scripts/doctor` for optional local version, platform and config-presence diagnostics (Python 3). Add `--discover` to list the actual MCP tools; discovery starts the configured server and resolves its credential commands but invokes no vendor operation. Config contents and credential values are not printed. `BUILD-MANIFEST.json` records the source revision, platform binaries and SHA-256 hashes.
