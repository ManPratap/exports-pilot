CREATE TABLE exports (
    id         bigserial PRIMARY KEY,
    status     text NOT NULL DEFAULT 'queued',
    file_key   text,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX exports_created_at ON exports (created_at);

CREATE TABLE export_rows (
    export_id bigint NOT NULL REFERENCES exports (id) ON DELETE CASCADE,
    id        bigint NOT NULL,
    title     text NOT NULL,
    PRIMARY KEY (export_id, id)
);
