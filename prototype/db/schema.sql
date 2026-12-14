PRAGMA foreign_keys = ON;

CREATE TABLE client (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK (length(trim(name)) > 0)
) STRICT;

CREATE TABLE project (
    id INTEGER PRIMARY KEY,
    client_id INTEGER NOT NULL REFERENCES client(id),
    title TEXT NOT NULL,
    contract_ref TEXT NOT NULL UNIQUE
) STRICT;
CREATE INDEX project_client_idx ON project(client_id);

CREATE TABLE brief (
    project_id INTEGER PRIMARY KEY REFERENCES project(id),
    goal TEXT NOT NULL,
    audience TEXT NOT NULL
) STRICT;

CREATE TABLE revision (
    project_id INTEGER NOT NULL REFERENCES project(id),
    version INTEGER NOT NULL CHECK (version BETWEEN 1 AND 2147483647),
    source_ref TEXT NOT NULL,
    PRIMARY KEY (project_id, version)
) STRICT;

CREATE TABLE approval (
    project_id INTEGER PRIMARY KEY,
    version INTEGER NOT NULL,
    decision_ref TEXT NOT NULL CHECK (length(trim(decision_ref)) > 0),
    FOREIGN KEY (project_id, version) REFERENCES revision(project_id, version)
) STRICT;

CREATE TABLE requirement (
    project_id INTEGER NOT NULL REFERENCES project(id),
    slot TEXT NOT NULL CHECK (length(slot) > 0 AND slot NOT GLOB '*[^a-z0-9_]*'),
    format TEXT NOT NULL CHECK (format IN ('pdf', 'svg', 'png', 'zip')),
    PRIMARY KEY (project_id, slot)
) STRICT;

CREATE TABLE delivery (
    project_id INTEGER NOT NULL REFERENCES project(id),
    attempt INTEGER NOT NULL CHECK (attempt > 0),
    PRIMARY KEY (project_id, attempt)
) STRICT;

CREATE TABLE delivery_file (
    project_id INTEGER NOT NULL,
    attempt INTEGER NOT NULL,
    ordinal INTEGER NOT NULL CHECK (ordinal > 0),
    slot TEXT NOT NULL CHECK (length(slot) > 0 AND slot NOT GLOB '*[^a-z0-9_]*'),
    format TEXT NOT NULL CHECK (format IN ('pdf', 'svg', 'png', 'zip')),
    version INTEGER NOT NULL,
    PRIMARY KEY (project_id, attempt, ordinal),
    FOREIGN KEY (project_id, attempt) REFERENCES delivery(project_id, attempt),
    FOREIGN KEY (project_id, version) REFERENCES revision(project_id, version)
) STRICT;
CREATE INDEX delivery_file_revision_idx ON delivery_file(project_id, version);
