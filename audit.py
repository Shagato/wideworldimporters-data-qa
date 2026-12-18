"""Audit four WideWorldImporters sales exports in an in-memory SQLite database."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path
import sqlite3

TABLES = {
    "Orders": "OrderID CustomerID OrderDate",
    "OrderLines": "OrderLineID OrderID StockItemID Quantity",
    "Invoices": "InvoiceID OrderID CustomerID InvoiceDate IsCreditNote",
    "InvoiceLines": "InvoiceLineID InvoiceID StockItemID Quantity UnitPrice TaxAmount ExtendedPrice",
}
TEXT = {"OrderDate", "InvoiceDate", "IsCreditNote"}
MONEY = {"UnitPrice", "TaxAmount", "ExtendedPrice"}


def convert(column, value):
    if value in ("", "\\N"):
        return None
    if column in MONEY:
        cents = Decimal(value) * 100
        if cents != cents.to_integral_value():
            raise ValueError(f"Unexpected precision in {column}")
        return int(cents)
    return value if column in TEXT else int(value)


def load(db, source):
    for table, fields in TABLES.items():
        columns = fields.split()
        db.execute(f"CREATE TABLE {table} ({', '.join(columns)})")
        placeholders = ", ".join("?" for _ in columns)
        with (source / f"Sales.{table}.csv").open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            db.executemany(
                f"INSERT INTO {table} VALUES ({placeholders})",
                (tuple(convert(col, row[col]) for col in columns) for row in reader),
            )
        count = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if not count:
            raise ValueError(f"{table} is empty")
        print(f"{table}: {count:,} rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Directory containing Sales.* CSVs")
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as db:
        load(db, args.data)
        for table, key in (("Orders", "OrderID"), ("Invoices", "InvoiceID"), ("InvoiceLines", "InvoiceID")):
            db.execute(f"CREATE INDEX idx_{table} ON {table} ({key})")
        print("\nCase     Exceptions")
        failures = 0
        sql = Path(__file__).with_name("sql") / "checks.sql"
        for statement in sql.read_text().strip().split(";"):
            if statement.strip():
                case, count = db.execute(statement).fetchone()
                print(f"{case:<9}{count:>10,}")
                failures += count != 0
        print(f"Checks with exceptions: {failures}")
        return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
