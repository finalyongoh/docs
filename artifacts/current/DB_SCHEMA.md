# AgentHub DB 물리 스키마 정의서

## 1. 테이블 목록

| 번호 | 테이블명 | 설명 |
|---|---|---|
| 1 | **batch_sync_logs** | |
| 2 | **content_reports** | |
| 3 | **discussion_comments** | |
| 4 | **discussion_likes** | |
| 5 | **post_comments** | |
| 6 | **post_likes** | |
| 7 | **posts** | |
| 8 | **repositories** | |
| 9 | **repository_analyses** | |
| 10 | **repository_bookmarks** | |
| 11 | **repository_change_logs** | |
| 12 | **repository_discussions** | |
| 13 | **repository_file_trees** | |
| 14 | **repository_metric_snapshots** | |
| 15 | **repository_notifications** | |
| 16 | **repository_readmes** | |
| 17 | **trend_reports** | |
| 18 | **user_social_accounts** | |
| 19 | **users** | |

## 2. 테이블별 상세 물리 정의

### batch_sync_logs

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| agent_related_count | integer | agent_related_count integer not null |
| failed_count | integer | failed_count integer not null |
| readme_fetched_count | integer | readme_fetched_count integer not null |
| saved_count | integer | saved_count integer not null |
| searched_count | integer | searched_count integer not null |
| skipped_count | integer | skipped_count integer not null |
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| ended_at | timestamp(6) | ended_at timestamp(6) with time zone |
| started_at | timestamp(6) | started_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| job_name | varchar(100) | job_name varchar(100) not null |
| error_message | text | error_message text |
| status | varchar(255) | status varchar(255) check (status in ('COMPLETED' |
| 'STARTED')) | not | 'STARTED')) not null |

### content_reports

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| report_id | uuid | report_id uuid not null |
| reporter_id | uuid | reporter_id uuid not null |
| target_id | uuid | target_id uuid not null |
| category | varchar(80) | category varchar(80) not null |
| reason | text | reason text not null |
| status | varchar(255) | status varchar(255) check (status in ('PENDING' |
| 'REVIEWED')) | not | 'REVIEWED')) not null |
| target_type | varchar(255) | target_type varchar(255) check (target_type in ('DISCUSSION' |
| 'REPOSITORY_ANALYSIS')) | not | 'REPOSITORY_ANALYSIS')) not null |

### discussion_comments

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| comment_id | uuid | comment_id uuid not null |
| discussion_id | uuid | discussion_id uuid not null |
| user_id | uuid | user_id uuid not null |
| body | text | body text not null |

### discussion_likes

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| discussion_id | uuid | discussion_id uuid not null |
| like_id | uuid | like_id uuid not null |
| user_id | uuid | user_id uuid not null |

### post_comments

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| comment_id | uuid | comment_id uuid not null |
| post_id | uuid | post_id uuid not null |
| user_id | uuid | user_id uuid not null |
| body | text | body text not null |

### post_likes

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| like_id | uuid | like_id uuid not null |
| post_id | uuid | post_id uuid not null |
| user_id | uuid | user_id uuid not null |

### posts

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| post_id | uuid | post_id uuid not null |
| user_id | uuid | user_id uuid not null |
| image_filename | varchar(100) | image_filename varchar(100) |
| title | varchar(200) | title varchar(200) not null |
| body | text | body text not null |
| status | varchar(255) | status varchar(255) check (status in ('ACTIVE' |
| 'HIDDEN')) | not | 'HIDDEN')) not null |

### repositories

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| agent_score | integer | agent_score integer not null |
| archived | boolean | archived boolean not null |
| fork | boolean | fork boolean not null |
| forks | integer | forks integer not null |
| is_agent_related | boolean | is_agent_related boolean not null |
| open_issues | integer | open_issues integer not null |
| stars | integer | stars integer not null |
| watchers | integer | watchers integer not null |
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| github_created_at | timestamp(6) | github_created_at timestamp(6) with time zone |
| github_id | bigint | github_id bigint not null unique |
| github_updated_at | timestamp(6) | github_updated_at timestamp(6) with time zone |
| last_fetched_at | timestamp(6) | last_fetched_at timestamp(6) with time zone |
| pushed_at | timestamp(6) | pushed_at timestamp(6) with time zone |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| agent_category | varchar(50) | agent_category varchar(50) |
| default_branch | varchar(100) | default_branch varchar(100) |
| language | varchar(100) | language varchar(100) |
| name | varchar(150) | name varchar(150) not null |
| owner | varchar(150) | owner varchar(150) not null |
| license | varchar(200) | license varchar(200) |
| full_name | varchar(300) | full_name varchar(300) not null unique |
| clone_url | varchar(500) | clone_url varchar(500) |
| homepage | varchar(500) | homepage varchar(500) |
| html_url | varchar(500) | html_url varchar(500) |
| readme_summary | varchar(500) | readme_summary varchar(500) |
| description | text | description text |
| topics | text | topics text |

### repository_analyses

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| analysis_id | uuid | analysis_id uuid not null |
| repository_id | uuid | repository_id uuid not null |
| snapshot_id | uuid | snapshot_id uuid not null |
| error_message | varchar(255) | error_message varchar(255) |
| status | varchar(255) | status varchar(255) not null |
| result_json | jsonb | result_json jsonb |

### repository_bookmarks

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| repository_id | uuid | repository_id uuid not null |
| user_id | uuid | user_id uuid not null |

### repository_change_logs

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| detected_at | timestamp(6) | detected_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| repository_id | uuid | repository_id uuid not null |
| change_type | varchar(50) | change_type varchar(50) not null |
| field_name | varchar(100) | field_name varchar(100) not null |
| new_sha | text | new_sha text |
| new_value | text | new_value text |
| old_sha | text | old_sha text |
| old_value | text | old_value text |

### repository_discussions

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| discussion_id | uuid | discussion_id uuid not null |
| repository_id | uuid | repository_id uuid not null |
| user_id | uuid | user_id uuid not null |
| image_filename | varchar(100) | image_filename varchar(100) |
| title | varchar(200) | title varchar(200) not null |
| body | text | body text not null |
| status | varchar(255) | status varchar(255) check (status in ('ACTIVE' |
| 'HIDDEN')) | not | 'HIDDEN')) not null |

### repository_file_trees

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| path_count | integer | path_count integer not null |
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| fetched_at | timestamp(6) | fetched_at timestamp(6) with time zone not null |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| repository_id | uuid | repository_id uuid not null unique |
| tree_json | text | tree_json text not null |

### repository_metric_snapshots

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| captured_on | date | captured_on date not null |
| forks | integer | forks integer not null |
| open_issues | integer | open_issues integer not null |
| stars | integer | stars integer not null |
| watchers | integer | watchers integer not null |
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| pushed_at | timestamp(6) | pushed_at timestamp(6) with time zone |
| id | uuid | id uuid not null |
| repository_id | uuid | repository_id uuid not null |

### repository_notifications

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| is_read | boolean | is_read boolean not null |
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| read_at | timestamp(6) | read_at timestamp(6) with time zone |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| repository_id | uuid | repository_id uuid not null |
| user_id | uuid | user_id uuid not null |
| type | varchar(50) | type varchar(50) not null |
| new_sha | varchar(100) | new_sha varchar(100) |
| old_sha | varchar(100) | old_sha varchar(100) |
| change_key | varchar(200) | change_key varchar(200) not null |
| message | varchar(500) | message varchar(500) not null |

### repository_readmes

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| content_length | integer | content_length integer not null |
| is_truncated | boolean | is_truncated boolean not null |
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| fetched_at | timestamp(6) | fetched_at timestamp(6) with time zone not null |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| repository_id | uuid | repository_id uuid not null unique |
| sha | varchar(100) | sha varchar(100) |
| path | varchar(200) | path varchar(200) not null |
| content | text | content text |

### trend_reports

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| period_end | date | period_end date not null |
| period_start | date | period_start date not null |
| generated_at | timestamp(6) | generated_at timestamp(6) with time zone not null |
| id | uuid | id uuid not null |
| model_name | varchar(100) | model_name varchar(100) |
| prompt_version | varchar(100) | prompt_version varchar(100) |
| title | varchar(300) | title varchar(300) not null |
| content_json | text | content_json text not null |
| error_message | text | error_message text |
| status | varchar(255) | status varchar(255) check (status in ('FAILED' |
| 'PUBLISHED')) | not | 'PUBLISHED')) not null |

### user_social_accounts

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| social_account_id | uuid | social_account_id uuid not null |
| user_id | uuid | user_id uuid not null |
| provider_id | varchar(255) | provider_id varchar(255) not null |
| provider | varchar(255) | provider varchar(255) check (provider in ('GITHUB' |
| 'GOOGLE')) | not | 'GOOGLE')) not null |

### users

| 컬럼명 | 타입 | 상세 |
|---|---|---|
| created_at | timestamp(6) | created_at timestamp(6) with time zone not null |
| updated_at | timestamp(6) | updated_at timestamp(6) with time zone not null |
| user_id | uuid | user_id uuid not null |
| nickname | varchar(100) | nickname varchar(100) not null |
| email | varchar(255) | email varchar(255) not null |
| password | varchar(255) | password varchar(255) not null |
| profile_image_filename | varchar(255) | profile_image_filename varchar(255) |
| role | varchar(255) | role varchar(255) check (role in ('ADMIN' |
| 'USER')) | not | 'USER')) not null |
| status | varchar(255) | status varchar(255) check (status in ('ACTIVE' |
| 'RESTRICTED')) | not | 'RESTRICTED')) not null |

