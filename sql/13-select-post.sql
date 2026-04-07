SELECT 
p.pid, 
p.content

FROM post p
JOIN likes l ON p.pid = l.pid

WHERE l.aid = 1
ORDER BY p.pid DESC;
