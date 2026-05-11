WITH input_terms AS (
    SELECT term_id, ord
    FROM unnest(%s::bigint[]) WITH ORDINALITY AS u(term_id, ord)
),
candidate_postings AS (
    SELECT
        posting.document_id,
        input_terms.ord,
        posting.tf
    FROM input_terms
    JOIN LATERAL (
        SELECT document_id, tf
        FROM posting
        WHERE term_id = input_terms.term_id
        ORDER BY tf DESC, document_id
        LIMIT %s
    ) AS posting ON TRUE
)
SELECT candidate_postings.document_id
FROM candidate_postings
JOIN document ON document.id = candidate_postings.document_id
GROUP BY candidate_postings.document_id
ORDER BY
    COUNT(*) DESC,
    ABS(LENGTH(MIN(document.question)) - %s),
    SUM(candidate_postings.tf) DESC,
    MIN(candidate_postings.ord),
    candidate_postings.document_id
LIMIT %s;
