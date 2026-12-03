WITH input_terms AS (
    SELECT content, ord
    FROM unnest(%s::varchar[]) WITH ORDINALITY AS u(content, ord)
)
SELECT term.id
FROM input_terms
JOIN term ON term.content = input_terms.content
ORDER BY input_terms.ord;
