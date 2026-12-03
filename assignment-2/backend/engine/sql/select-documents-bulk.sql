WITH input_documents AS (
    SELECT document_id, ord
    FROM unnest(%s::bigint[]) WITH ORDINALITY AS u(document_id, ord)
)
SELECT document.id, document.question, document.answer
FROM input_documents
JOIN document ON document.id = input_documents.document_id
ORDER BY input_documents.ord;
