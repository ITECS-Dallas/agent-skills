---
name: vcenter-mcp
description: Use when developing vCenter inventory, VM tag allocation, or monthly hosting billing extraction.
---

# vcenter connector development

Use the connector checkout's instructions and tests for changes to inventory queries, pagination, source reports and billing evidence. Verify stable identifiers and preserve evidence for incomplete collections. Use synthetic fixtures for tests.

For live read-only inventory, use the installed `itecs-vcenter` plugin. For standalone source reports use `scripts/run-source-report vcenter -h` in the installed Billing Audit plugin. Keep credential configuration external to the checkout.
