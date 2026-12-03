COPY document (
    id,
    question,
    answer
) FROM STDIN WITH (
    FORMAT csv,
    DELIMITER E'\t'
);
