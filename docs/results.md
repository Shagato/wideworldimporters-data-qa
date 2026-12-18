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

The baseline returned zero exceptions. The audit does not establish order fulfillment completeness, the correctness of recorded tax, or production data quality. The owner’s independent rerun remains pending.

## WWI-09 regression verification

The earlier sequence check accepted `9999-99-99` because the string sorted after the order date. Codex updated the check to validate both dates as real YYYY-MM-DD calendar dates before applying the sequence rule.

- The [regression test](../test_audit.py) passed all seven scenarios. A same-day invoice and a valid leap date each yielded zero exceptions. Impossible invoice and order dates, a missing date, a noncanonical format and an invoice before its order each yielded one exception.
- The audit rerun on the pinned, unchanged exports returned zero exceptions on all 12 checks across 603,782 rows and exited 0. An additional control changed one linked invoice to `9999-99-99` in memory. Only WWI-09 reported an exception. Rolling back the change brought every count back to zero.

The invalid dates were deliberately supplied to the fixture and the in-memory control. They are evidence of the audit’s behavior, separate from the source results.
