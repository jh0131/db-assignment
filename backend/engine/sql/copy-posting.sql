COPY posting (
    document_id,
    term_id,
    tf
) FROM STDIN WITH (
    FORMAT csv,
    DELIMITER E'\t'
);
