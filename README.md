# WideWorldImporters Data QA

Independent SQL practice on Microsoft's fictional wholesale sales data. The audit checks whether orders and invoices can be linked, whether record keys are usable, and whether invoice line amounts reconcile to quantity, unit price and recorded tax.

- [12 test cases](docs/test-cases.md)
- [Local execution results and status](docs/results.md)
- [SQL checks](sql/checks.sql)

## Reproduce

Use Python 3 with its standard SQLite module. Obtain the [WideWorldImporters CSV export](https://github.com/NVIDIA/auto-ontology-eval/tree/2278f47290ff87bfd728b782a15775a690cd1742/datasets/wideworldimporters) from NVIDIA's repository at commit `2278f47290ff87bfd728b782a15775a690cd1742`. See the dataset's [license notice](https://github.com/NVIDIA/auto-ontology-eval/blob/2278f47290ff87bfd728b782a15775a690cd1742/datasets/wideworldimporters/LICENSE). The original [Microsoft sample](https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/wide-world-importers) documents the business domain.

```bash
python3 -B audit.py /path/to/auto-ontology-eval/datasets/wideworldimporters/data
```

The audit loads four CSVs into a fresh in-memory database. It reads only the columns needed for the checks and represents money in integer cents. Each case prints an exception count. A nonzero count yields exit status 1. The source exports stay untouched.

## Verify the audit with controlled inputs

Run `python3 -B -m unittest -v` to exercise date validation and check that the audit flags an orphaned invoice line and a one-cent extension discrepancy. These checks use in-memory fixtures and run without the sample exports.
