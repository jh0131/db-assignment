TRUNCATE TABLE recommend;

CREATE TEMPORARY TABLE user_stats AS
SELECT
    uindex,
    COUNT(*) AS count
FROM interaction
GROUP BY
    uindex
;
CREATE INDEX idx_user_stats ON user_stats (uindex);

CREATE TEMPORARY TABLE item_stats AS
SELECT
    iindex,
    COUNT(*) AS count
FROM interaction
GROUP BY
    iindex
;
CREATE INDEX idx_item_stats ON item_stats (iindex);

CREATE TEMPORARY TABLE popular_items AS
SELECT
    iindex,
    count,
    ROW_NUMBER() OVER (
        ORDER BY
            count DESC,
            iindex ASC
    ) AS popularity_rank
FROM item_stats
;
CREATE INDEX idx_popular_items ON popular_items (iindex);

CREATE TEMPORARY TABLE similar_users AS
SELECT
    uindex,
    vindex,
    similarity
FROM (
    SELECT
        po.uindex,
        po.vindex,
        po.overlap::DOUBLE PRECISION
            / (us.count + vs.count - po.overlap) AS similarity,
        ROW_NUMBER() OVER (
            PARTITION BY po.uindex
            ORDER BY
                po.overlap::DOUBLE PRECISION
                    / (us.count + vs.count - po.overlap) DESC,
                po.overlap DESC,
                po.vindex ASC
        ) AS neighbor_rank
    FROM (
        SELECT
            a.uindex,
            b.uindex AS vindex,
            COUNT(*) AS overlap
        FROM interaction a
        JOIN interaction b
            ON a.iindex = b.iindex
            AND a.uindex <> b.uindex
        GROUP BY
            a.uindex,
            b.uindex
    ) po
    JOIN user_stats us
        ON po.uindex = us.uindex
    JOIN user_stats vs
        ON po.vindex = vs.uindex
) ranked
WHERE neighbor_rank <= 40
;
CREATE INDEX idx_similar_users ON similar_users (uindex, vindex);
CREATE INDEX idx_similar_users_neighbor ON similar_users (vindex);

CREATE TEMPORARY TABLE cf_scores AS
SELECT
    su.uindex,
    i.iindex,
    SUM(su.similarity) AS score
FROM similar_users su
JOIN interaction i
    ON su.vindex = i.uindex
LEFT JOIN interaction seen
    ON su.uindex = seen.uindex
    AND i.iindex = seen.iindex
WHERE seen.uindex IS NULL
GROUP BY
    su.uindex,
    i.iindex
;
CREATE INDEX idx_cf_scores ON cf_scores (uindex, iindex);

CREATE TEMPORARY TABLE candidates AS
SELECT
    cf.uindex,
    cf.iindex,
    cf.score,
    pis.count AS popularity
FROM cf_scores cf
JOIN item_stats pis
    ON cf.iindex = pis.iindex
UNION ALL
SELECT
    us.uindex,
    pi.iindex,
    0.0 AS score,
    pi.count AS popularity
FROM user_stats us
CROSS JOIN popular_items pi
LEFT JOIN interaction seen
    ON us.uindex = seen.uindex
    AND pi.iindex = seen.iindex
LEFT JOIN cf_scores cf
    ON us.uindex = cf.uindex
    AND pi.iindex = cf.iindex
WHERE seen.uindex IS NULL
    AND cf.uindex IS NULL
;

INSERT INTO recommend (
    uindex,
    iindex,
    ranking
)
SELECT
    uindex,
    iindex,
    ranking
FROM (
    SELECT
        uindex,
        iindex,
        ROW_NUMBER() OVER (
            PARTITION BY uindex
            ORDER BY
                score DESC,
                popularity DESC,
                iindex ASC
        ) AS ranking
    FROM candidates
) ranked
WHERE ranking <= 100
;
