-- Query 5: What is the total sales amount and number of invoices by billing country?
SELECT 
    BillingCountry, 
    COUNT(InvoiceId) AS InvoiceCount,
    ROUND(SUM(Total), 2) AS TotalSales
FROM Invoice
GROUP BY BillingCountry
ORDER BY TotalSales DESC;
