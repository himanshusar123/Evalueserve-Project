-- Query 7: List the top 10 albums by the number of Rock tracks they contain.
SELECT 
    Album.Title AS AlbumTitle, 
    Artist.Name AS ArtistName, 
    COUNT(Track.TrackId) AS RockTrackCount
FROM Album
JOIN Artist ON Album.ArtistId = Artist.ArtistId
JOIN Track ON Album.AlbumId = Track.AlbumId
JOIN Genre ON Track.GenreId = Genre.GenreId
WHERE Genre.Name = 'Rock'
GROUP BY Album.AlbumId, Album.Title, Artist.Name
ORDER BY RockTrackCount DESC, AlbumTitle ASC
LIMIT 10;
