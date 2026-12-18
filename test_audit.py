"""Exercise WWI-09 with valid and deliberately invalid dates."""

import sqlite3
import unittest

from audit import TABLES, run_checks


class InvoiceDateChecks(unittest.TestCase):
    def test_wwi_09_validates_dates_and_order(self):
        cases = (
            ("same day", "2026-12-18", "2026-12-18", 0),
            ("valid leap day", "2024-02-29", "2024-02-28", 0),
            ("impossible invoice date", "9999-99-99", "2026-12-18", 1),
            ("impossible order date", "2025-03-01", "2025-02-29", 1),
            ("missing date", None, "2026-12-18", 1),
            ("noncanonical format", "20261218", "2026-12-18", 1),
            ("invoice before order", "2026-12-17", "2026-12-18", 1),
        )
        with sqlite3.connect(":memory:") as db:
            for table, fields in TABLES.items():
                db.execute(f"CREATE TABLE {table} ({', '.join(fields.split())})")
            db.execute("INSERT INTO Orders VALUES (1, 100, NULL)")
            db.execute("INSERT INTO Invoices VALUES (2, 1, 100, NULL, 0)")
            for label, invoice_date, order_date, expected in cases:
                with self.subTest(label=label):
                    db.execute("UPDATE Orders SET OrderDate = ?", (order_date,))
                    db.execute("UPDATE Invoices SET InvoiceDate = ?", (invoice_date,))
                    self.assertEqual(dict(run_checks(db))["WWI-09"], expected)


if __name__ == "__main__":
    unittest.main()
