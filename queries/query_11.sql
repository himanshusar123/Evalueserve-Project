-- Query 11: What is the distribution of media types? Find the number of tracks per media type.
SELECT 
    MediaType.Name AS MediaTypeName, 
    COUNT(Track.TrackId) AS TrackCount,
    ROUND(100.0 * COUNT(Track.TrackId) / (SELECT COUNT(*) FROM Track), 2) AS Percentage
FROM MediaType
JOIN Track ON MediaType.MediaTypeId = Track.MediaTypeId
GROUP BY MediaType.MediaTypeId, MediaType.Name
ORDER BY TrackCount DESC;
