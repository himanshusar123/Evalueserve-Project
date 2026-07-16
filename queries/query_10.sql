-- Query 10: Find the top 10 longest tracks that exceed the average length of all tracks.
SELECT 
    Track.TrackId,
    Track.Name AS TrackName, 
    ROUND(Track.Milliseconds / 60000.0, 2) AS DurationMinutes, 
    Album.Title AS AlbumTitle,
    Genre.Name AS GenreName
FROM Track
JOIN Album ON Track.AlbumId = Album.AlbumId
JOIN Genre ON Track.GenreId = Genre.GenreId
WHERE Track.Milliseconds > (SELECT AVG(Milliseconds) FROM Track)
ORDER BY Track.Milliseconds DESC
LIMIT 10;
