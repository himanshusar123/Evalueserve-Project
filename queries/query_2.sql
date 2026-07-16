-- Query 2: Find the top 5 customers who have spent the most on purchases (highest total sales).
SELECT 
    Customer.CustomerId, 
    Customer.FirstName, 
    Customer.LastName, 
    Customer.City,
    Customer.Country,
    ROUND(SUM(Invoice.Total), 2) AS TotalSpent
FROM Customer
JOIN Invoice ON Customer.CustomerId = Invoice.CustomerId
GROUP BY Customer.CustomerId, Customer.FirstName, Customer.LastName
ORDER BY TotalSpent DESC
LIMIT 5;
