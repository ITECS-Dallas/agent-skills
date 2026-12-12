# ITECS HaloPSA for Atlas

Version 0.19.0 packages 67 typed tools (30 reads and 37 writes) for macOS, Windows and Linux. Both hosts use the same connector and existing 1Password configuration.

See [the runtime workflow](skills/halopsa-mcp/SKILL.md) for current operation behavior and [Linux support-agent setup](docs/linux-support-agent.md) for ChatGPT subscription authentication, packaging and the canonical `/home/itecs/US1` documentation workspace. The optional [client troubleshooting and how-to skill](skills/service-desk-client-troubleshooting/SKILL.md) continues replies on an existing ticket and closes only after the client clearly confirms resolution or intended task completion. Start a new Codex or Claude Code session after updating the plugin.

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

Verify `connector_version: 0.19.0` in a new session.

## What changed in 0.18.5

- **Recurring line edits no longer reprice discounted lines.** HaloPSA recomputes every line priced as a list price less a percentage whenever any line of the recurring invoice is edited, applying the percent to the already discounted price, so 0.18.4 edits raised those prices (for example 118.75 to 119.0625). `halopsa.recurring_invoices.update_lines` now refuses, before writing, any edit after which HaloPSA would change a line's price, and names the `{line_id, unit_price}` entries to add. A unit price set on a discounted line is written as a flat price with no discount, which HaloPSA keeps. An unrequested price change in the readback is reported as a billing error.

## What changed in 0.18.4

- **Recurring invoice line edits without the browser.** `halopsa.recurring_invoices.update_lines` changes an existing line's quantity, unit price, description, long description or inactive flag by recurring invoice id (negative, for example `-51`) and line id (for example `203`), and `add_lines` appends lines. Only the named lines and changed fields are sent, as HaloPSA's recurring invoice screen does, so other lines and pro-rata entries are left as they are. The preview shows current and new values, pending pro-rata and the active-line total; `confirm: true` writes once and verifies every change and that nothing else changed. Set `inactive: true` to stop a line billing; lines are not deleted. Needs `edit:invoices`.

Existing 1Password-backed settings are reused.

## What changed in 0.18.2

- **Native ticket Resolve and Close.** `halopsa.ticket_actions.resolve` uses the current workflow action, resolution note and the technician’s explicit Email User choice. Report the action and resulting ticket status from readback, including pending client confirmation.
- **New time entries.** The technician skills ask which rate to use when a request leaves it unspecified, wait for the answer before posting, and verify the exact rate saved in HaloPSA.

Existing 1Password-backed settings are reused. Verify `connector_version: 0.18.2` in a new session.

## What changed in 0.18.1

- **Named billing rates.** Pass an exact `charge_rate` directly when it is known. For discovery, `halopsa.metadata.list` with `kind: charge_rates` and a `contract_id` includes rates limited to that contract. Supply an entry-level `contract_ref`, `contract_id` or `clear_contract` to change where that entry bills.
- **Windows and custom configuration.** Native Claude Code packages preserve Bash launcher line endings on Windows. Codex forwards `HALOPSA_MCP_CONFIG` to the HaloPSA server when set in the host environment.
- **Technician skills.** Skill entry points identify the first tool for the task and link to the detailed procedures. The portable source-extraction skill is now `halopsa-billing-development` in ITECS Agent Skills 0.2.1.

Existing 1Password-backed settings are reused. Verify `connector_version: 0.18.1` in a new session.

## What changed in 0.18.0

A time entry can now bill to a contract other than its ticket's. Before, every entry took the ticket's linked contract, so infrastructure work logged on a ticket linked to a development contract landed on the development contract and had to be moved by hand.

- **Choose the entry's contract:** `halopsa.ticket_actions.create_time_entry` accepts `contract_ref` (for example `MSPCUST-ISM`) or `contract_id` to bill the entry to another contract of the ticket's client, or `clear_contract` to bill it to no contract, for example migration work on No Charge. A contract of another client, or one that is inactive, expired or not started, is refused. Without these parameters the entry bills to the ticket's contract as before.
- **The preview shows both contracts:** the entry's contract beside the ticket's, in `context.contract` and in the preview text. It warns when they differ and when the charge rate is limited to a different contract (for example a `[DEVOPS]` rate on a ticket linked to a development contract).
- **Verified:** the readback checks the entry's contract. If HaloPSA stores a different contract on create, the connector sets it with one update of the new entry and reports it as `contract_correction`. A contract HaloPSA won't store is reported, not retried.
- **Contract-limited charge rates resolve by name:** HaloPSA's charge rate list leaves out rates limited to a contract, such as `[DEVOPS]`. The connector now also reads the list for the entry's and ticket's contracts.
- **Moving an entry:** `halopsa.ticket_actions.update` accepts `clear_contract` and checks a contract against the ticket's client.

No configuration change. After updating, `halopsa.servers.list` with `include_status: true` should report `connector_version` 0.18.0.

## What changed in 0.17.0

These tools replace the Halo screens that were driven through the browser. Each one previews, writes once, and returns the record read back from HaloPSA. When nothing needs writing, it reports `already_done` or `duplicate` with the existing record instead of writing again.

- **New invoice tools:**
  - `halopsa.invoices.create` makes a one-time invoice with lines, credit lines and lines copied from a recurring invoice. Pass an `idempotency_key` such as `mdr-2026-10`: a rerun returns the invoice already created, and a matching invoice made elsewhere is reported as a duplicate.
  - `halopsa.invoices.sync_to_accounting` pushes an invoice to QuickBooks Online, as the Sync button does. An unchanged, already-synced invoice is reported as done.
  - `halopsa.invoices.approve` approves or rejects an invoice awaiting your approval.
- **No double posting:** private notes and time entries are checked against the ticket's existing actions, so an entry Codex or another session already posted is not logged twice. `allow_duplicate` overrides this only when a second copy is intended.
- **Exact time:** `minutes` sets a time entry's duration exactly. Hours are rounded to the whole minute Halo stores, and the readback checks the exact minute.
- **Status:** `halopsa.tickets.update_status` reports a ticket already in the requested status as done and reads the status back after a change.

The invoice tools need `edit:invoices` in your Vault item's `HALO_SCOPE` and in the HaloPSA API application. Every other tool works without changes. After updating, `halopsa.servers.list` with `include_status: true` should report `connector_version` 0.17.0 and the `invoices_write` group.

## What changed in 0.16.1

On macOS, a session left open across a plugin upgrade no longer loses HaloPSA. Before this release, a session whose connector had started but not yet called HaloPSA when an upgrade landed failed every call with `tls: failed to verify certificate: SecPolicyCreateSSL error: 0` until it restarted.

That error isn't a certificate problem. The upgrade deletes the previous release's folder, and the connector could then no longer build its macOS certificate policy. The connector now prepares the macOS certificate verifier when it starts, so an open session keeps working on the version it started with until you restart it.

Certificate checks are unchanged, and all 53 tools work as they did in 0.16.0.

Sessions already running 0.16.0 or earlier don't have the fix. Install 0.16.1 with the same commands as 0.16.0 below, then restart open sessions.

If a session still reports `SecPolicyCreateSSL error: 0`, restart that session. Once a session runs the new release, `halopsa.servers.list` with `include_status: true` reports `connector_version` 0.16.1.

## What changed in 0.16.0

- Asset updates preserve existing asset-type values, including during notes-only and inactive-only changes. A partial field edit replaces only that field's value; duplicate metadata rows cannot hide stored values.
- Contract `description` now writes the writable HaloPSA `note` field. Contract creation and updates include independent field-by-field readback; the computed `refextra` reference is no longer used as a description.
- Shared readback reports omitted values and nested mismatches instead of claiming success. Ticket and project text, dates and budgets now receive automatic readback too.
- Scope reporting and setup documentation use the working `read:sales` and `edit:sales` scopes. Keep `edit:customers`, `edit:assets` and `edit:contracts` on each technician's existing application and Vault scope when those write tools are needed. Credentials remain outside the plugin.

All 53 tools remain available. The release passed the connector tests, race tests, vet, package checks and live regressions on the designated test records, with the original values restored.

For a Git-backed marketplace, run `codex plugin marketplace upgrade itecs-agent-skills`, then `codex plugin add itecs-halopsa@itecs-agent-skills`. For a local-path marketplace, first run `git pull --ff-only` in its clean `agent-skills` checkout, then the same plugin-add command. Start a new session to load the release, and use `halopsa.servers.list` with `include_status: true` to verify version 0.16.0 and configured scope coverage.

## What changed in 0.15.0

- **Correct time entries and notes.** `halopsa.ticket_actions.update` edits an existing action: hours, non-billable hours, billing type by name (`charge_rate`) or id, contract by reference or id, date done, note, private or public, important, travel, mileage and reviewed. HaloPSA recalculates the entry's billing when it is saved, so moving an entry to a billable rate on a pre-pay contract deducts its hours and moving it back releases them. Correct the entry instead of logging a second one. `halopsa.ticket_actions.delete` removes one action and confirms it is gone.
- **Edit customers and assets.** `halopsa.clients.update`, `halopsa.users.update` and `halopsa.sites.update` edit clients, contacts and sites (site address lines merge into the current address, and no email is sent). `halopsa.assets.create` and `halopsa.assets.update` create and edit assets, setting asset-type fields such as a hostname or serial number by id or name.
- **Any other field.** The edit tools and `halopsa.tickets.update`, `halopsa.projects.update` and `halopsa.contracts.update` accept `extra_fields`, a map of other HaloPSA fields by API name sent as given. Tickets, projects, clients, contacts, sites and assets also take `custom_fields` by id.
- Every edit previews against the record's current values, writes once and reads the record back. No new refusals were added.

Scopes: action edits and deletes need `edit:tickets`. Client, contact and site updates need `edit:customers`, and asset writes need `edit:assets`; `halopsa.servers.list` with `include_status: true` shows which ones the configured scope covers.

## What changed in 0.14.0

- **Contracts on tickets and projects.** `halopsa.tickets.update`, `halopsa.projects.update` and the two create tools link a record to its billing contract by `contract_ref` (the reference, matched exactly within the record's client) or `contract_id`; the update tools also take `clear_contract`. The connector refuses another client's contract and any contract that is inactive, not started or expired. Previews show the contract being linked and the one it replaces, and the write is read back. At the time, a time entry inherited the record's linked contract. See [ticket-billing-readiness](skills/ticket-billing-readiness/SKILL.md).
- **Billing types by name.** `halopsa.ticket_actions.create_time_entry` takes `charge_rate` by name (`No Charge` is sent explicitly); the preview shows the resolved rate, the ticket's contract state and warnings, and the entry is read back. `halopsa.metadata.list` kind `charge_rates` returns named billing types with effective hourly rates (it used to return unnamed rate rows); `contract_subtypes`, `billing_descriptions` and `lookup` read other HaloPSA pick-lists. Contract reads add `subtype_label` and `billing_description_label`.
- **Compact reads.** `compact: true` on ticket, project, contract, client, action and metadata reads returns the working fields without the duplicated raw payload (a detailed ticket drops by about 95%). `halopsa.agents.me` no longer returns the agent's 2 MB language pack unless `include_full` is set. Other defaults that changed: contract reads add the label fields, the `charge_rates` catalog returns named rates, and a ticket or project update that sets an id field or contract reads the record back once. No existing field was removed or renamed.
- **Context tools.** `halopsa.tickets.audit` (who changed a field and when), `halopsa.time_entries.list` (an agent's logged time for a date window, with charge types and totals), `halopsa.assets.list` and `halopsa.assets.get`. `halopsa.tickets.list` accepts `contract_id` and `include_time_taken`; `halopsa.ticket_actions.list` accepts `time_entries_only`.
- **Self-diagnosis.** `halopsa.servers.list` with `include_status: true` reports the connector version, the authenticated agent, the configured OAuth scopes and which tool groups they cover, so a missing scope is explained before a write fails. `check_updates: true` also says whether a newer plugin release exists.
- **Safer closure and rate limits.** `halopsa.tickets.update_status` accepts the `expected_last_update` from a ticket read, so a new client reply stops an automatic closure even when the status is unchanged. Reads that HaloPSA rate-limits wait for its `Retry-After`.

Scopes: linking a contract and logging time need `edit:tickets`. Creating or editing contract records needs `edit:contracts`, `halopsa.time_entries.list` needs `read:timesheets`, and `halopsa.assets.*` need `read:assets`. Add them to the item's `HALO_SCOPE` and the HaloPSA API application's permissions only where that technician needs them.

## Tool Surface

The MCP server exposes the current GO-MCP HaloPSA tools:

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

Exact ticket reads accept ITECS references such as `ITECS-0095045`. For a status change, native closure, screenshot upload, or a standalone email to the designated contact, see [ticket actions](skills/halopsa-mcp/references/ticket-actions.md).

Ticket action reads support conversation/public filters, date windows and optional email HTML. Keep `agent_only` false to include client replies, and preserve action IDs/authorship when continuing a conversation.

Technicians can request a ticket or project in ordinary chat. The agent resolves supplied names to HaloPSA IDs and asks concise follow-up questions only when required values remain missing; technicians do not compose tool payloads. Ticket and project creation require at least one category ID plus positive HaloPSA impact and urgency values. Opportunities use `halopsa.opportunities.create` instead, which needs no support classification and enforces the opportunity type's own mandatory fields.

## Sales opportunity workflow

The [sales opportunity workflow skill](skills/sales-opportunity-workflow/SKILL.md) records a new inquiry and its updates without the browser: prospect client (`halopsa.clients.create`), contact (`halopsa.users.create`), Project Opportunity (`halopsa.opportunities.create`), internal sales notes, cheat sheets, the approved SOW and approval evidence (`halopsa.attachments.upload`), and workflow stages (`halopsa.opportunities.execute_workflow_action`).

- Previews come from live tenant reads: the opportunity type's mandatory fields and choices, the workflow's current step and transition, and field-group members. They report `ready_to_execute`, `missing` and `warnings`.
- Duplicates are refused: an existing client name (ignoring case, punctuation, spacing and legal suffixes), an existing contact email, or an open opportunity with the same summary for the client.
- Each write is attempted once and followed by the connector's own field-by-field `readback`. Report completion from that readback; never retry a mismatch or error.
- Attachments are internal, limited to documents, spreadsheets, presentations, saved email and images up to 20 MiB, and refused for hidden paths. Upload requires the SHA-256 shown in the preview.
- Workflow actions follow tenant availability at the current step, including actions available at every step. They record private actions without email or time. For a new delivery project, verify `created_project_ids` in the readback.
- `halopsa.tickets.list` does not return opportunities; use `halopsa.opportunities.list`.

All write tools use `confirm`: omitted or false for preview, true for an action the technician has requested. That request also covers its client-visible, creation/status and billing steps; no additional category-based confirmation is required. Previews can resolve fields without creating a user approval stage. Ask only for missing required information or an unresolved material choice. Snapshot/status revalidation and independent readback remain part of execution; reconcile ambiguous writes before retrying. Prefer typed tools when suitable, and use other available authorized routes for missing operations. Follow the workspace's authoritative workflow and sender routing, including graph-mail for Brian where configured.

When a technician authorizes the optional client support conversation, that authorization covers its invitation, relevant replies, progress notes and closure after the client's clear confirmation of resolution or how-to completion. Do not request repeated technician confirmation for those actions. Offer only for a clearly simple problem or desired task with a known standard-user approach, then wait for client acceptance before giving steps. Examples include the user's own editable signature, out-of-office setup and ordinary bookmark export/import. Judge the impact as well as required privileges: destructive data/profile resets, security/sharing/sync/forwarding/mailbox-rule changes and identity recovery remain technician work. Never assume the POC has administrative access or company authorization. ATLAS is preferred but not mandatory for well-understood general technical guidance. A failed step can lead to another applicable simple user-level step. Decline, a request for a technician, exhausted suitable steps/capabilities, administrative work or an unresolved issue requiring escalation lead to a handoff; unresolved issues and no response leave the ticket open. Handoff does not itself page, reassign or change priority. This is an on-demand Codex workflow using the existing tools; it does not install a background agent or poller. The separately deployed RELAY worker admits only eligible new client email support tickets; the connector's broader tools do not expand that scope.

`Start Work` resolves exactly one currently available tenant outcome named `Start Work` and posts that outcome through `/Actions`; it never substitutes a generic status update. Outcome metadata can disclose configured status, assignment, workflow, email, billing, and timer effects. Halo's continuously running browser timer is UI state, so the connector does not claim that it remains open. Explicit time logging is supported through `halopsa.ticket_actions.create_time_entry`.

Ticket email uses one exact email-capable configured outcome and `confirm: true` for the authorized execution. It does not write directly to Halo's outgoing-email queue. For the Resolve or Close workflow action and its Email User choice, see [native ticket closure](skills/halopsa-mcp/references/operations.md#native-ticket-closure).

For additional agents, the assigned queue, co-managed workflows or change-request
plans, use `halopsa.tickets.get` with its normal detailed response. Read
`ticket_context.assignment`, `workflow`, `change_management` and `custom_fields`.
Queue means the ticket's returned `team`/`team_id`. Custom Change Plan,
Implementation Plan, Test Plan and Backout Plan values may be populated while the
native plan fields are blank; inspect both and preserve field IDs when labels
repeat. Missing fields are unavailable, not confirmed empty. Discover tenant
workflow names with metadata kind `workflows` and native/custom plan definitions
with kind `fields` and search `plan`; use kind `teams` for queue IDs.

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

Each technician uses that technician's own Automation Vault item named `GO-MCP HaloPSA <Technician> Read Write`. The setup scripts validate all six expected fields, exact agent identity, approved URLs, ticket and optional sales scopes, and OAuth before writing a config. The generated file contains only command-backed references for `HALO_CLIENT_ID`, `HALO_CLIENT_SECRET`, and `HALO_SCOPE`; it never contains resolved credentials.

Each technician must use that technician's own `GO-MCP HaloPSA <Technician> Read Write` identity so HaloPSA attribution remains individual. The credential must retain the required read permissions and `edit:tickets`; `halopsa.servers.list` with `include_status: true` shows which tool groups the configured scopes cover. The sales opportunity writes also need `read:sales` and `edit:sales` (opportunity updates, workflow actions and attachments) and `edit:customers` (client and contact creation) on both the item's `HALO_SCOPE` and the HaloPSA API application's permissions; without them HaloPSA rejects those writes. A live write test uses the technician's designated test record and authorized action with the existing preview and readback behavior.

Do not commit `.env`, local config JSON, API tokens, client secrets, raw HaloPSA exports, or generated billing reports.

### macOS Setup

Use the managed prompt-free ITECS wrapper. Do not fall back to plain `op`:

```bash
./scripts/configure-halopsa-mcp-macos.sh --technician "Exact Technician Name"
```

Use `--force` only when intentionally replacing that technician's existing local config.

### Linux Setup

Run from the installed plugin directory as the Linux account that runs Codex:

```bash
./scripts/configure-halopsa-mcp-linux.sh --technician "Exact Technician Name"
```

The script resolves the managed prompt-free `op-itecs` wrapper on `PATH`. Use `--op-command /absolute/path/to/op-itecs` when it is installed elsewhere. It shares the existing Automation Vault, identity, scope and OAuth validation with macOS, and writes command references to `~/.codex/halopsa-mcp/config.json`. See [the Linux guide](docs/linux-support-agent.md) for prerequisites, installation and Codex login.

### Windows 11 Setup

Run in PowerShell from the installed plugin directory:

```powershell
.\scripts\configure-halopsa-mcp-windows.ps1 `
  -TechnicianName "Exact Technician Name"
```

The Windows script resolves the managed `op-itecs` wrapper on PATH; use `-OpCommand 'C:\absolute\path\op-itecs.cmd'` for another managed wrapper location. It accepts native executables and `.cmd`, `.bat` or `.ps1` wrappers, invoking scripts through native PowerShell without requiring a source checkout or plugin-cache path in the saved credential commands. It validates the exact per-technician Automation Vault item and live OAuth response, then writes `%USERPROFILE%\.codex\halopsa-mcp\config.json` as UTF-8 without a BOM and with command references only. It never switches to personal `op`, desktop authentication or another account. If the managed wrapper, identity, scope or OAuth fails, the existing config stays intact; restore the approved access before retrying. Installation updates preserve existing configs; use `-Force` only for an intentional replacement.

## Supported Platforms

The launcher downloads and verifies the runtime for the following targets:

- macOS Apple Silicon: `darwin-arm64`
- macOS Intel: `darwin-amd64`
- Linux x64: `linux-amd64`
- Linux ARM64: `linux-arm64`
- Windows 11 x64: `windows-amd64.exe`
- Windows 11 ARM64: `windows-arm64.exe`

The plugin launcher uses Git's own `/bin/bash`. Windows 11 machines need Git for Windows available as `git` on PATH; a WSL `bash.exe` earlier on PATH is not selected. It resolves the default config from `%USERPROFILE%`, so PowerShell setup and both hosts use the same file.

Windows preflight:

```powershell
where.exe bash
bash -c 'uname -s; uname -m'
```

These bare-shell commands diagnose older installations only. Updated manifests dispatch through Git's own shell and need no plugin-cache edits or PATH reordering. Preserve an existing workstation override until a fresh session has verified the reviewed release; the package does not rewrite host settings.

For an engineering smoke test from the installed plugin directory, run:

```powershell
py -3 -X utf8 .\scripts\test-windows.py
powershell.exe -NoProfile -NonInteractive -File .\scripts\test-configure-halopsa-mcp-windows.ps1
```

Use `python -X utf8` if Python is installed without the `py` launcher. Run it from either host’s installed plugin directory. It runs the Windows binary through that host’s launcher, checks all tool names in the package manifest and exercises default and override config paths in a temporary profile with spaces and Unicode. It uses synthetic command-backed credentials and invokes no Halo operations. It does not alter the technician's saved config or prove their live 1Password access. Python is needed for this optional engineering check, not for the Go connector itself.

The PowerShell check uses synthetic managed wrappers and intercepts OAuth locally. It tests setup, generated credential commands, PATH discovery, existing-config protection and failure handling without live 1Password or HaloPSA access. See [the dated validation record](docs/windows11-validation.md) and the review's native CI checks.

If startup reports `/usr/bin/env: 'bash\r': No such file or directory` or `pipefail` as an invalid option, update the plugin and verify the versioned package's launcher uses LF. Both marketplace paths preserve LF from 0.18.1.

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

## Local Smoke Test

From this plugin directory:

```bash
bash ./scripts/run-halopsa-mcp
```

For feature discovery without printing secrets:

```bash
go run github.com/modelcontextprotocol/go-sdk/examples/client/listfeatures@latest \
  bash ./scripts/run-halopsa-mcp
```

## Source Of Truth

The connector implementation source of truth remains the sibling GO-MCP checkout:

```text
GO-MCP/connectors/halopsa
```

Rebuild this plugin's binaries only from that connector after its tests pass.

## Packaged reporting and diagnostics

ITECS Billing Audit provides source Excel/JSON reports and the staged reconciliation commands without Go or a developer checkout. Use its `scripts/run-source-report halopsa -month YYYY-MM -json-only=false -out-dir /absolute/output/path`. Ordinary lookups continue to use this plugin's MCP tools.

Run `scripts/doctor` for optional local version, platform and config-presence diagnostics (Python 3). Add `--discover` to list the actual MCP tools; discovery starts the configured server and resolves its credential commands but invokes no vendor operation. Config contents and credential values are not printed. `BUILD-MANIFEST.json` records the source revision, platform binaries and SHA-256 hashes.
