# RELAY support worker

RELAY uses the installed HaloPSA connector, Python 3.12 or later, SQLite and a configured Codex CLI session to manage optional conversations on existing tickets. See the [client support workflow](../../skills/service-desk-client-troubleshooting/SKILL.md).

## Configuration

Use a separate runtime configuration based on [config.example.json](config.example.json). Set the workspace, documentation, skill, connector command and state paths for the service account. Supply your own server, agent, email outcome, template and closure identifiers. Use the ticket subject pattern recognized by your tenant. Preserve the current state directory and configuration when upgrading.

The worker uses the verified client ID and `documentation_clients` mapping to select the allowed client documentation. An unmapped ticket can use shared articles and general guidance. Run `python3 -m relay --help` in this directory for the worker commands. The user service installer accepts a configuration path.

## Monitoring

Use `python3 -m relay.health --help` for health checks. The optional external `health_notify_command` receives structured health events. Keep deployment-specific notification settings with the service administrator. A standalone installed notification helper stays separate from marketplace updates. For the example SMTP helper, set `RELAY_SMTP_SETTINGS` to the local Python settings file and `RELAY_NOTIFY_RECIPIENT` to the alert mailbox in its service environment. Use `--check` to test authentication without sending a message.

For an uncertain write, verify the ticket action and delivery state before resuming. The worker retains conversation state and action receipts between restarts.
