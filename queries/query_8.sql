-- Query 8: How many invoices were billed in each year, and what is the total annual sales amount?
SELECT 
    strftime('%Y', InvoiceDate) AS SalesYear, 
    COUNT(InvoiceId) AS InvoiceCount, 
    ROUND(SUM(Total), 2) AS AnnualSales
FROM Invoice
GROUP BY SalesYear
ORDER BY SalesYear DESC;
