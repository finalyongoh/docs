-- AgentHub PostgreSQL 물리 DDL 스크립트
-- 상태: 실제 agenthub-backend 물리 스키마와 100% 동기화 완료

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Enums
CREATE TYPE visibility_status AS ENUM ('EXCLUDED', 'HIDDEN', 'VISIBLE');
CREATE TYPE user_status AS ENUM ('ACTIVE', 'SUSPENDED', 'WITHDRAWN');
CREATE TYPE comment_status AS ENUM ('DELETED', 'HIDDEN', 'PUBLISHED');
CREATE TYPE read_status AS ENUM ('FOLLOW_UP', 'READ', 'UNREAD');

-- 1. users 테이블 (사용자 계정)
CREATE TABLE users (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    github_id varchar(100) NOT NULL UNIQUE,
    github_login varchar(100) NOT NULL UNIQUE,
    display_name varchar(150),
    role varchar(50) NOT NULL DEFAULT 'USER',
    status varchar(50) NOT NULL DEFAULT 'ACTIVE',
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now()
);

-- 2. repositories 테이블 (레포지토리 기본 및 1차 요약 메타데이터)
CREATE TABLE repositories (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    github_id bigint NOT NULL UNIQUE,
    full_name varchar(300) NOT NULL UNIQUE,
    owner varchar(150) NOT NULL,
    name varchar(150) NOT NULL,
    description text,
    html_url varchar(500),
    clone_url varchar(500),
    homepage varchar(500),
    default_branch varchar(100),
    language varchar(100),
    topics text,
    stars integer NOT NULL DEFAULT 0,
    forks integer NOT NULL DEFAULT 0,
    watchers integer NOT NULL DEFAULT 0,
    open_issues integer NOT NULL DEFAULT 0,
    license varchar(200),
    pushed_at timestamp,
    github_created_at timestamp,
    github_updated_at timestamp,
    archived boolean NOT NULL DEFAULT false,
    fork boolean NOT NULL DEFAULT false,
    agent_score integer NOT NULL DEFAULT 0,
    is_agent_related boolean NOT NULL DEFAULT false,
    agent_category varchar(50),
    readme_summary varchar(500),
    last_fetched_at timestamp,
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_repositories_is_agent_related ON repositories(is_agent_related);
CREATE INDEX idx_repositories_agent_category ON repositories(agent_category);
CREATE INDEX idx_repositories_stars ON repositories(stars);
CREATE INDEX idx_repositories_pushed_at ON repositories(pushed_at);

-- 3. repository_readmes 테이블 (오픈소스 README 마크다운 원문 - 1:1 관계)
CREATE TABLE repository_readmes (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL UNIQUE REFERENCES repositories(id) ON DELETE CASCADE,
    path varchar(200) NOT NULL,
    sha varchar(100),
    content text,
    content_length integer NOT NULL DEFAULT 0,
    is_truncated boolean NOT NULL DEFAULT false,
    fetched_at timestamp NOT NULL,
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_repository_readmes_sha ON repository_readmes(sha);

-- 4. repository_file_trees 테이블 (디렉터리 파일 트리 JSON - 1:1 관계)
CREATE TABLE repository_file_trees (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL UNIQUE REFERENCES repositories(id) ON DELETE CASCADE,
    tree_json text NOT NULL,
    path_count integer NOT NULL DEFAULT 0,
    fetched_at timestamp NOT NULL,
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_repository_file_trees_fetched_at ON repository_file_trees(fetched_at);

-- 5. repository_analyses 테이블 (2차 AI 구조 대조 및 위험성 심화 분석 결과)
CREATE TABLE repository_analyses (
    analysis_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL,
    status varchar(50) NOT NULL,
    result_json jsonb,
    error_message text,
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_repository_analyses_repo ON repository_analyses(repository_id);
CREATE INDEX idx_repository_analyses_status ON repository_analyses(status);

-- 6. repository_bookmarks 테이블 (관심 북마크)
CREATE TABLE repository_bookmarks (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    created_at timestamp NOT NULL DEFAULT now(),
    CONSTRAINT uk_repository_bookmarks_user_repository UNIQUE (user_id, repository_id)
);

CREATE INDEX idx_repository_bookmarks_user_id ON repository_bookmarks(user_id);
CREATE INDEX idx_repository_bookmarks_repository_id ON repository_bookmarks(repository_id);

-- 7. repository_notifications 테이블 (별도 감지 알림창 내역)
CREATE TABLE repository_notifications (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    type varchar(50) NOT NULL,
    change_key varchar(200) NOT NULL,
    message varchar(500) NOT NULL,
    old_sha varchar(100),
    new_sha varchar(100),
    is_read boolean NOT NULL DEFAULT false,
    read_at timestamp,
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now(),
    CONSTRAINT uk_repository_notifications_unique_change UNIQUE (user_id, repository_id, type, change_key)
);

CREATE INDEX idx_repository_notifications_user_read ON repository_notifications(user_id, is_read);
CREATE INDEX idx_repository_notifications_repository_id ON repository_notifications(repository_id);

-- 8. repository_discussions 테이블 (레포지토리 상세 페이지 내 전용 토론글)
CREATE TABLE repository_discussions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content text NOT NULL,
    created_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_repository_discussions_repo ON repository_discussions(repository_id);

-- 9. posts 테이블 (커뮤니티 자유게시판 글)
CREATE TABLE posts (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title varchar(255) NOT NULL,
    content text NOT NULL,
    status varchar(50) NOT NULL DEFAULT 'PUBLISHED',
    created_at timestamp NOT NULL DEFAULT now(),
    updated_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_posts_user ON posts(user_id);

-- 10. batch_sync_logs 테이블 (동기화 배치 Job 이력 로그)
CREATE TABLE batch_sync_logs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    job_name varchar(100) NOT NULL,
    status varchar(20) NOT NULL,
    started_at timestamp NOT NULL,
    ended_at timestamp,
    searched_count integer NOT NULL DEFAULT 0,
    saved_count integer NOT NULL DEFAULT 0,
    readme_fetched_count integer NOT NULL DEFAULT 0,
    agent_related_count integer NOT NULL DEFAULT 0,
    skipped_count integer NOT NULL DEFAULT 0,
    failed_count integer NOT NULL DEFAULT 0,
    error_message text,
    created_at timestamp NOT NULL DEFAULT now()
);

-- 11. repository_change_logs 테이블 (배치 시점별 변경 감사 로그)
CREATE TABLE repository_change_logs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
    change_type varchar(50) NOT NULL,
    field_name varchar(100) NOT NULL,
    old_value text,
    new_value text,
    old_sha varchar(100),
    new_sha varchar(100),
    detected_at timestamp NOT NULL DEFAULT now()
);

CREATE INDEX idx_repository_change_logs_repository_id ON repository_change_logs(repository_id);
CREATE INDEX idx_repository_change_logs_detected_at ON repository_change_logs(detected_at);
