# Local audit results

Codex ran the audit locally on 2026-12-18 using Python 3 and the pinned NVIDIA WideWorldImporters exports linked in the README.

| Source export | Rows loaded |
| --- | ---: |
| Sales.Orders | 73,595 |
| Sales.OrderLines | 231,412 |
| Sales.Invoices | 70,510 |
| Sales.InvoiceLines | 228,265 |
| **Total** | **603,782** |

**12 of 12 checks passed.** WWI-01 through WWI-12 each reported zero exceptions and the audit exited with status 0. The reviewed snapshot met the scoped key, relationship, date, quantity and invoice arithmetic rules.

No defects were observed under these checks. The audit does not establish order fulfillment completeness, the correctness of recorded tax, or production data quality. Owner rerun and GitHub publication remain pending.
