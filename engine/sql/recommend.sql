TRUNCATE TABLE recommend;

CREATE TEMPORARY TABLE df AS
SELECT
    iindex,
    COUNT(*) AS count
FROM interaction
GROUP BY
    iindex
;
CREATE INDEX idx_df ON df (iindex);

CREATE TEMPORARY TABLE I AS
SELECT
    iindex,
    ROW_NUMBER() OVER (
        ORDER BY
            count DESC,
            iindex ASC
    ) AS ranking
FROM df;
CREATE INDEX idx_I ON I (iindex);

CREATE TEMPORARY TABLE U AS
SELECT
    DISTINCT uindex
FROM interaction;
CREATE INDEX idx_U ON U (uindex);

INSERT INTO recommend (
    uindex,
    iindex,
    ranking
) SELECT
    u.uindex,
    i.iindex,
    i.ranking
FROM U u
CROSS JOIN I i;
