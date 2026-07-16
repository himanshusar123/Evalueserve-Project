-- Query 3: What are the top 5 most popular music genres based on the number of tracks sold?
SELECT 
    Genre.Name AS GenreName, 
    COUNT(InvoiceLine.InvoiceLineId) AS TracksSold,
    SUM(InvoiceLine.Quantity) AS TotalQuantity
FROM Genre
JOIN Track ON Genre.GenreId = Track.GenreId
JOIN InvoiceLine ON Track.TrackId = InvoiceLine.TrackId
GROUP BY Genre.GenreId, Genre.Name
ORDER BY TracksSold DESC
LIMIT 5;
