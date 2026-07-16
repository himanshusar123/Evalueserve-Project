-- Query 4: Which tracks have generated the most revenue? List the top 5 tracks.
SELECT 
    Track.TrackId,
    Track.Name AS TrackName, 
    Album.Title AS AlbumTitle,
    Artist.Name AS ArtistName,
    ROUND(SUM(InvoiceLine.UnitPrice * InvoiceLine.Quantity), 2) AS TotalRevenue,
    SUM(InvoiceLine.Quantity) AS UnitsSold
FROM Track
JOIN Album ON Track.AlbumId = Album.AlbumId
JOIN Artist ON Album.ArtistId = Artist.ArtistId
JOIN InvoiceLine ON Track.TrackId = InvoiceLine.TrackId
GROUP BY Track.TrackId, Track.Name, Album.Title, Artist.Name
ORDER BY TotalRevenue DESC
LIMIT 5;
