COPY term (
    id,
    content,
    df
) FROM STDIN WITH (
    FORMAT csv,
    DELIMITER E'\t'
);
