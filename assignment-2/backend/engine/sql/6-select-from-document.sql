SELECT question, answer
FROM document
WHERE id = %s
LIMIT 1;
