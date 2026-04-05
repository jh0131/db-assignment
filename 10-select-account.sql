SELECT
    a.aname,
    COUNT(DISTINCT f1.followee) AS following,
    COUNT(DISTINCT f2.follower) AS followers
FROM account a
LEFT JOIN follows f1 ON a.aid = f1.follower
LEFT JOIN follows f2 ON a.aid = f2.followee
GROUP BY a.aid, a.aname
ORDER BY a.aid;
