---
name: pax8-mcp
description: Use when working on the Pax8 connector, Pax8 companies, subscriptions, licenses, vendor service billing facts, or Pax8-to-HaloPSA billing audit artifacts.
---

# pax8 connector development

Use the connector checkout's instructions and tests for changes to inventory queries, pagination, source reports and billing evidence. Verify stable identifiers and preserve evidence for incomplete collections. Use synthetic fixtures for tests.

For live read-only inventory, use the installed `itecs-pax8` plugin. For standalone source reports use `scripts/run-source-report pax8 -h` in the installed Billing Audit plugin. Keep credential configuration external to the checkout.
