-- Query 6: Find all employees who report to another employee, detailing subordinates and their direct managers.
SELECT 
    E.EmployeeId AS EmployeeId,
    E.FirstName || ' ' || E.LastName AS EmployeeName, 
    E.Title AS EmployeeTitle,
    M.FirstName || ' ' || M.LastName AS ManagerName, 
    M.Title AS ManagerTitle
FROM Employee E
JOIN Employee M ON E.ReportsTo = M.EmployeeId
ORDER BY ManagerName, EmployeeName;
