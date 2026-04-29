CREATE INDEX idx_posting_term_tf_document
ON posting (term_id, tf DESC, document_id);
