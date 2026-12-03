WITH input_terms AS (
    SELECT term_id, ord
    FROM unnest(%s::bigint[]) WITH ORDINALITY AS u(term_id, ord)
)
SELECT input_terms.ord, input_terms.term_id, limited.document_id
FROM input_terms
JOIN LATERAL (
    SELECT document_id
    FROM posting
    WHERE term_id = input_terms.term_id
    ORDER BY tf DESC, document_id
    LIMIT %s
) AS limited ON TRUE
ORDER BY input_terms.ord;
