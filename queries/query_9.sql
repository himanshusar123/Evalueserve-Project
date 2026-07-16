-- Query 9: List the top employees by the total sales they supported (sales rep customer support).
SELECT 
    Employee.EmployeeId,
    Employee.FirstName || ' ' || Employee.LastName AS RepresentativeName, 
    Employee.Title,
    ROUND(SUM(Invoice.Total), 2) AS TotalSalesSupported
FROM Employee
JOIN Customer ON Employee.EmployeeId = Customer.SupportRepId
JOIN Invoice ON Customer.CustomerId = Invoice.CustomerId
GROUP BY Employee.EmployeeId, Employee.FirstName, Employee.LastName, Employee.Title
ORDER BY TotalSalesSupported DESC;
