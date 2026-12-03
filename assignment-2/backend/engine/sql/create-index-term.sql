CREATE UNIQUE INDEX idx_term_content
ON term (content)
INCLUDE (id);
