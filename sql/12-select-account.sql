SELECT 
a.aid, 
a.aname

FROM account a
JOIN post p ON a.aid = p.aid

GROUP BY a.aid, a.aname

HAVING COUNT(p.pid) >= 2
ORDER BY a.aid ASC;
