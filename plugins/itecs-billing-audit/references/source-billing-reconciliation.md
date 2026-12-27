# Reviewing billing evidence

Use the selected month's sealed source reports and the mapping revision for the reconciliation. The offline reconciler reads existing files. Use `scripts/run-reconcile -h` for the installed command's options.

- Match customers by verified IDs. Keep an ambiguous name or a missing mapping unresolved until the correct account is identified.
- For each variance, retain the vendor record, unit, reporting period, contract line and compared quantities. Check that the coverage and units match.
- Missing inventory or an incomplete source cannot establish zero usage. Separate collection failures from confirmed decreases.
- Apply the customer's agreement and the operator's billing policy to any proposed adjustment. Report generation does not update invoices or vendor subscriptions.
- Include source and reconciliation IDs, exceptions and output paths in the handoff. Use the [staged workflow](monthly-billing-audit.md) for a new comparison.
