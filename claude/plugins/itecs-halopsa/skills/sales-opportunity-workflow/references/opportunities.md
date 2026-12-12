# HaloPSA sales opportunity workflow

Record an authorized new sales inquiry as a HaloPSA Project Opportunity. Add requested sales updates such as emails, meeting summaries and cheat sheets as internal notes. The sales document library keeps generating and owning proposals, SOWs and cheat sheets; HaloPSA holds the opportunity record, owner, stage and evidence for the handoff to delivery.

Prefer the typed tools below. Use other available routes when the technician requests work the connector does not yet support, preserving the existing credential workflow.

## Before creating anything

Reuse known IDs and search for records whose identity is unresolved before creation. Use `halopsa.clients.list` for the company, `halopsa.metadata.list` kind `users` with the contact's email, and `halopsa.opportunities.list` for the client. `halopsa.tickets.list` does not return opportunities. The create tools also refuse an existing client name, contact email or open opportunity summary; treat that refusal as "reuse the existing record".

## Sequence for a new inquiry

1. **Prospect client** - `halopsa.clients.create` with the company name, `top_level_id` (metadata kind `top_levels`, normally Areas), `relationship_ids` (kind `client_relationships`, Prospect), `exclude_from_accounting: true`, and the website, reference and main site address when known.
2. **Contact** - `halopsa.users.create` with first and last name, email, phone, mobile and job title. HaloPSA sends no welcome or portal email.
3. **Opportunity** - resolve the Project Opportunity type with kind `ticket_types` and `halopsa.agents.me` for the sales owner, then `halopsa.opportunities.create` with the client, contact, `agent_id`, summary and details. Opportunities need no support category, impact or urgency. The preview lists the type's fields; supply everything in `missing` (the tenant marks fields such as Target Date mandatory) and use names from `fields[].choices` for selections. Ask the requester for a missing value instead of inventing one.
4. **Sales history** - `halopsa.ticket_actions.create_private_note` on the opportunity for each email, call or meeting summary and cheat sheet.
5. **Documents** - `halopsa.attachments.upload` for cheat sheets, the exact approved SOW version and the customer's approval evidence. Upload the reviewed file from the sales library and pass the preview's `expected_sha256`. Attachments are internal; HaloPSA end users do not see them.

## Advancing the opportunity

Use `halopsa.opportunities.execute_workflow_action` with an `outcome_id` from `halopsa.ticket_outcomes.list` for the opportunity and the immediate read’s `last_update` as `expected_last_update`. The preview shows the step transition and the action's fields, including mandatory members of field groups, with choices. Typical Project Opportunity actions are Contact Made, Scope Project, Complete Internal Review, Record SOW Sent, Record Customer Approval, Accept Delivery Handoff and Lost. Continue Existing Delivery Project may be available at every step. Supply the existing project ID in the requested field. When the tenant offers Create Delivery Project with a configured child type, verify the new project ID in the action readback.

Use `halopsa.opportunities.close` for a direct sales disposition. Pass the current `expected_last_update`, a `closed_status_id` from the ticket statuses and the tenant's `closure_category_id` for won or lost. Zero is valid. Include the reason or conversion date when applicable. A direct close does not run delivery handoff.

Use `halopsa.ticket_actions.create_time_entry` on the opportunity ID for time. For a requested email through the opportunity use `halopsa.ticket_actions.send_email` with `opportunity_contact: true` and an available email-capable outcome.

Change potential value, target date or contact fields with `halopsa.opportunities.update`. Fields that are read-only on the opportunity screen change only through the workflow action that presents them.

## Authorization and evidence

- An explicit technician request authorizes the requested client, contact, opportunity, document, note or workflow operation. Use the preview to resolve tenant requirements, then execute with `confirm: true` under that authorization; do not request a second confirmation. Ask only for missing required facts or an expanded action that was not requested.
- Each write is attempted once. Report completion from the tool's `readback`. If it shows a mismatch or error, report it and read the record; never retry blindly.
- These writes need the technician's HaloPSA credential to include `read:sales` and `edit:sales` (opportunities) and `edit:customers` (clients and contacts). A permission error means the credential or role needs updating; stop and report it.
- Never put credentials, government IDs, bank or card numbers, or health records in notes or attachments.
