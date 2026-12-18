# Sales order and invoice audit cases

Run the linked [SQL checks](../sql/checks.sql) on the same snapshot of all four exports. Expect zero exceptions for each case.

| ID | Check | What counts as an exception |
| --- | --- | --- |
| WWI-01 | Order key | Missing or duplicate order ID group |
| WWI-02 | Order-line key | Missing or duplicate order-line ID group |
| WWI-03 | Invoice key | Missing or duplicate invoice ID group |
| WWI-04 | Invoice-line key | Missing or duplicate invoice-line ID group |
| WWI-05 | Order-line parent | Order line without a matching order |
| WWI-06 | Invoice-line parent | Invoice line without a matching invoice |
| WWI-07 | Optional invoice order | Invoice with a populated order ID that does not resolve |
| WWI-08 | Customer consistency | Linked invoice and order with different or missing customer IDs |
| WWI-09 | Calendar date and sequence | A linked invoice/order pair with a missing or invalid YYYY-MM-DD date, or an invoice dated before its order |
| WWI-10 | Ordered quantity | Order line with a missing or nonpositive quantity |
| WWI-11 | Invoice extension | Missing arithmetic input or extended amount differs from quantity × unit price + recorded tax |
| WWI-12 | Invoice detail | Invoice with zero lines |

A missing invoice link is permitted. Fulfillment quantities and credit-note netting need their own rules. This suite makes no assertion that every order is fully invoiced.
