SELECT 'WWI-01', COUNT(*) FROM (
    SELECT OrderID FROM Orders GROUP BY OrderID HAVING COUNT(*) > 1 OR OrderID IS NULL
);
SELECT 'WWI-02', COUNT(*) FROM (
    SELECT OrderLineID FROM OrderLines GROUP BY OrderLineID
    HAVING COUNT(*) > 1 OR OrderLineID IS NULL
);
SELECT 'WWI-03', COUNT(*) FROM (
    SELECT InvoiceID FROM Invoices GROUP BY InvoiceID
    HAVING COUNT(*) > 1 OR InvoiceID IS NULL
);
SELECT 'WWI-04', COUNT(*) FROM (
    SELECT InvoiceLineID FROM InvoiceLines GROUP BY InvoiceLineID
    HAVING COUNT(*) > 1 OR InvoiceLineID IS NULL
);
SELECT 'WWI-05', COUNT(*) FROM OrderLines l
WHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.OrderID = l.OrderID);
SELECT 'WWI-06', COUNT(*) FROM InvoiceLines l
WHERE NOT EXISTS (SELECT 1 FROM Invoices i WHERE i.InvoiceID = l.InvoiceID);
SELECT 'WWI-07', COUNT(*) FROM Invoices i
WHERE i.OrderID IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM Orders o WHERE o.OrderID = i.OrderID);
SELECT 'WWI-08', COUNT(*) FROM Invoices i JOIN Orders o USING (OrderID)
WHERE i.CustomerID IS NOT o.CustomerID OR o.CustomerID IS NULL;
SELECT 'WWI-09', COUNT(*) FROM Invoices i JOIN Orders o USING (OrderID)
WHERE NOT is_iso_date(i.InvoiceDate)
   OR NOT is_iso_date(o.OrderDate)
   OR i.InvoiceDate < o.OrderDate;
SELECT 'WWI-10', COUNT(*) FROM OrderLines
WHERE Quantity IS NULL OR Quantity <= 0;
SELECT 'WWI-11', COUNT(*) FROM InvoiceLines
WHERE Quantity IS NULL OR UnitPrice IS NULL OR TaxAmount IS NULL
   OR ExtendedPrice IS NOT (Quantity * UnitPrice + TaxAmount);
SELECT 'WWI-12', COUNT(*) FROM Invoices i
WHERE NOT EXISTS (SELECT 1 FROM InvoiceLines l WHERE l.InvoiceID = i.InvoiceID);
