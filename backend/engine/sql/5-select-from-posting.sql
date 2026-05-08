SELECT document_id
FROM posting
WHERE term_id = %s
ORDER BY tf DESC, document_id
LIMIT 256;
