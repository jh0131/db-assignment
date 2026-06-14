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
WHERE neighbor_rank <= 30
;
CREATE INDEX idx_similar_users ON similar_users (uindex, vindex);
CREATE INDEX idx_similar_users_neighbor ON similar_users (vindex);

CREATE TEMPORARY TABLE user_scores AS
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
CREATE INDEX idx_user_scores ON user_scores (uindex, iindex);

CREATE TEMPORARY TABLE user_ranked AS
SELECT
    uindex,
    iindex,
    user_rank
FROM (
    SELECT
        us.uindex,
        us.iindex,
        ROW_NUMBER() OVER (
            PARTITION BY us.uindex
            ORDER BY
                us.score DESC,
                ist.count DESC,
                us.iindex ASC
        ) AS user_rank
    FROM user_scores us
    JOIN item_stats ist
        ON us.iindex = ist.iindex
) ranked
WHERE user_rank <= 300
;
CREATE INDEX idx_user_ranked ON user_ranked (uindex, iindex);

CREATE TEMPORARY TABLE similar_items AS
SELECT
    iindex,
    jindex,
    similarity
FROM (
    SELECT
        ip.iindex,
        ip.jindex,
        ip.co_count::DOUBLE PRECISION
            / SQRT((ist.count * jst.count)::DOUBLE PRECISION) AS similarity,
        ROW_NUMBER() OVER (
            PARTITION BY ip.iindex
            ORDER BY
                ip.co_count::DOUBLE PRECISION
                    / SQRT((ist.count * jst.count)::DOUBLE PRECISION) DESC,
                ip.co_count DESC,
                ip.jindex ASC
        ) AS neighbor_rank
    FROM (
        SELECT
            a.iindex,
            b.iindex AS jindex,
            COUNT(*) AS co_count
        FROM interaction a
        JOIN interaction b
            ON a.uindex = b.uindex
            AND a.iindex <> b.iindex
        GROUP BY
            a.iindex,
            b.iindex
    ) ip
    JOIN item_stats ist
        ON ip.iindex = ist.iindex
    JOIN item_stats jst
        ON ip.jindex = jst.iindex
) ranked
WHERE neighbor_rank <= 20
;
CREATE INDEX idx_similar_items ON similar_items (iindex, jindex);

CREATE TEMPORARY TABLE item_scores AS
SELECT
    ui.uindex,
    si.jindex AS iindex,
    SUM(si.similarity) AS score
FROM interaction ui
JOIN similar_items si
    ON ui.iindex = si.iindex
LEFT JOIN interaction seen
    ON ui.uindex = seen.uindex
    AND si.jindex = seen.iindex
WHERE seen.uindex IS NULL
GROUP BY
    ui.uindex,
    si.jindex
;
CREATE INDEX idx_item_scores ON item_scores (uindex, iindex);

CREATE TEMPORARY TABLE item_ranked AS
SELECT
    uindex,
    iindex,
    item_rank
FROM (
    SELECT
        iscore.uindex,
        iscore.iindex,
        ROW_NUMBER() OVER (
            PARTITION BY iscore.uindex
            ORDER BY
                iscore.score DESC,
                ist.count DESC,
                iscore.iindex ASC
        ) AS item_rank
    FROM item_scores iscore
    JOIN item_stats ist
        ON iscore.iindex = ist.iindex
) ranked
WHERE item_rank <= 300
;
CREATE INDEX idx_item_ranked ON item_ranked (uindex, iindex);

CREATE TEMPORARY TABLE candidate_scores AS
SELECT
    uindex,
    iindex,
    SUM(score) AS score
FROM (
    SELECT
        uindex,
        iindex,
        1.0 / (60 + user_rank) AS score
    FROM user_ranked
    UNION ALL
    SELECT
        uindex,
        iindex,
        0.3 / (60 + item_rank) AS score
    FROM item_ranked
    UNION ALL
    SELECT
        us.uindex,
        pi.iindex,
        0.0 AS score
    FROM user_stats us
    CROSS JOIN popular_items pi
    LEFT JOIN interaction seen
        ON us.uindex = seen.uindex
        AND pi.iindex = seen.iindex
    WHERE seen.uindex IS NULL
        AND pi.popularity_rank <= 500
) combined
GROUP BY
    uindex,
    iindex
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
        cs.uindex,
        cs.iindex,
        ROW_NUMBER() OVER (
            PARTITION BY cs.uindex
            ORDER BY
                cs.score DESC,
                ist.count DESC,
                cs.iindex ASC
        ) AS ranking
    FROM candidate_scores cs
    JOIN item_stats ist
        ON cs.iindex = ist.iindex
) ranked
WHERE ranking <= 100
;
