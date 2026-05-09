WITH input_terms AS (
    SELECT term_id, ord
    FROM unnest(%s::bigint[]) WITH ORDINALITY AS u(term_id, ord)
),
candidate_postings AS (
    SELECT
        limited.document_id,
        input_terms.ord,
        limited.tf
    FROM input_terms
    JOIN LATERAL (
        SELECT document_id, tf
        FROM posting
        WHERE term_id = input_terms.term_id
        ORDER BY tf DESC, document_id
        LIMIT %s
    ) AS limited ON TRUE
)
SELECT document_id
FROM candidate_postings
JOIN document ON document.id = candidate_postings.document_id
GROUP BY document_id
ORDER BY COUNT(1) DESC, ABS(LENGTH(MIN(document.question)) - %s), SUM(tf) DESC, MIN(ord), document_id
LIMIT %s;
