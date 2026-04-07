SELECT pid,
    CASE WHEN LENGTH(content) < 10 THEN 1 ELSE 0 END AS is_short
FROM post
ORDER BY pid DESC;
