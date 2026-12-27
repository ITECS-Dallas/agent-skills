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

**Update** whenever a release is announced. Before updating HaloPSA in Codex on Windows 11, quit Codex Desktop if open and close Codex CLI sessions running HaloPSA. Run the Codex update commands from a separate PowerShell terminal, then start a new Codex session. See [HaloPSA’s Windows update troubleshooting](plugins/itecs-halopsa/README.md#refresh-an-existing-installation) if Codex reports a cache backup error.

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

Git and Bash are required for local connectors. Use Git for Windows on Windows. The launcher verifies the SHA-256 digest of the release asset for your platform and caches it by version. For offline use, run `python3 scripts/doctor.py --prepare` from the installed package while connected. Use `--discover` to check local tool discovery. See the [tool catalog](TOOL-CATALOG.json).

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
| `itecs-ncentral-rest@itecs-agent-skills` | ITECS N-central Direct REST | Native read-only self-hosted inventory with managed first-run setup; existing SSO unchanged. [Setup](plugins/itecs-ncentral-rest/README.md). |
| `itecs-ncentral@itecs-agent-skills` | ITECS N-central | Official N-able hosted MCP for read-only device inventory, health and reporting. See [setup and authentication](plugins/itecs-ncentral/README.md). |
| `itecs-petra-security@itecs-agent-skills` | ITECS Petra Security | Read-only audit of which clients are on Petra Security and how many licenses each is billed for. [Setup](plugins/itecs-petra-security/README.md). |
| `itecs-billing-audit@itecs-agent-skills` | ITECS Billing Audit | Native Excel/JSON extraction and staged offline reconciliation. |

## Skills

| Skill | Use |
| --- | --- |
| `project-development-workflow` | Orchestrates frontend, backend, boundary, docs, and quality skills for normal feature work. |
| `seo-audit` | Audits and improves technical SEO, metadata, schema, local search, content, public crawlability, and AI visibility. |
| `frontend-app-dev` | Frontend app work with typed contracts, server-only secret handling, route handlers, rendering, and performance guardrails. |
| `grill-me` | Decision-tree interview flow for ambiguous plans, remediation paths, workflow changes, and implementation scope. |
| `halopsa-billing-development` | Develop HaloPSA source extraction and recurring-invoice evidence. |
| `backend-api-dev` | Backend API work with contract-first routing, schema/data changes, auth, service boundaries, and generation checks. |
| `backend-boundary-testing` | Focused seam tests for frontend-to-backend, auth, proxy, parser, and HTTP contract changes. |
| `branch-and-pr-discipline` | Branch, commit, push, and PR hygiene. |
| `codex-prompting-style` | High-signal prompts for coding agents and subprocess handoffs. |
| `dependency-reuse` | Reuse-first decisions before adding helpers, wrappers, packages, or scripts. |
| `docs-parity` | Keep canonical docs aligned with shipped behavior. |
| `is-it-good-enough` | Final adversarial quality gate before handoff. |
| `no-fallbacks` | Prevent silent fallbacks, compatibility layers, and permanent temporary paths. |
| `pax8-mcp` | Operate the Pax8 read-only billing source connector and Pax8-to-HaloPSA audit workflow. |
| `pragmatic-delivery` | Keep scope small, direct, and releasable. |
| `repo-boundaries` | Respect ownership boundaries in single-repo and multi-repo systems. |
| `testing-gates-and-harnesses` | Select verification gates based on touched risk. |
| `vcenter-mcp` | Operate the vCenter read-only inventory and billable VM audit workflow. |

## Install Skills Locally

Use this when you want the raw skills copied or symlinked into local agent skill directories. This is separate from installing the Codex plugins below.

Clone this repo once:

```bash
git clone git@github.com:ITECS-Dallas/agent-skills.git ~/Github/agent-skills
cd ~/Github/agent-skills
```

Validate the package:

```bash
node scripts/validate.mjs
```

Install skills for Codex and agent runtimes:

```bash
./scripts/install.sh --target both --mode symlink
```

Use `--mode copy` if the target runtime cannot follow symlinks. Use `--force` to replace existing installed skill folders with the same names. The portable HaloPSA skill is now `halopsa-billing-development`. If you previously installed the portable `halopsa-mcp` as a standalone skill, remove that old standalone copy or link after confirming its source. The live ITECS HaloPSA plugin still supplies `halopsa-mcp`.


## Contributing

Edit package sources in `plugins/`. Run `python3 scripts/build-claude-marketplace.py` to regenerate the Claude copies, then `python3 scripts/build-claude-marketplace.py --check` and `node scripts/validate.mjs`. Keep configuration examples portable and use synthetic data in tests. See [security guidance](SECURITY.md).
