
CREATE TABLE IF NOT EXISTS repositories (

    id SERIAL PRIMARY KEY,

    repository_name VARCHAR(255) NOT NULL,

    description TEXT,

    stars INTEGER DEFAULT 0,

    forks INTEGER DEFAULT 0,

    watchers INTEGER DEFAULT 0,

    language VARCHAR(100),

    open_issues INTEGER DEFAULT 0,

    created_at TIMESTAMPTZ,

    updated_at TIMESTAMPTZ,

    default_branch VARCHAR(100),

    html_url TEXT NOT NULL,

    created_on TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (repository_name, html_url)

);



CREATE TABLE IF NOT EXISTS collection_runs (

    id SERIAL PRIMARY KEY,

    repository_id INTEGER NOT NULL,

    started_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMPTZ,

    status VARCHAR(20) DEFAULT 'running',

    repository_records INTEGER DEFAULT 0,

    language_records INTEGER DEFAULT 0,

    contributor_records INTEGER DEFAULT 0,

    commit_records INTEGER DEFAULT 0,

    error_message TEXT,

    CONSTRAINT fk_collection_repository
        FOREIGN KEY (repository_id)
        REFERENCES repositories(id)
        ON DELETE CASCADE,

    CONSTRAINT chk_collection_status
        CHECK (status IN ('running', 'success', 'failed','partial'))

);


CREATE TABLE IF NOT EXISTS languages (

    id SERIAL PRIMARY KEY,

    repository_id INTEGER NOT NULL,

    run_id INTEGER NOT NULL,

    language VARCHAR(100) NOT NULL,

    bytes BIGINT DEFAULT 0,

    percentage DECIMAL(5,2) DEFAULT 0,

    created_on TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_language_repository
        FOREIGN KEY (repository_id)
        REFERENCES repositories(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_language_run
        FOREIGN KEY (run_id)
        REFERENCES collection_runs(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_repository_language_run
        UNIQUE (repository_id, run_id, language)

);


CREATE TABLE IF NOT EXISTS contributors (

    id SERIAL PRIMARY KEY,

    repository_id INTEGER NOT NULL,

    run_id INTEGER NOT NULL,

    username VARCHAR(255) NOT NULL,

    contributions INTEGER DEFAULT 0,

    profile_url TEXT,

    avatar_url TEXT,

    rank INTEGER,

    created_on TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_contributor_repository
        FOREIGN KEY (repository_id)
        REFERENCES repositories(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_contributor_run
        FOREIGN KEY (run_id)
        REFERENCES collection_runs(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_repository_contributor_run
        UNIQUE (repository_id, run_id, username)

);


CREATE TABLE IF NOT EXISTS commits (

    id SERIAL PRIMARY KEY,

    repository_id INTEGER NOT NULL,

    run_id INTEGER NOT NULL,

    sha VARCHAR(64) NOT NULL,

    message TEXT,

    author_name VARCHAR(255),

    author_email VARCHAR(255),

    author_username VARCHAR(255),

    commit_date TIMESTAMPTZ,

    commit_url TEXT,

    commit_day DATE,

    commit_month VARCHAR(7),

    created_on TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_commit_repository
        FOREIGN KEY (repository_id)
        REFERENCES repositories(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_commit_run
        FOREIGN KEY (run_id)
        REFERENCES collection_runs(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_repository_commit
        UNIQUE (repository_id, sha)

);


CREATE TABLE IF NOT EXISTS data_quality_results (

    id SERIAL PRIMARY KEY,

    repository_id INTEGER NOT NULL,

    run_id INTEGER NOT NULL,

    dataset VARCHAR(50) NOT NULL,

    status VARCHAR(20) NOT NULL,

    total_records INTEGER DEFAULT 0,

    duplicate_records INTEGER DEFAULT 0,

    missing_values INTEGER DEFAULT 0,

    missing_values_by_column JSONB DEFAULT '{}'::jsonb,

    missing_required_columns JSONB DEFAULT '[]'::jsonb,

    empty_dataset BOOLEAN DEFAULT FALSE,

    created_on TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_quality_repository
        FOREIGN KEY (repository_id)
        REFERENCES repositories(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_quality_run
        FOREIGN KEY (run_id)
        REFERENCES collection_runs(id)
        ON DELETE CASCADE,

    CONSTRAINT chk_quality_status
        CHECK (status IN ('passed', 'failed')),

    CONSTRAINT uq_quality_run_dataset
        UNIQUE (run_id, dataset)

);
