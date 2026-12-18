"""Audit four WideWorldImporters sales exports in an in-memory SQLite database."""

import argparse
import csv
from datetime import date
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


def is_iso_date(value):
    """Return whether the export field is a real YYYY-MM-DD calendar date."""
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def run_checks(db):
    db.create_function("is_iso_date", 1, is_iso_date, deterministic=True)
    sql = Path(__file__).with_name("sql") / "checks.sql"
    for statement in sql.read_text().strip().split(";"):
        if statement.strip():
            yield db.execute(statement).fetchone()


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
        for case, count in run_checks(db):
            print(f"{case:<9}{count:>10,}")
            failures += count != 0
        print(f"Checks with exceptions: {failures}")
        return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
