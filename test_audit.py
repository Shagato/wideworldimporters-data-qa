"""Verify the SQL audit with isolated synthetic records."""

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


class AuditDefectControls(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        for table, fields in TABLES.items():
            self.db.execute(f"CREATE TABLE {table} ({', '.join(fields.split())})")
        self.db.execute("INSERT INTO Orders VALUES (1, 100, '2026-12-18')")
        self.db.execute("INSERT INTO OrderLines VALUES (10, 1, 101, 2)")
        self.db.execute("INSERT INTO Invoices VALUES (2, 1, 100, '2026-12-18', 0)")
        self.db.executemany(
            "INSERT INTO InvoiceLines VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(20, 2, 101, 2, 125, 20, 270), (21, 2, 102, 1, 100, 10, 110)],
        )
        self.assertEqual(self.exceptions(), {})

    def exceptions(self):
        return {case: count for case, count in run_checks(self.db) if count}

    def test_wwi_06_flags_one_orphaned_invoice_line(self):
        self.db.execute("UPDATE InvoiceLines SET InvoiceID = 999 WHERE InvoiceLineID = 20")
        self.assertEqual(self.exceptions(), {"WWI-06": 1})

    def test_wwi_11_flags_one_cent_extension_difference(self):
        self.db.execute(
            "UPDATE InvoiceLines SET ExtendedPrice = 271 WHERE InvoiceLineID = 20"
        )
        self.assertEqual(self.exceptions(), {"WWI-11": 1})


if __name__ == "__main__":
    unittest.main()
