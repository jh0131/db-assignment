CREATE VIEW top_account AS
SELECT 
a.aid, 
a.aname, 
COUNT(f.follower) AS follower_count

FROM account a
LEFT JOIN follows f ON a.aid = f.followee

GROUP BY a.aid, a.aname
ORDER BY follower_count DESC, a.aid ASC;
