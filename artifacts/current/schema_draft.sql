-- AgentHub PostgreSQL DDL 초안 (물리 스키마 확정 제안)
-- 상태: 확정 설계 제안
-- 전제: pgvector 및 PostgreSQL 내부 리소스 관리를 기본 설계로 확정하여 작성한다.
-- 주의: updated_at 자동 갱신 trigger는 MVP 초안에서 제외한다. 애플리케이션 계층 또는 후속 migration에서 처리한다.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS vector;

-- =========================================================
-- 1. User / Auth
-- =========================================================

CREATE TABLE users (
    user_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    github_user_id bigint NOT NULL,
    github_login varchar(100) NOT NULL,
    display_name varchar(100),
    avatar_url text,
    profile_url text,
    role varchar(20) NOT NULL DEFAULT 'USER',
    status varchar(20) NOT NULL DEFAULT 'ACTIVE',
    last_login_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_users_github_user_id UNIQUE (github_user_id),
    CONSTRAINT uq_users_github_login UNIQUE (github_login),
    CONSTRAINT chk_users_role CHECK (role IN ('GUEST', 'USER', 'ADMIN')),
    CONSTRAINT chk_users_status CHECK (status IN ('ACTIVE', 'WITHDRAWN', 'SUSPENDED'))
);

CREATE TABLE user_auth_tokens (
    token_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    provider varchar(30) NOT NULL DEFAULT 'GITHUB',
    token_type varchar(30) NOT NULL,
    encrypted_token text NOT NULL,
    scopes text,
    expires_at timestamptz,
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_user_auth_tokens_provider CHECK (provider IN ('GITHUB')),
    CONSTRAINT chk_user_auth_tokens_type CHECK (token_type IN ('ACCESS', 'REFRESH'))
);

CREATE INDEX idx_user_auth_tokens_user ON user_auth_tokens(user_id);
CREATE UNIQUE INDEX uq_user_auth_tokens_active
    ON user_auth_tokens(user_id, provider, token_type)
    WHERE revoked_at IS NULL;

-- =========================================================
-- 2. Batch / Operation base table
-- repository_snapshots and change_events may reference this table.
-- =========================================================

CREATE TABLE collection_jobs (
    job_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    job_type varchar(50) NOT NULL,
    status varchar(30) NOT NULL DEFAULT 'QUEUED',
    trigger_type varchar(30) NOT NULL DEFAULT 'SCHEDULED',
    started_at timestamptz,
    ended_at timestamptz,
    total_count integer NOT NULL DEFAULT 0,
    success_count integer NOT NULL DEFAULT 0,
    failed_count integer NOT NULL DEFAULT 0,
    error_message text,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_collection_jobs_type CHECK (job_type IN (
        'COLLECT',
        'SUMMARY',
        'ANALYSIS',
        'REPORT',
        'REANALYSIS'
    )),
    CONSTRAINT chk_collection_jobs_status CHECK (status IN (
        'QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED', 'PARTIAL_SUCCESS'
    )),
    CONSTRAINT chk_collection_jobs_trigger CHECK (trigger_type IN ('SCHEDULED', 'MANUAL', 'RETRY')),
    CONSTRAINT chk_collection_jobs_counts CHECK (
        total_count >= 0 AND success_count >= 0 AND failed_count >= 0
    )
);

-- =========================================================
-- 3. Repository Dataset
-- =========================================================

CREATE TABLE repositories (
    repository_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    github_repo_id bigint NOT NULL,
    full_name varchar(255) NOT NULL,
    owner_name varchar(120) NOT NULL,
    repo_name varchar(120) NOT NULL,
    github_url text NOT NULL,
    description text,
    primary_language varchar(80),
    topics jsonb NOT NULL DEFAULT '[]'::jsonb,
    license_name varchar(120),
    homepage_url text,
    default_branch varchar(120),
    is_archived boolean NOT NULL DEFAULT false,
    is_fork boolean NOT NULL DEFAULT false,
    visibility_status varchar(20) NOT NULL DEFAULT 'VISIBLE',
    stars_total integer NOT NULL DEFAULT 0,
    stars_7d integer NOT NULL DEFAULT 0,
    forks_total integer NOT NULL DEFAULT 0,
    open_issues_count integer NOT NULL DEFAULT 0,
    watchers_count integer NOT NULL DEFAULT 0,
    run_reports_count integer NOT NULL DEFAULT 0,
    pushed_at timestamptz,
    github_created_at timestamptz,
    github_updated_at timestamptz,
    first_seen_at timestamptz NOT NULL DEFAULT now(),
    last_collected_at timestamptz,
    hidden_at timestamptz,
    hidden_reason text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_repositories_github_repo_id UNIQUE (github_repo_id),
    CONSTRAINT uq_repositories_full_name UNIQUE (full_name),
    CONSTRAINT chk_repositories_visibility CHECK (visibility_status IN ('VISIBLE', 'HIDDEN', 'EXCLUDED')),
    CONSTRAINT chk_repositories_counts CHECK (
        stars_total >= 0 AND forks_total >= 0 AND open_issues_count >= 0 AND watchers_count >= 0 AND run_reports_count >= 0
    )
);

CREATE TABLE repository_snapshots (
    snapshot_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    collection_job_id uuid REFERENCES collection_jobs(job_id) ON DELETE SET NULL,
    commit_sha varchar(40) NOT NULL, -- 수집 및 분석 시점의 고정 commit SHA
    stars integer NOT NULL DEFAULT 0,
    forks integer NOT NULL DEFAULT 0,
    open_issues integer NOT NULL DEFAULT 0,
    watchers integer NOT NULL DEFAULT 0,
    commits_30d integer,
    releases_count integer,
    latest_release_tag varchar(255),
    latest_release_published_at timestamptz,
    pushed_at timestamptz,
    github_updated_at timestamptz,
    captured_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_repository_snapshots_counts CHECK (
        stars >= 0 AND forks >= 0 AND open_issues >= 0 AND watchers >= 0
        AND (commits_30d IS NULL OR commits_30d >= 0)
        AND (releases_count IS NULL OR releases_count >= 0)
    )
);

CREATE TABLE repository_files (
    file_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    path text NOT NULL,
    file_role varchar(30) NOT NULL DEFAULT 'OTHER',
    file_type varchar(80),
    content_hash varchar(128),
    byte_size integer,
    content_excerpt text,
    raw_storage_uri text,
    collected_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_repository_files_role CHECK (file_role IN ('README', 'MANIFEST', 'CONFIG', 'SKILL', 'DOC', 'OTHER')),
    CONSTRAINT chk_repository_files_byte_size CHECK (byte_size IS NULL OR byte_size >= 0)
);

-- =========================================================
-- 4. Summary / Analysis
-- =========================================================

CREATE TABLE repository_summaries (
    summary_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    status varchar(40) NOT NULL,
    -- 언어 정책: one_line_summary, readme_summary, project_purpose는 한국어 단일 문자열로 저장한다. { ko, en } 이중언어 JSONB를 사용하지 않는다.
    one_line_summary text,
    readme_summary text,
    project_purpose text,
    target_users jsonb NOT NULL DEFAULT '[]'::jsonb,
    possible_agent_relevance jsonb,
    followup_hints jsonb,
    -- summary_limitations: missing_inputs, truncated_inputs, notes를 구분하는 구조화 JSONB 객체
    -- 예시: { "missing_inputs": [], "truncated_inputs": [], "notes": ["README 기준 요약"] }
    summary_limitations jsonb,
    model_name varchar(120),
    prompt_version varchar(80),
    generated_at timestamptz,
    error_message text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_repository_summaries_repo_snapshot UNIQUE (repository_id, snapshot_id),
    CONSTRAINT chk_repository_summaries_status CHECK (status IN ('completed', 'insufficient_context', 'failed'))
);

-- =========================================================
-- 4. Source Code Indexing (목표 설계 신규 반영)
-- =========================================================

CREATE TABLE source_chunks (
    chunk_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    file_path text NOT NULL,
    content text NOT NULL,
    start_line integer,
    end_line integer,
    content_hash varchar(64) NOT NULL,
    chunk_type varchar(30) NOT NULL DEFAULT 'code',
    embedding vector(1536), -- 의미 검색용 임베딩 벡터 데이터
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_source_chunks_type CHECK (chunk_type IN ('code', 'doc', 'config', 'other'))
);

CREATE TABLE content_indices (
    index_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    chunking_version varchar(50) NOT NULL,
    embedding_model varchar(100) NOT NULL,
    embedding_dimension integer NOT NULL,
    index_version varchar(50) NOT NULL,
    status varchar(30) NOT NULL DEFAULT 'PENDING',
    error_message text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_content_indices_key UNIQUE (snapshot_id, chunking_version, embedding_model, embedding_dimension, index_version),
    CONSTRAINT chk_content_indices_status CHECK (status IN ('PENDING', 'BUILDING', 'COMPLETED', 'FAILED'))
);

-- =========================================================
-- 5. Analysis & Job (목표 설계 개편 및 신규 반영)
-- =========================================================

CREATE TABLE analysis_jobs (
    job_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    analysis_version varchar(50) NOT NULL, -- 요청된 분석 버전 식별자 (예: analysis-v2)
    analysis_id uuid, -- 완료 후 생성된 분석 결과 FK
    status varchar(30) NOT NULL DEFAULT 'QUEUED',
    error_message text,
    started_at timestamptz, -- 실제 작업 시작 시각
    heartbeat_at timestamptz, -- 최종 활성 신호 시각
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT fk_analysis_jobs_analysis_id FOREIGN KEY (analysis_id) REFERENCES repository_analyses(analysis_id) ON DELETE SET NULL,
    CONSTRAINT chk_analysis_jobs_status CHECK (status IN ('QUEUED', 'RUNNING', 'COMPLETED', 'FAILED'))
);

CREATE TABLE repository_analyses (
    analysis_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    analysis_version varchar(50) NOT NULL, -- 분석 버전 식별자 (예: analysis-v2)
    status varchar(40) NOT NULL,
    agent_type varchar(30) NOT NULL DEFAULT 'Unknown',
    result_json jsonb NOT NULL,
    model_name varchar(120),
    prompt_version varchar(80),
    analysis_completed_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_repository_analyses_key UNIQUE (repository_id, snapshot_id, analysis_version),
    CONSTRAINT chk_repository_analyses_status CHECK (status IN ('completed', 'completed_with_limitations')),
    CONSTRAINT chk_repository_analyses_agent_type CHECK (agent_type IN (
        'MCP', 'Skill', 'Eval', 'ToolUse', 'Framework', 'Other', 'Unknown'
    ))
);

CREATE TABLE user_analysis_requests (
    request_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    analysis_id uuid REFERENCES repository_analyses(analysis_id) ON DELETE SET NULL,
    requested_lang varchar(10) NOT NULL DEFAULT 'ko',
    requested_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE analysis_reports (
    report_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    lang varchar(10) NOT NULL,
    title varchar(255) NOT NULL,
    body_markdown text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_analysis_reports_key UNIQUE (analysis_id, lang)
);

-- =========================================================
-- 6. 기존 Claim 관련 테이블 (보조 추적 및 deprecated 후보)
-- =========================================================

CREATE TABLE analysis_claims (
    claim_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    claim_text text NOT NULL,
    claim_source_path text,
    evidence_status varchar(30) NOT NULL DEFAULT 'unknown',
    confidence numeric(4,3),
    position integer,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_analysis_claims_evidence_status CHECK (
        evidence_status IN ('supported', 'partially_supported', 'unsupported', 'unknown')
    ),
    CONSTRAINT chk_analysis_claims_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
    CONSTRAINT chk_analysis_claims_position CHECK (position IS NULL OR position >= 0)
);

CREATE TABLE evidence_signals (
    evidence_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    claim_id uuid REFERENCES analysis_claims(claim_id) ON DELETE SET NULL,
    signal_type varchar(80) NOT NULL,
    path text,
    chunk_id uuid REFERENCES source_chunks(chunk_id) ON DELETE SET NULL,
    line_start integer,
    line_end integer,
    content_excerpt text,
    content_hash varchar(64),
    summary jsonb,
    confidence numeric(4,3),
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_evidence_signals_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1)
);

CREATE TABLE risk_signals (
    risk_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    risk_type varchar(80) NOT NULL,
    summary jsonb,
    severity varchar(20) NOT NULL DEFAULT 'Suggestion',
    evidence_path text,
    confidence numeric(4,3),
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_risk_signals_severity CHECK (severity IN ('Critical', 'Major', 'Minor', 'Suggestion')),
    CONSTRAINT chk_risk_signals_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1)
);

-- =========================================================
-- 5. Trend / Report
-- =========================================================

CREATE TABLE reports_documents (
    report_doc_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    period_type varchar(20) NOT NULL,
    period_start date NOT NULL,
    period_end date NOT NULL,
    title jsonb NOT NULL,
    body jsonb NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'DRAFT',
    generated_at timestamptz,
    published_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_reports_documents_period UNIQUE (period_type, period_start, period_end),
    CONSTRAINT chk_reports_documents_period_type CHECK (period_type IN ('WEEKLY', 'MONTHLY')),
    CONSTRAINT chk_reports_documents_status CHECK (status IN ('DRAFT', 'PUBLISHED', 'ARCHIVED', 'HIDDEN')),
    CONSTRAINT chk_reports_documents_period CHECK (period_start <= period_end)
);

-- =========================================================
-- 6. Interest / Notification
-- =========================================================

CREATE TABLE bookmarks (
    bookmark_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_bookmarks_user_repository UNIQUE (user_id, repository_id)
);

CREATE TABLE read_statuses (
    read_status_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    status varchar(20) NOT NULL DEFAULT 'READ',
    read_at timestamptz,
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_read_statuses_user_repository UNIQUE (user_id, repository_id),
    CONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD', 'FOLLOW_UP'))
);

CREATE TABLE notifications (
    notification_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid REFERENCES repositories(repository_id) ON DELETE SET NULL,
    type varchar(40) NOT NULL,
    title jsonb NOT NULL,
    body jsonb,
    target_url text,
    is_read boolean NOT NULL DEFAULT false,
    read_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_notifications_type CHECK (type IN (
        'RELEASE',
        'STAR_SURGE',
        'REANALYSIS_COMPLETED',
        'SYSTEM'
    ))
);

-- =========================================================
-- 7. Community
-- =========================================================

CREATE TABLE free_posts (
    post_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    title varchar(300) NOT NULL,
    body text NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PUBLISHED',
    view_count integer NOT NULL DEFAULT 0,
    hidden_at timestamptz,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_free_posts_status CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED')),
    CONSTRAINT chk_free_posts_view_count CHECK (view_count >= 0)
);

CREATE TABLE repository_posts (
    post_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    title varchar(300) NOT NULL,
    body text NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PUBLISHED',
    view_count integer NOT NULL DEFAULT 0,
    hidden_at timestamptz,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_repository_posts_status CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED')),
    CONSTRAINT chk_repository_posts_view_count CHECK (view_count >= 0)
);

CREATE TABLE comments (
    comment_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    post_type varchar(20) NOT NULL,
    post_id uuid NOT NULL,
    parent_comment_id uuid REFERENCES comments(comment_id) ON DELETE SET NULL,
    body text NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PUBLISHED',
    hidden_at timestamptz,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_comments_post_type CHECK (post_type IN ('FREE', 'REPOSITORY')),
    CONSTRAINT chk_comments_status CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED'))
    -- post_type + post_id is a polymorphic reference to free_posts or repository_posts.
    -- Strict FK enforcement requires either separate comment tables or application-level validation.
);

CREATE TABLE reactions (
    reaction_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    target_type varchar(30) NOT NULL,
    target_id uuid NOT NULL,
    reaction_type varchar(30) NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_reactions_user_target_type_id_type UNIQUE (user_id, target_type, target_id, reaction_type),
    CONSTRAINT chk_reactions_target_type CHECK (target_type IN ('FREE_POST', 'REPOSITORY_POST', 'COMMENT')),
    CONSTRAINT chk_reactions_type CHECK (reaction_type IN ('LIKE', 'HELPFUL', 'TRIED', 'INSIGHTFUL'))
    -- target_type + target_id is a polymorphic reference. Enforce target existence in application layer for MVP.
);

-- =========================================================
-- 8. Report / Admin
-- =========================================================

CREATE TABLE reports (
    report_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    reporter_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    target_type varchar(40) NOT NULL,
    target_id uuid,
    reason_type varchar(40) NOT NULL,
    description text,
    status varchar(20) NOT NULL DEFAULT 'PENDING',
    handled_by uuid REFERENCES users(user_id) ON DELETE SET NULL,
    handled_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_reports_target_type CHECK (target_type IN (
        'FREE_POST', 'REPOSITORY_POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'
    )),
    CONSTRAINT chk_reports_reason_type CHECK (reason_type IN (
        'SPAM',
        'ABUSE',
        'OFF_TOPIC',
        'ANALYSIS_ERROR',
        'EVIDENCE_SUGGESTION',
        'OTHER'
    )),
    CONSTRAINT chk_reports_status CHECK (status IN ('PENDING', 'REVIEWING', 'RESOLVED', 'REJECTED'))
);

CREATE TABLE admin_action_logs (
    log_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    admin_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    report_id uuid REFERENCES reports(report_id) ON DELETE SET NULL,
    action_type varchar(40) NOT NULL,
    target_type varchar(40) NOT NULL,
    target_id uuid,
    reason text,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_admin_action_logs_action_type CHECK (action_type IN (
        'HIDE', 'DELETE', 'RESTORE', 'RESOLVE_REPORT', 'REQUEST_REANALYSIS', 'HIDE_REPOSITORY', 'UPDATE_STATUS'
    ))
);

-- =========================================================
-- 9. Change Events
-- =========================================================

CREATE TABLE change_events (
    event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid REFERENCES repository_snapshots(snapshot_id) ON DELETE SET NULL,
    collection_job_id uuid REFERENCES collection_jobs(job_id) ON DELETE SET NULL,
    event_type varchar(50) NOT NULL,
    before_value jsonb,
    after_value jsonb,
    detected_at timestamptz NOT NULL DEFAULT now(),
    processed_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_change_events_type CHECK (event_type IN (
        'NEW_REPOSITORY',
        'RELEASE_CREATED',
        'STAR_SPIKE',
        'METADATA_CHANGED',
        'PUSHED',
        'REANALYSIS_NEEDED'
    ))
);

-- =========================================================
-- 10. Indexes
-- =========================================================

-- repositories: list/search/filter
CREATE INDEX idx_repositories_language_visible
    ON repositories(primary_language, visibility_status);

CREATE INDEX idx_repositories_topics_gin
    ON repositories USING gin (topics jsonb_path_ops);

CREATE INDEX idx_repositories_full_name_trgm
    ON repositories USING gin (full_name gin_trgm_ops);

CREATE INDEX idx_repositories_description_trgm
    ON repositories USING gin (description gin_trgm_ops)
    WHERE description IS NOT NULL;

CREATE INDEX idx_repositories_first_seen
    ON repositories(first_seen_at DESC);

CREATE INDEX idx_repositories_stars
    ON repositories(stars_total DESC);

CREATE INDEX idx_repositories_stars_7d
    ON repositories(stars_7d DESC);

CREATE INDEX idx_repositories_pushed
    ON repositories(pushed_at DESC NULLS LAST);

CREATE INDEX idx_repositories_visible_recent
    ON repositories(visibility_status, first_seen_at DESC);

-- repository_snapshots: latest snapshot and trend candidates
CREATE INDEX idx_snapshots_repo_captured
    ON repository_snapshots(repository_id, captured_at DESC);

CREATE INDEX idx_snapshots_stars_captured
    ON repository_snapshots(captured_at DESC, stars DESC);

CREATE INDEX idx_snapshots_collection_job
    ON repository_snapshots(collection_job_id);

-- repository_files: analysis input lookup
CREATE INDEX idx_repository_files_repo_path
    ON repository_files(repository_id, path);

CREATE INDEX idx_repository_files_snapshot_role
    ON repository_files(snapshot_id, file_role);

CREATE INDEX idx_repository_files_hash
    ON repository_files(content_hash)
    WHERE content_hash IS NOT NULL;

-- summaries: latest summary
CREATE INDEX idx_summaries_repo_generated
    ON repository_summaries(repository_id, generated_at DESC NULLS LAST);

CREATE INDEX idx_summaries_completed
    ON repository_summaries(repository_id, generated_at DESC NULLS LAST)
    WHERE status = 'completed';

CREATE INDEX idx_summaries_snapshot
    ON repository_summaries(snapshot_id);

-- analyses: latest analysis and queue state
CREATE INDEX idx_analyses_repo_completed
    ON repository_analyses(repository_id, analysis_completed_at DESC NULLS LAST);

CREATE INDEX idx_analyses_status
    ON repository_analyses(status, created_at);

CREATE INDEX idx_analyses_snapshot_version
    ON repository_analyses(repository_id, snapshot_id, analysis_version);

CREATE INDEX idx_indices_version
    ON content_indices(snapshot_id, chunking_version, embedding_model, embedding_dimension);

CREATE INDEX idx_source_chunks_embedding
    ON source_chunks USING hnsw (embedding vector_cosine_ops);

CREATE INDEX idx_analyses_agent_type
    ON repository_analyses(agent_type, status);

-- claims/evidence/risk
CREATE INDEX idx_claims_analysis
    ON analysis_claims(analysis_id, position);

CREATE INDEX idx_evidence_analysis
    ON evidence_signals(analysis_id);

CREATE INDEX idx_evidence_claim
    ON evidence_signals(claim_id)
    WHERE claim_id IS NOT NULL;

CREATE INDEX idx_risk_analysis
    ON risk_signals(analysis_id, severity);

-- reports_documents
CREATE INDEX idx_reports_documents_period
    ON reports_documents(period_type, period_start DESC);

CREATE INDEX idx_reports_documents_published
    ON reports_documents(period_type, published_at DESC)
    WHERE status = 'PUBLISHED';

-- interest/notification
CREATE INDEX idx_bookmarks_user_created
    ON bookmarks(user_id, created_at DESC);

CREATE INDEX idx_bookmarks_repository
    ON bookmarks(repository_id);

CREATE INDEX idx_read_statuses_user
    ON read_statuses(user_id, updated_at DESC);

CREATE INDEX idx_notifications_user_created
    ON notifications(user_id, created_at DESC);

CREATE INDEX idx_notifications_user_unread
    ON notifications(user_id, created_at DESC)
    WHERE is_read = false;

CREATE INDEX idx_notifications_repository
    ON notifications(repository_id)
    WHERE repository_id IS NOT NULL;

-- community
CREATE INDEX idx_free_posts_status_created
    ON free_posts(status, created_at DESC);

CREATE INDEX idx_free_posts_user_created
    ON free_posts(user_id, created_at DESC)
    WHERE user_id IS NOT NULL;

CREATE INDEX idx_repository_posts_repo_created
    ON repository_posts(repository_id, status, created_at DESC);

CREATE INDEX idx_repository_posts_user_created
    ON repository_posts(user_id, created_at DESC)
    WHERE user_id IS NOT NULL;

CREATE INDEX idx_comments_post
    ON comments(post_type, post_id, created_at);

CREATE INDEX idx_comments_user_created
    ON comments(user_id, created_at DESC)
    WHERE user_id IS NOT NULL;

CREATE INDEX idx_reactions_target
    ON reactions(target_type, target_id);

-- report/admin
CREATE INDEX idx_reports_status_created
    ON reports(status, created_at DESC);

CREATE INDEX idx_reports_target
    ON reports(target_type, target_id);

CREATE INDEX idx_reports_reporter
    ON reports(reporter_id, created_at DESC)
    WHERE reporter_id IS NOT NULL;

CREATE INDEX idx_admin_logs_target
    ON admin_action_logs(target_type, target_id, created_at DESC);

CREATE INDEX idx_admin_logs_report
    ON admin_action_logs(report_id)
    WHERE report_id IS NOT NULL;

-- batch/operation
CREATE INDEX idx_collection_jobs_status
    ON collection_jobs(status, started_at DESC NULLS LAST);

CREATE INDEX idx_collection_jobs_type_created
    ON collection_jobs(job_type, created_at DESC);

CREATE INDEX idx_change_events_repo_detected
    ON change_events(repository_id, detected_at DESC);

CREATE INDEX idx_change_events_unprocessed
    ON change_events(event_type, detected_at)
    WHERE processed_at IS NULL;

CREATE INDEX idx_change_events_collection_job
    ON change_events(collection_job_id)
    WHERE collection_job_id IS NOT NULL;

-- =========================================================
-- 11. Notes
-- =========================================================

-- * PostgreSQL 및 pgvector를 최종 데이터베이스 및 임베딩 관리 인프라로 확정한다.
-- * [결정 필요 - 데이터베이스 ORM] JPA/MyBatis/SQLAlchemy 등 프레임워크 선택에 따라 일부 index/constraint 명명 규칙은 실제 엔티티 명명과 동기화되어야 한다.
-- * [결정 필요 - Object Storage 연계] repository_files.raw_storage_uri는 소스 수집 파일의 Object Storage 저장 정책 수립 시 연계 및 확정한다.
-- * [운영 참고] comments/reactions/reports의 polymorphic target 구조는 MVP 단순화를 위한 선택이다. 엄격한 FK 무결성이 필요하면 대상별 테이블 분리를 검토한다.
-- * [운영 참고] updated_at 자동 갱신은 trigger 또는 application layer 중 하나로 일관되게 처리한다.
