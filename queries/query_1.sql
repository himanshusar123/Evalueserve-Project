-- Query 1: Find the top 5 artists by the number of albums they have released.
SELECT 
    Artist.ArtistId,
    Artist.Name AS ArtistName, 
    COUNT(Album.AlbumId) AS AlbumCount
FROM Artist
JOIN Album ON Artist.ArtistId = Album.ArtistId
GROUP BY Artist.ArtistId, Artist.Name
ORDER BY AlbumCount DESC, ArtistName ASC
LIMIT 5;
