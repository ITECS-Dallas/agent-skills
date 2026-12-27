# Monthly reports

Select the billing month, output directory and source connectors. For a standalone report, use `scripts/run-source-report CONNECTOR -month YYYY-MM -out-dir OUTPUT`. Add `-json-only=false` for an Excel workbook. Run commands from the installed package or use absolute script paths.

## Staged reconciliation

For hosting use `scripts/run-hosting-audit`. For a combined report use `scripts/run-billing-audit` with `SOURCES`. The [package examples](../README.md) show how to set the month and output location.

1. Set `AUDIT_PHASE=collect` and save the returned `SOURCE_RUN_ID`. Only this phase contacts the selected vendors.
2. Run `AUDIT_PHASE=mapping-review` with that source ID and a distinct `RECONCILIATION_ID`. Review missing, ambiguous and duplicate matches against the selected period.
3. Run `AUDIT_PHASE=finalize` with the same IDs after resolving the mappings. A changed mapping requires a new reconciliation ID while the original collection stays available.
4. Read the final run manifest and report file locations, unresolved items and changes from the comparison period. Distinguish partial collection from completed reconciliation.

Use `DRY_RUN=1` to inspect commands. Combined finalization requires vCenter. Commvault is available separately through the source report command. Refer to the [evidence guide](source-billing-reconciliation.md) for interpreting differences.
