SELECT 
p.pid, 
p.content, 
a.aname, 
COUNT(l.aid) AS like_count
FROM post p

JOIN account a ON p.aid = a.aid
LEFT JOIN likes l ON p.pid = l.pid

GROUP BY p.pid, p.content, a.aname
ORDER BY p.pid DESC;
