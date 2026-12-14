CREATE SCHEMA IF NOT EXISTS agropilot_rag;

CREATE TABLE IF NOT EXISTS agropilot_rag.documents (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source text NOT NULL,
    title text NOT NULL,
    body text NOT NULL,
    search_vector tsvector GENERATED ALWAYS AS (
        to_tsvector('french'::regconfig, title || ' ' || body)
    ) STORED
);

CREATE INDEX IF NOT EXISTS rag_documents_search_idx
    ON agropilot_rag.documents USING gin (search_vector);
