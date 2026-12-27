# ITECS Agent Skills

Install the ITECS marketplace in Codex or Claude Code to use engineering skills, service desk tools and read-only reporting connectors. Both hosts use `itecs-agent-skills` and the same package versions.

## Installation

Add the GitHub source once. Existing installations can skip this step.

```bash
codex plugin marketplace add ITECS-Dallas/agent-skills
```

```bash
claude plugin marketplace add ITECS-Dallas/agent-skills
```

Then install the plugin you need, for example `codex plugin add itecs-halopsa@itecs-agent-skills` or `claude plugin install itecs-halopsa@itecs-agent-skills`. On first use the launcher downloads and verifies the executable for your OS and architecture. For offline use, prepare the runtime first with the installed plugin's `scripts/doctor.py --prepare`.

**Update** whenever a release is announced. Before updating HaloPSA in Codex on Windows 11, quit Codex Desktop if open and close Codex CLI sessions running HaloPSA. Run the Codex update commands from a separate PowerShell terminal, then start a new Codex session. See [HaloPSA’s Windows update troubleshooting](https://github.com/ITECS-Dallas/agent-skills/blob/main/plugins/itecs-halopsa/README.md#refresh-an-existing-installation) if Codex reports a cache backup error.

```bash
codex plugin marketplace upgrade itecs-agent-skills
codex plugin add itecs-halopsa@itecs-agent-skills
```

```bash
claude plugin marketplace update itecs-agent-skills
claude plugin update itecs-halopsa@itecs-agent-skills
```

For another plugin, substitute its install ID from the catalog below. Start a new session after the update.

## Configuration and runtime

Connector settings stay outside the plugin cache in `~/.codex/<connector>-mcp/config.json` or the configured override. Updates preserve them. For a new machine, use the connector README and your organization's deployment profile. Profile files contain service locations and credential references only.

Git and Bash are required for local connectors. Use Git for Windows on Windows. The launcher verifies the SHA-256 digest of the release asset for your platform and caches it by version. For offline use, run `python3 scripts/doctor.py --prepare` from the installed package while connected. Use `--discover` to check local tool discovery. See the [tool catalog](https://github.com/ITECS-Dallas/agent-skills/blob/main/TOOL-CATALOG.json).

## Plugins

| Install ID | Display Name | Purpose |
| --- | --- | --- |
| `portable-development-workflow@itecs-agent-skills` | ITECS Agent Skills | Reusable workflow and connector-operation skills for coding agents. |
| `itecs-halopsa@itecs-agent-skills` | ITECS HaloPSA | HaloPSA MCP server and technician workflows on macOS, Windows and Linux, including billing contracts and charge rates, time-entry, customer and asset edits, compact reads, the sales opportunity workflow and optional client troubleshooting. |
| `itecs-vcenter@itecs-agent-skills` | ITECS vCenter | Read-only vCenter MCP server for VM inventory, tags, hosting allocation, and billing evidence. |
| `itecs-pax8@itecs-agent-skills` | ITECS Pax8 | Read-only Pax8 MCP server for companies, subscriptions, products, invoices, and billing evidence. |
| `itecs-veeam-cloud-connect@itecs-agent-skills` | ITECS Veeam Cloud Connect | Storage, agents, protected computers, restore points and license evidence. |
| `itecs-sophos-central@itecs-agent-skills` | ITECS Sophos Central | Tenant, monthly usage, license and firewall evidence. |
| `itecs-checkpoint-harmony@itecs-agent-skills` | ITECS Check Point Harmony | Portal tenant and usage evidence. |
| `itecs-commvault@itecs-agent-skills` | ITECS Commvault | Accounts and partner-level usage evidence. |
| `itecs-ncentral-rest@itecs-agent-skills` | ITECS N-central Direct REST | Native read-only self-hosted inventory with managed first-run setup; existing SSO unchanged. [Setup](https://github.com/ITECS-Dallas/agent-skills/blob/main/plugins/itecs-ncentral-rest/README.md). |
| `itecs-ncentral@itecs-agent-skills` | ITECS N-central | Official N-able hosted MCP for read-only device inventory, health and reporting. See [setup and authentication](https://github.com/ITECS-Dallas/agent-skills/blob/main/plugins/itecs-ncentral/README.md). |
| `itecs-petra-security@itecs-agent-skills` | ITECS Petra Security | Read-only audit of which clients are on Petra Security and how many licenses each is billed for. [Setup](https://github.com/ITECS-Dallas/agent-skills/blob/main/plugins/itecs-petra-security/README.md). |
| `itecs-billing-audit@itecs-agent-skills` | ITECS Billing Audit | Native Excel/JSON extraction and staged offline reconciliation. |
