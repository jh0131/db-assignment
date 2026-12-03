SELECT f2.followee AS aid, 
COUNT(*) AS common_count

FROM follows f1
JOIN follows f2 ON f1.followee = f2.follower

WHERE f1.follower = 1
  AND f2.followee != 1
  AND f2.followee NOT IN (
      SELECT followee FROM follows WHERE follower = 1
  )
GROUP BY f2.followee
ORDER BY common_count DESC, f2.followee ASC;
