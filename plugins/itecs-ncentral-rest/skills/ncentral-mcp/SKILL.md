---
name: ncentral-mcp
description: Use when querying a self-hosted N-central server directly for customers, organization units, devices or inventory counts through the ITECS read-only REST plugin, without changing existing Entra SSO.
---

# N-central Direct REST

Use the `ncentral_rest` tools from `itecs-ncentral-rest` for direct REST inventory. The hosted GraphQL connector is separate. Preserve existing SSO identities.

- Start with `ncentral_rest.servers.list`; select the exact configured server ID.
- For complete coverage, use `inventory.summary` and `customers.list`. A single `devices.list` or `org_units.list` call is only one page. Honor page metadata when listing additional pages.
- Inventory includes probes. Compare `non_probe_devices` with the console's Network Devices view and report `probe_devices` separately. Preserve customer/device IDs and source timestamps in findings.
- Verify a known device with `devices.get` before claiming readiness. Valid authentication alone does not prove expected customer coverage. A zero or partial result can mean restricted source permissions.
- Keep all source actions read-only. Do not change SSO, create duplicate users, generate tokens, alter roles or access groups as a routine lookup step.
- Resolve credentials only through the approved absolute `op-itecs` executable. Stop on wrapper failure. Never print secrets or use plain `op`, another vault, secret-bearing config or `.env` files.
- Keep existing connector settings. On a new machine, follow the managed profile or custom configuration instructions in the README.
- This connector exposes no mutation tools, generic HTTP, remote-control links, or billing contract. Keep cross-system billing logic in its owning workflow.

Read [the connector README](../../README.md) for configuration, endpoint behavior and installation.
