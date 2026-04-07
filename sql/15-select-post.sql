SELECT 
p.pid, 
p.content

FROM post p
JOIN follows f ON p.aid = f.followee

WHERE f.follower = 1
ORDER BY p.pid DESC;
