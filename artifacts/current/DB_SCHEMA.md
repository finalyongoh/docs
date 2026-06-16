# AgentHub DB 물리 스키마 초안

> 상태: 초안이며 검토 필요  
> 기준 문서: `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `시스템설계서.md`  
> 전제: 기존 시스템설계서에서 DB는 최종 확정되지 않았으므로, 본 문서는 **PostgreSQL 채택 가정 초안**이다.  
> 원칙: 문서에 명시되지 않은 항목은 `[추정]`, 결정이 필요한 항목은 `[확인 필요]`로 표시한다.

---

## 1. 문서 목적

본 문서는 AgentHub의 기존 논리 데이터 모델을 실제 PostgreSQL 기반 물리 스키마 초안으로 구체화하기 위한 문서이다.

AgentHub는 GitHub 기반 AI Agent 관련 오픈소스 레포지토리를 수집하고, 1차 Summary 결과와 2차 Analysis 결과를 분리 저장하며, 사용자 관심 관리 및 커뮤니티 신호를 함께 제공하는 서비스이다. 본 문서는 이 요구사항을 구현하기 위해 필요한 테이블, 컬럼, 제약조건, 인덱스, JSONB 사용 정책, 데이터 보관 정책, 마이그레이션 전략을 정의한다.

본 문서는 최종 DDL이 아니라 MVP 구현을 위한 출발점이며, 실제 구현 전 다음 사항은 추가 검토가 필요하다.

- 최종 DBMS 확정
- JPA/MyBatis 선택
- 원문 파일 저장 위치
- 검색 방식
- 운영 백업 및 보관 정책

---

## 2. 설계 원칙

### 2.1 내부 Explore Dataset 기반 조회

사용자 요청마다 GitHub API를 직접 호출하지 않고, Spring Batch가 수집한 내부 Explore Dataset을 기준으로 목록, 상세, 검색, 리포트를 제공한다.

- `repositories`: 레포지토리 기본 정보
- `repository_snapshots`: 시점별 GitHub 메타데이터
- `repository_summaries`: 1차 요약 결과
- `repository_analyses`: 2차 분석 결과
- `reports_documents`: 주간/월간 리포트

### 2.2 사용자 요청 시 GitHub API 직접 호출 지양

GitHub API는 데이터 수집 및 갱신 파이프라인에서 주로 사용한다. 서비스 조회 API는 DB 조회를 우선한다.

단, 다음은 `[확인 필요]`이다.

- 사용자가 신규 레포지토리 URL을 제보했을 때 즉시 GitHub API를 호출할지 여부
- 관리자가 수동 재분석을 요청했을 때 최신 메타데이터를 즉시 갱신할지 여부

### 2.3 Summary와 Analysis 분리 저장

1차 Summary와 2차 Analysis는 책임과 상태가 다르므로 분리 저장한다.

- `repository_summaries`: README, 메타데이터, shallow file tree 기반의 1차 요약
- `repository_analyses`: 정적 파일/디렉토리 신호 기반의 Claims 대조, Agent 유형 분류, Risk 후보 진단

### 2.4 자동 분석 결과와 커뮤니티 신호 분리

AI 자동 분석 결과는 `repository_summaries`, `repository_analyses`, `analysis_claims`, `evidence_signals`, `risk_signals`에 저장한다.

사용자 반응, 댓글, 신고, 실행 경험 등 커뮤니티 신호는 `bookmarks`, `read_statuses`, `free_posts`, `repository_posts`, `comments`, `reactions`, `reports`에 분리 저장한다.

### 2.5 AI 분석 상태와 한계 저장

AI 결과는 완료 여부만 저장하지 않고, 입력 부족, 근거 부족, 분류 불확실, 실패, 재분석 필요 상태를 명시한다.

- Summary 상태: `completed`, `insufficient_context`, `failed`
- Analysis 상태: `not_requested`, `queued`, `running`, `completed`, `insufficient_evidence`, `uncertain_classification`, `failed`, `reanalysis_needed`
- 한계/주의사항: `summary_limitations`(`missing_inputs`, `truncated_inputs`, `notes` 구조화 객체), `analysis_limitations`, `error_message`

### 2.6 soft delete / hidden status 활용

커뮤니티와 운영 데이터는 물리 삭제보다 상태 변경을 우선한다.

- 사용자 탈퇴: `users.status = 'WITHDRAWN'`
- 게시글/댓글 숨김: `status = 'HIDDEN'`
- 게시글/댓글 삭제: `status = 'DELETED'`, 필요 시 본문 비식별화
- 레포지토리 카드 숨김: `repositories.visibility_status = 'HIDDEN'`

### 2.7 다국어 필드는 JSONB 사용 가능

`one_line_summary`, `readme_summary`, `project_purpose` 등 **Summary 텍스트 필드는 현재 한국어 단일 문자열**로 저장한다. `{ ko, en }` 이중언어 객체를 사용하지 않는다.

다국어 동시 제공이 필요한 데이터쌍은 다음 형태의 JSONB를 기본 후보로 둔다.

```json
{
  "ko": "한국어 설명",
  "en": "English description"
}
```

대상 예시는 다음과 같다. (Summary 텍스트 필드는 한국어만 저장, 아래 항목에서 제외)

- `follow_up_guide` (Analysis, 다국어 JSONB)
- `reports_documents.title`
- `reports_documents.body`
- `notifications.title`
- `notifications.body`

### 2.8 대용량 원문 저장 최소화

README 및 주요 파일 전체 원문을 DB에 무조건 저장하지 않는다.

MVP에서는 다음 수준을 우선한다.

- `repository_files.path`
- `repository_files.file_role`
- `repository_files.content_hash`
- `repository_files.content_excerpt` `[추정]`
- `repository_files.raw_storage_uri` `[확인 필요]`

대용량 원문, 압축 파일, 전체 레포지토리 텍스트는 Object Storage 또는 별도 문서 저장소 사용 여부를 후속 결정한다.

---

## 3. 주요 엔티티 그룹

### 3.1 User/Auth

사용자, GitHub OAuth 인증 정보, 권한, 계정 상태를 관리한다.

- `users`
- `user_auth_tokens`

### 3.2 Repository Dataset

GitHub API 기반으로 수집한 레포지토리 기본 정보, 시점별 스냅샷, 주요 파일 신호를 저장한다.

- `repositories`
- `repository_snapshots`
- `repository_files`
- `change_events`

### 3.3 Summary/Analysis

1차 요약 서비스와 2차 분석 에이전트의 결과를 분리 저장한다.

- `repository_summaries`
- `repository_analyses`
- `analysis_claims`
- `evidence_signals`
- `risk_signals`

### 3.4 Trend/Report

주간/월간 탐색 리포트 및 추천 버킷 기반 표시 데이터를 저장한다.

- `reports_documents`
- `repository_snapshots`
- `change_events`

### 3.5 Interest/Notification

사용자별 관심 레포지토리, 읽음 상태, 사이트 내 알림을 저장한다.

- `bookmarks`
- `read_statuses`
- `notifications`

### 3.6 Community

자유게시판, 레포지토리별 토론방, 댓글, 반응을 저장한다.

- `free_posts`
- `repository_posts`
- `comments`
- `reactions`

### 3.7 Report/Admin

신고, 분석 오류 제보, 관리자 조치 로그를 저장한다.

- `reports`
- `admin_action_logs`

### 3.8 Batch/Operation

수집, 요약, 분석, 리포트 생성, 알림 생성 등 운영 배치 상태를 저장한다.

- `collection_jobs`
- `change_events`

---

## 4. 테이블 목록

| 테이블명 | 그룹 | 설명 | 기존 문서 대비 보완 |
|---|---|---|---|
| users | User/Auth | GitHub OAuth 로그인 사용자 | `last_login_at`, `avatar_url`, `profile_url` 추가 `[추정]` |
| user_auth_tokens | User/Auth | GitHub OAuth 토큰 저장 | JWT는 DB 저장하지 않고 OAuth 토큰 중심으로 설계 |
| repositories | Repository Dataset | GitHub 레포지토리 기본 정보 | 검색/정렬을 위해 star/fork 최신값 일부 중복 저장 `[추정]` |
| repository_snapshots | Repository Dataset | 시점별 메타데이터 스냅샷 | 5대 추천 버킷 정렬을 위해 `commits_30d`, release 정보 추가 `[추정]` |
| repository_files | Repository Dataset | README 및 주요 파일 신호 | 원문 저장 최소화 원칙에 따라 excerpt/hash/storage URI 분리 |
| repository_summaries | Summary/Analysis | 1차 요약 결과 | 다국어 텍스트 JSONB, prompt/model 버전 추가 `[추정]` |
| repository_analyses | Summary/Analysis | 2차 분석 결과 | Analysis 상태/한계/모델 버전 추적 추가 |
| analysis_claims | Summary/Analysis | README Claim 추출 결과 | Claim별 evidence 상태 추가 `[추정]` |
| evidence_signals | Summary/Analysis | 구현 근거 신호 | claim 연결용 `claim_id` nullable 추가 `[추정]` |
| risk_signals | Summary/Analysis | Risk 후보 신호 | severity/check constraint 적용 |
| reports_documents | Trend/Report | 주간/월간 탐색 리포트 | 제목/본문 다국어 JSONB 적용 |
| bookmarks | Interest/Notification | 사용자 북마크 | `(user_id, repository_id)` unique 적용 |
| read_statuses | Interest/Notification | 레포지토리 읽음 상태 | `(user_id, repository_id)` unique 적용 |
| notifications | Interest/Notification | 사이트 내 알림 | MVP 알림 타입을 release/star 중심으로 제한 |
| free_posts | Community | 자유게시판 게시글 | soft delete/hidden status 컬럼 반영 |
| repository_posts | Community | 레포지토리별 토론 게시글 | `repository_id, created_at` 인덱스 필요 |
| comments | Community | 댓글 | 다형성 대상 구조이므로 `post_type`, `post_id` 사용 |
| reactions | Community | 반응 | 다형성 대상 구조와 중복 방지 unique 적용 |
| reports | Report/Admin | 신고/제보/분석 오류 제보 | 신고 대상 다형성 구조 적용 |
| admin_action_logs | Report/Admin | 관리자 조치 로그 | 감사 로그 목적의 append-only 성격 |
| collection_jobs | Batch/Operation | 배치 작업 상태 | Spring Batch Job 상태 조회용 |
| change_events | Batch/Operation | 레포지토리 변경 이벤트 | 알림/재분석 트리거용 |

---

## 5. 테이블별 물리 컬럼 정의

### 5.1 users

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| user_id | uuid | N | gen_random_uuid() | 사용자 PK |  |
| github_user_id | bigint | N |  | GitHub 사용자 ID | unique |
| github_login | varchar(100) | N |  | GitHub login | unique |
| display_name | varchar(100) | Y |  | 표시 이름 |  |
| avatar_url | text | Y |  | GitHub avatar URL | `[추정]` |
| profile_url | text | Y |  | GitHub profile URL | `[추정]` |
| role | varchar(20) | N | 'USER' | 사용자 역할 | check |
| status | varchar(20) | N | 'ACTIVE' | 사용자 상태 | check |
| last_login_at | timestamptz | Y |  | 마지막 로그인 시각 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 | application update |

### 5.2 user_auth_tokens

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| token_id | uuid | N | gen_random_uuid() | 토큰 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| provider | varchar(30) | N | 'GITHUB' | 인증 제공자 | check |
| token_type | varchar(30) | N |  | 토큰 유형 | access/refresh |
| encrypted_token | text | N |  | 암호화 토큰 | OAuth 토큰 저장 |
| scopes | text | Y |  | OAuth scope |  |
| expires_at | timestamptz | Y |  | 만료 시각 |  |
| revoked_at | timestamptz | Y |  | 폐기 시각 | 탈퇴/연동 해제 시 설정 |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.3 repositories

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| repository_id | uuid | N | gen_random_uuid() | 레포지토리 PK |  |
| github_repo_id | bigint | N |  | GitHub repository ID | unique |
| full_name | varchar(255) | N |  | owner/repo | unique |
| owner_name | varchar(120) | N |  | GitHub owner |  |
| repo_name | varchar(120) | N |  | GitHub repo name |  |
| github_url | text | N |  | GitHub URL |  |
| description | text | Y |  | GitHub description |  |
| primary_language | varchar(80) | Y |  | 주 언어 | index |
| topics | jsonb | N | '[]'::jsonb | GitHub topics | GIN index |
| license_name | varchar(120) | Y |  | 라이선스명 | `[추정]` |
| homepage_url | text | Y |  | 홈페이지 URL | `[추정]` |
| default_branch | varchar(120) | Y |  | 기본 브랜치 | `[추정]` |
| is_archived | boolean | N | false | archived 여부 |  |
| is_fork | boolean | N | false | fork 여부 |  |
| visibility_status | varchar(20) | N | 'VISIBLE' | 서비스 노출 상태 | check |
| stars_total | integer | N | 0 | 최신 star 수 캐시 | 목록 정렬용 `[추정]` |
| forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |
| stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |
| open_issues_count | integer | N | 0 | 최신 open issue 수 캐시 | `[추정]` |
| watchers_count | integer | N | 0 | 최신 watcher 수 캐시 | `[추정]` |
| run_reports_count | integer | N | 0 | 실행 보고 횟수 캐시 | `[추정]` |
| pushed_at | timestamptz | Y |  | GitHub pushed_at |  |
| github_created_at | timestamptz | Y |  | GitHub 생성 시각 |  |
| github_updated_at | timestamptz | Y |  | GitHub updated_at | stale 판단 |
| first_seen_at | timestamptz | N | now() | 서비스 최초 수집 시각 |  |
| last_collected_at | timestamptz | Y |  | 마지막 수집 시각 |  |
| hidden_at | timestamptz | Y |  | 숨김 처리 시각 |  |
| hidden_reason | text | Y |  | 숨김 사유 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.4 repository_snapshots

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| snapshot_id | uuid | N | gen_random_uuid() | 스냅샷 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| collection_job_id | uuid | Y |  | 수집 작업 FK | collection_jobs |
| stars | integer | N | 0 | star 수 |  |
| forks | integer | N | 0 | fork 수 |  |
| open_issues | integer | N | 0 | open issue 수 |  |
| watchers | integer | N | 0 | watcher 수 |  |
| commits_30d | integer | Y |  | 최근 30일 commit 수 | `[추정]` |
| releases_count | integer | Y |  | release 수 | `[추정]` |
| latest_release_tag | varchar(255) | Y |  | 최신 release tag | `[추정]` |
| latest_release_published_at | timestamptz | Y |  | 최신 release 시각 | F12 알림 후보 |
| pushed_at | timestamptz | Y |  | GitHub pushed_at |  |
| github_updated_at | timestamptz | Y |  | GitHub updated_at |  |
| captured_at | timestamptz | N | now() | 수집 시각 | index |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.5 repository_files

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| file_id | uuid | N | gen_random_uuid() | 파일 신호 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | Y |  | 스냅샷 FK | repository_snapshots |
| path | text | N |  | 파일 경로 |  |
| file_role | varchar(30) | N | 'OTHER' | README/CONFIG/SKILL 등 역할 | check |
| file_type | varchar(80) | Y |  | 확장자 또는 유형 |  |
| content_hash | varchar(128) | Y |  | 파일 내용 hash | 원문 중복 방지 |
| byte_size | integer | Y |  | 파일 크기 |  |
| content_excerpt | text | Y |  | 분석용 짧은 발췌 | 대용량 원문 저장 지양 |
| raw_storage_uri | text | Y |  | 원문 외부 저장 위치 | `[확인 필요]` |
| collected_at | timestamptz | N | now() | 수집 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.6 repository_summaries

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| summary_id | uuid | N | gen_random_uuid() | 요약 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | N |  | 스냅샷 FK | repository_snapshots |
| status | varchar(40) | N |  | 요약 상태 | check |
| one_line_summary | jsonb | Y |  | 한 줄 요약 | 다국어 JSONB |
| readme_summary | jsonb | Y |  | README 요약 | 다국어 JSONB |
| project_purpose | jsonb | Y |  | 프로젝트 목적 | 다국어 JSONB |
| target_users | jsonb | N | '[]'::jsonb | 대상 사용자 | JSONB |
| possible_agent_relevance | jsonb | Y |  | AgentHub 연관성 힌트 | level/reason |
| followup_hints | jsonb | Y |  | 후속 탐색 힌트 | files/directories/questions |
| summary_limitations | jsonb | Y |  | 요약 한계 |  |
| model_name | varchar(120) | Y |  | 사용 모델 | `[추정]` |
| prompt_version | varchar(80) | Y |  | 프롬프트 버전 | `[추정]` |
| generated_at | timestamptz | Y |  | 요약 생성 시각 |  |
| error_message | text | Y |  | 실패 사유 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.7 repository_analyses

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| analysis_id | uuid | N | gen_random_uuid() | 분석 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | N |  | 스냅샷 FK | repository_snapshots |
| status | varchar(40) | N | 'not_requested' | 분석 상태 | check |
| agent_type | varchar(30) | N | 'Unknown' | 대표 Agent 유형 | check |
| classification_confidence | numeric(4,3) | Y |  | 분류 신뢰도 | 0~1 |
| tech_stack_summary | jsonb | Y |  | 기술 스택 요약 | JSONB |
| follow_up_guide | jsonb | Y |  | 팔로우업 가이드 | 다국어 JSONB |
| analysis_limitations | jsonb | Y |  | 분석 한계 | `[추정]` |
| model_name | varchar(120) | Y |  | 사용 모델 | `[추정]` |
| prompt_version | varchar(80) | Y |  | 프롬프트 버전 | `[추정]` |
| analysis_started_at | timestamptz | Y |  | 분석 시작 시각 |  |
| analysis_completed_at | timestamptz | Y |  | 분석 완료 시각 |  |
| error_message | text | Y |  | 실패 사유 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.8 analysis_claims

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| claim_id | uuid | N | gen_random_uuid() | Claim PK |  |
| analysis_id | uuid | N |  | 분석 FK | repository_analyses |
| claim_text | text | N |  | README Claim 원문 또는 요약 |  |
| claim_source_path | text | Y |  | Claim 출처 파일 | `[추정]` |
| evidence_status | varchar(30) | N | 'unknown' | 근거 대조 상태 | check |
| confidence | numeric(4,3) | Y |  | 신뢰도 | 0~1 |
| position | integer | Y |  | 표시 순서 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.9 evidence_signals

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| evidence_id | uuid | N | gen_random_uuid() | Evidence PK |  |
| analysis_id | uuid | N |  | 분석 FK | repository_analyses |
| claim_id | uuid | Y |  | Claim FK | analysis_claims |
| signal_type | varchar(80) | N |  | 신호 유형 | MCP/SKILL/EVAL 등 `[추정]` |
| path | text | Y |  | 근거 파일 경로 |  |
| summary | jsonb | Y |  | 근거 요약 | 다국어 가능 |
| confidence | numeric(4,3) | Y |  | 신뢰도 | 0~1 |
| metadata | jsonb | Y |  | 추가 정적 신호 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.10 risk_signals

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| risk_id | uuid | N | gen_random_uuid() | Risk PK |  |
| analysis_id | uuid | N |  | 분석 FK | repository_analyses |
| risk_type | varchar(80) | N |  | Risk 유형 | deprecated/maintenance 등 |
| summary | jsonb | Y |  | Risk 요약 | 다국어 가능 |
| severity | varchar(20) | N | 'Suggestion' | 심각도 | check |
| evidence_path | text | Y |  | 근거 파일 경로 | `[추정]` |
| confidence | numeric(4,3) | Y |  | 신뢰도 | 0~1 |
| metadata | jsonb | Y |  | 추가 정보 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.11 reports_documents

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| report_doc_id | uuid | N | gen_random_uuid() | 리포트 PK |  |
| period_type | varchar(20) | N |  | 주간/월간 | check |
| period_start | date | N |  | 기간 시작일 |  |
| period_end | date | N |  | 기간 종료일 |  |
| title | jsonb | N |  | 리포트 제목 | 다국어 JSONB |
| body | jsonb | N |  | 리포트 본문 | 다국어 JSONB |
| status | varchar(20) | N | 'DRAFT' | 리포트 상태 | check |
| generated_at | timestamptz | Y |  | 자동 생성 시각 |  |
| published_at | timestamptz | Y |  | 발행 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.12 bookmarks

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| bookmark_id | uuid | N | gen_random_uuid() | 북마크 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| created_at | timestamptz | N | now() | 생성 시각 | unique(user_id, repository_id) |

### 5.13 read_statuses

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| read_status_id | uuid | N | gen_random_uuid() | 읽음 상태 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| status | varchar(20) | N | 'READ' | 읽음 상태 | check |
| read_at | timestamptz | Y |  | 읽은 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 | unique(user_id, repository_id) |

### 5.14 notifications

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| notification_id | uuid | N | gen_random_uuid() | 알림 PK |  |
| user_id | uuid | N |  | 수신 사용자 FK | users |
| repository_id | uuid | Y |  | 관련 레포지토리 FK | repositories |
| type | varchar(40) | N |  | 알림 유형 | check |
| title | jsonb | N |  | 알림 제목 | 다국어 JSONB |
| body | jsonb | Y |  | 알림 본문 | 다국어 JSONB |
| target_url | text | Y |  | 이동 URL | `[추정]` |
| is_read | boolean | N | false | 읽음 여부 |  |
| read_at | timestamptz | Y |  | 읽은 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.15 free_posts

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| post_id | uuid | N | gen_random_uuid() | 자유게시글 PK |  |
| user_id | uuid | Y |  | 작성자 FK | 탈퇴 후 null 가능 |
| title | varchar(300) | N |  | 제목 |  |
| body | text | N |  | 본문 |  |
| status | varchar(20) | N | 'PUBLISHED' | 게시글 상태 | check |
| view_count | integer | N | 0 | 조회수 | `[추정]` |
| hidden_at | timestamptz | Y |  | 숨김 시각 |  |
| deleted_at | timestamptz | Y |  | 삭제 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.16 repository_posts

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| post_id | uuid | N | gen_random_uuid() | 레포 토론글 PK |  |
| user_id | uuid | Y |  | 작성자 FK | 탈퇴 후 null 가능 |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| title | varchar(300) | N |  | 제목 |  |
| body | text | N |  | 본문 |  |
| status | varchar(20) | N | 'PUBLISHED' | 게시글 상태 | check |
| view_count | integer | N | 0 | 조회수 | `[추정]` |
| hidden_at | timestamptz | Y |  | 숨김 시각 |  |
| deleted_at | timestamptz | Y |  | 삭제 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.17 comments

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| comment_id | uuid | N | gen_random_uuid() | 댓글 PK |  |
| user_id | uuid | Y |  | 작성자 FK | 탈퇴 후 null 가능 |
| post_type | varchar(20) | N |  | 게시글 유형 | FREE/REPOSITORY |
| post_id | uuid | N |  | 게시글 ID | 다형성 참조 |
| parent_comment_id | uuid | Y |  | 부모 댓글 | 대댓글 `[추정]` |
| body | text | N |  | 댓글 본문 |  |
| status | varchar(20) | N | 'PUBLISHED' | 댓글 상태 | check |
| hidden_at | timestamptz | Y |  | 숨김 시각 |  |
| deleted_at | timestamptz | Y |  | 삭제 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.18 reactions

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| reaction_id | uuid | N | gen_random_uuid() | 반응 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| target_type | varchar(30) | N |  | 대상 유형 | check |
| target_id | uuid | N |  | 대상 ID | 다형성 참조 |
| reaction_type | varchar(30) | N |  | 반응 유형 | check |
| created_at | timestamptz | N | now() | 생성 시각 | unique(user_id, target_type, target_id, reaction_type) |

### 5.19 reports

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| report_id | uuid | N | gen_random_uuid() | 신고/제보 PK |  |
| reporter_id | uuid | Y |  | 신고자 FK | 탈퇴 후 null 가능 |
| target_type | varchar(40) | N |  | 대상 유형 | check |
| target_id | uuid | Y |  | 대상 ID | 레포 제보 등은 null 가능 `[추정]` |
| reason_type | varchar(40) | N |  | 사유 유형 | check |
| description | text | Y |  | 상세 내용 |  |
| status | varchar(20) | N | 'PENDING' | 처리 상태 | check |
| handled_by | uuid | Y |  | 처리 관리자 FK | users |
| handled_at | timestamptz | Y |  | 처리 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.20 admin_action_logs

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| log_id | uuid | N | gen_random_uuid() | 로그 PK |  |
| admin_id | uuid | Y |  | 관리자 FK | users |
| report_id | uuid | Y |  | 관련 신고 FK | reports |
| action_type | varchar(40) | N |  | 조치 유형 | check |
| target_type | varchar(40) | N |  | 조치 대상 유형 |  |
| target_id | uuid | Y |  | 조치 대상 ID |  |
| reason | text | Y |  | 조치 사유 |  |
| metadata | jsonb | Y |  | 추가 정보 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 | append-only |

### 5.21 collection_jobs

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| job_id | uuid | N | gen_random_uuid() | 배치 작업 PK |  |
| job_type | varchar(50) | N |  | 작업 유형 | check |
| status | varchar(30) | N | 'QUEUED' | 작업 상태 | check |
| trigger_type | varchar(30) | N | 'SCHEDULED' | 실행 트리거 | scheduled/manual/retry |
| started_at | timestamptz | Y |  | 시작 시각 |  |
| ended_at | timestamptz | Y |  | 종료 시각 |  |
| total_count | integer | N | 0 | 전체 처리 수 | `[추정]` |
| success_count | integer | N | 0 | 성공 수 | `[추정]` |
| failed_count | integer | N | 0 | 실패 수 | `[추정]` |
| error_message | text | Y |  | 실패 메시지 |  |
| metadata | jsonb | Y |  | 추가 실행 정보 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.22 change_events

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| event_id | uuid | N | gen_random_uuid() | 변경 이벤트 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | Y |  | 관련 스냅샷 FK | repository_snapshots |
| collection_job_id | uuid | Y |  | 생성 배치 FK | collection_jobs |
| event_type | varchar(50) | N |  | 이벤트 유형 | check |
| before_value | jsonb | Y |  | 변경 전 값 |  |
| after_value | jsonb | Y |  | 변경 후 값 |  |
| detected_at | timestamptz | N | now() | 감지 시각 |  |
| processed_at | timestamptz | Y |  | 알림/재분석 처리 시각 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |

---

## 6. Enum / Check Constraint 정책

### 6.1 권장 방식

MVP에서는 **PostgreSQL enum 타입보다 check constraint를 우선 권장**한다.

이유는 다음과 같다.

1. MVP 단계에서 상태값이 자주 바뀔 가능성이 높다.
2. PostgreSQL enum은 값 추가는 가능하지만 삭제/이름 변경이 번거롭다.
3. check constraint는 Flyway migration으로 변경 이력을 관리하기 쉽다.
4. Java/Spring 애플리케이션 enum과 DB check constraint를 함께 두면 도메인 규칙을 이중 방어할 수 있다.

단, 운영 안정화 이후 상태값 변경 가능성이 낮은 항목은 PostgreSQL enum 전환을 검토할 수 있다.

### 6.2 상태값 후보

| 구분 | 값 | 적용 테이블/컬럼 |
|---|---|---|
| user_role | GUEST, USER, ADMIN | users.role |
| user_status | ACTIVE, WITHDRAWN, SUSPENDED | users.status |
| auth_provider | GITHUB | user_auth_tokens.provider |
| token_type | ACCESS, REFRESH | user_auth_tokens.token_type |
| repository_visibility_status | VISIBLE, HIDDEN, EXCLUDED | repositories.visibility_status |
| summary_status | completed, insufficient_context, failed | repository_summaries.status |
| analysis_status | not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed | repository_analyses.status |
| agent_type | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | repository_analyses.agent_type |
| evidence_status | supported, partially_supported, unsupported, unknown | analysis_claims.evidence_status |
| risk_severity | Critical, Major, Minor, Suggestion | risk_signals.severity |
| report_document_status | DRAFT, PUBLISHED, ARCHIVED, HIDDEN | reports_documents.status |
| period_type | WEEKLY, MONTHLY | reports_documents.period_type |
| post_status | PUBLISHED, HIDDEN, DELETED | free_posts.status, repository_posts.status, comments.status |
| post_type | FREE, REPOSITORY | comments.post_type |
| notification_type | RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM | notifications.type |
| reaction_target_type | FREE_POST, REPOSITORY_POST, COMMENT | reactions.target_type |
| reaction_type | LIKE, HELPFUL, TRIED, INSIGHTFUL | reactions.reaction_type |
| report_target_type | FREE_POST, REPOSITORY_POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | reports.target_type |
| report_status | PENDING, REVIEWING, RESOLVED, REJECTED | reports.status |
| job_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | collection_jobs.status |
| job_type | COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS | collection_jobs.job_type |
| change_event_type | NEW_REPOSITORY, RELEASE_CREATED, STAR_SPIKE, METADATA_CHANGED, PUSHED, REANALYSIS_NEEDED | change_events.event_type |

---

## 7. Index 설계

| 인덱스명 | 테이블 | 컬럼 | 목적 | 비고 |
|---|---|---|---|---|
| uq_repositories_github_repo_id | repositories | github_repo_id | GitHub repo ID unique 조회 | unique |
| uq_repositories_full_name | repositories | full_name | full_name unique 조회 | unique |
| idx_repositories_language_visible | repositories | primary_language, visibility_status | 언어 필터 + 노출 상태 |  |
| idx_repositories_topics_gin | repositories | topics | topic 필터 | GIN |
| idx_repositories_search_trgm | repositories | full_name, description | 레포지토리 검색 | pg_trgm `[추정]` |
| idx_repositories_first_seen | repositories | first_seen_at DESC | 새로 발견된 레포지토리 |  |
| idx_repositories_stars | repositories | stars_total DESC | 검증된 인기 |  |
| idx_repositories_pushed | repositories | pushed_at DESC | 활발한 개발 |  |
| idx_snapshots_repo_captured | repository_snapshots | repository_id, captured_at DESC | 최신 snapshot 조회 |  |
| idx_snapshots_stars_captured | repository_snapshots | captured_at DESC, stars DESC | 트렌드 후보 정렬 | `[추정]` |
| idx_summaries_repo_generated | repository_summaries | repository_id, generated_at DESC | 최신 summary 조회 |  |
| idx_summaries_completed | repository_summaries | repository_id, generated_at DESC | completed summary 우선 조회 | partial index |
| idx_analyses_repo_completed | repository_analyses | repository_id, analysis_completed_at DESC | 최신 analysis 조회 |  |
| idx_analyses_status | repository_analyses | status, created_at | 분석 큐/상태 조회 |  |
| idx_claims_analysis | analysis_claims | analysis_id, position | 분석 Claim 표시 |  |
| idx_evidence_analysis | evidence_signals | analysis_id | Evidence 조회 |  |
| idx_risk_analysis | risk_signals | analysis_id, severity | Risk 조회 |  |
| idx_reports_documents_period | reports_documents | period_type, period_start DESC | 주간/월간 리포트 조회 |  |
| idx_bookmarks_user_created | bookmarks | user_id, created_at DESC | 북마크 목록 조회 |  |
| idx_read_statuses_user | read_statuses | user_id, updated_at DESC | 읽음 상태 목록 조회 |  |
| idx_notifications_user_created | notifications | user_id, created_at DESC | 알림 목록 조회 |  |
| idx_notifications_user_unread | notifications | user_id, created_at DESC | 미확인 알림 조회 | partial index |
| idx_free_posts_status_created | free_posts | status, created_at DESC | 자유게시판 목록 조회 |  |
| idx_repository_posts_repo_created | repository_posts | repository_id, status, created_at DESC | 레포지토리 토론 조회 |  |
| idx_comments_post | comments | post_type, post_id, created_at | 댓글 목록 조회 |  |
| idx_reactions_target | reactions | target_type, target_id | 반응 집계 |  |
| idx_reports_status_created | reports | status, created_at DESC | 신고 대기 목록 조회 |  |
| idx_admin_logs_target | admin_action_logs | target_type, target_id, created_at DESC | 관리자 조치 이력 조회 |  |
| idx_collection_jobs_status | collection_jobs | status, started_at DESC | 배치 작업 상태 조회 |  |
| idx_change_events_repo_detected | change_events | repository_id, detected_at DESC | 레포지토리 변경 이력 |  |
| idx_change_events_unprocessed | change_events | event_type, detected_at | 미처리 이벤트 조회 | partial index |

---

## 8. Unique 제약

| 제약명 | 테이블 | 컬럼 | 목적 |
|---|---|---|---|
| uq_users_github_user_id | users | github_user_id | GitHub 사용자 중복 가입 방지 |
| uq_users_github_login | users | github_login | 로그인 식별자 중복 방지 |
| uq_repositories_github_repo_id | repositories | github_repo_id | GitHub repo ID 중복 방지 |
| uq_repositories_full_name | repositories | full_name | owner/repo 중복 방지 |
| uq_bookmarks_user_repository | bookmarks | user_id, repository_id | 동일 레포 중복 북마크 방지 |
| uq_read_statuses_user_repository | read_statuses | user_id, repository_id | 사용자별 레포 읽음 상태 단일화 |
| uq_reactions_user_target_type_id_type | reactions | user_id, target_type, target_id, reaction_type | 동일 대상 동일 반응 중복 방지 |
| uq_repository_summaries_repo_snapshot | repository_summaries | repository_id, snapshot_id | 스냅샷별 요약 1개 원칙 |
| uq_repository_analyses_repo_snapshot | repository_analyses | repository_id, snapshot_id | 스냅샷별 분석 1개 원칙 |
| uq_reports_documents_period | reports_documents | period_type, period_start, period_end | 같은 기간 리포트 중복 방지 |

---

## 9. JSONB 필드 정책

| 필드 | 테이블 | JSONB 사용 여부 | 이유 | 예시 |
|---|---|---|---|---|
| topics | repositories | 사용 | GitHub topics 배열 필터링 | `["agent", "mcp"]` |
| target_users | repository_summaries | 사용 | 배열 구조가 자연스러움 | `["AI developers"]` |
| possible_agent_relevance | repository_summaries | 사용 | level/reason 구조 | `{ "level": "high", "reason": "..." }` |
| followup_hints | repository_summaries | 사용 | files/directories/questions 구조 | `{ "files": [], "questions": [] }` |
| summary_limitations | repository_summaries | 사용 | 한계 사유를 구조화. `missing_inputs`, `truncated_inputs`, `notes` 구분 객체 | `{ "missing_inputs": ["README"], "truncated_inputs": [], "notes": ["README 기준"] }` |
| tech_stack_summary | repository_analyses | 사용 | framework/db/queue 등 가변 구조 | `{ "frameworks": ["LangGraph"] }` |
| follow_up_guide | repository_analyses | 사용 | 다국어 및 단계형 가이드 | `{ "ko": "...", "en": "..." }` |
| analysis_limitations | repository_analyses | 사용 | 근거 부족/불확실성 기록 | `{ "insufficient_files": true }` |
| 다국어 텍스트 | summaries(follow_up_guide)/reports/notifications | 사용 | `{ "ko": "...", "en": "..." }` 동시 제공. Summary의 one_line_summary/readme_summary/project_purpose는 한국어 단일 문자열로 저장함(JSONB 아님) | 언어 정책 참고 |
| before_value/after_value | change_events | 사용 | 변경 전후 값을 유연하게 저장 | `{ "stars": 100 }` |
| metadata | 여러 테이블 | 제한적 사용 | 운영 보조 정보 저장 | 스키마 고정 전 임시 확장 |

JSONB 사용 시 주의사항은 다음과 같다.

- 검색/정렬 핵심 필드는 JSONB 내부에만 두지 않는다.
- `primary_language`, `stars_total`, `pushed_at`, `status`처럼 자주 조회되는 필드는 일반 컬럼으로 분리한다.
- JSONB 필드는 응답 구조 유연성이 필요한 결과 데이터와 다국어 텍스트에 우선 적용한다.

---

## 10. 데이터 보관 및 삭제 정책

### 10.1 사용자 탈퇴

- `users.status = 'WITHDRAWN'`으로 변경한다.
- `display_name`, `avatar_url`, `profile_url` 등 식별성 표시 정보는 비식별화한다. `[추정]`
- 작성한 게시글/댓글은 서비스 정책에 따라 유지하되 작성자 참조를 null 처리하거나 비식별 표시한다. `[확인 필요]`

### 10.2 OAuth Token 삭제

- 탈퇴 또는 GitHub 연동 해제 시 `user_auth_tokens.revoked_at`을 설정한다.
- 보안 요구가 강하면 `encrypted_token` 값을 즉시 null 또는 폐기 문자열로 대체한다. `[확인 필요]`
- JWT 세션 토큰은 DB에 저장하지 않는 방향을 기본 후보로 둔다.

### 10.3 커뮤니티 콘텐츠 비식별화

- 게시글/댓글은 `status = 'DELETED'`로 soft delete한다.
- 본문은 `deleted_by_user` 또는 `deleted_by_admin` 같은 대체 문구로 치환할 수 있다. `[확인 필요]`
- 신고/관리자 감사 로그는 운영상 보관하되 개인정보 노출을 최소화한다.

### 10.4 Repository Metadata 보관

- GitHub 공개 레포지토리 메타데이터는 서비스 탐색 데이터셋으로 보관한다.
- 삭제/비공개 전환/부적합 판정 레포지토리는 `visibility_status = 'EXCLUDED'` 또는 `HIDDEN`으로 관리한다.

### 10.5 README/File Snapshot 최소 보관

- 전체 원문 저장은 최소화한다.
- 파일 경로, 역할, hash, 짧은 excerpt를 우선 저장한다.
- 대용량 원문은 Object Storage 사용 여부를 별도 결정한다. `[확인 필요]`

### 10.6 분석 결과 이력 보관

- `repository_summaries(repository_id, snapshot_id)`와 `repository_analyses(repository_id, snapshot_id)`를 유지하여 스냅샷 기준 분석 이력을 보관한다.
- 최신 상세 화면은 최신 completed 결과를 우선 표시하되, GitHub `updated_at`이 분석 완료 이후라면 `reanalysis_needed` 경고를 표시한다.

### 10.7 Batch log 보관 기간

- `collection_jobs`, `change_events` 보관 기간은 `[확인 필요]`이다.
- MVP 후보: 최근 90일 상세 보관, 이후 월 단위 집계 또는 archive. `[추정]`

---

## 11. Migration 전략

### 11.1 후보

| 도구 | 장점 | 단점 |
|---|---|---|
| Flyway | 단순함, SQL 기반, Spring Boot 연동 쉬움, MVP에 적합 | 복잡한 diff/rollback 자동화는 제한적 |
| Liquibase | 변경 추적 기능 강함, XML/YAML/JSON/SQL 지원, rollback 관리 유리 | 초기 설정과 문법 부담이 큼 |

### 11.2 MVP 권장안

MVP에서는 **Flyway**를 권장한다.

이유는 다음과 같다.

1. 현재 산출물은 PostgreSQL DDL 초안 중심이다.
2. 복잡한 DB 형상 관리보다 빠른 구현 가능성이 중요하다.
3. Spring Boot에서 `db/migration/V1__init_schema.sql` 형태로 적용하기 쉽다.
4. check constraint, index, extension 추가를 SQL로 명확하게 관리할 수 있다.

단, 운영 이후 다수 환경에서 rollback 및 변경 영향 분석이 중요해지면 Liquibase 전환 또는 병행 검토가 가능하다. `[확인 필요]`

---

## 12. 후속 확인 필요 사항

1. 최종 DB 확정
   - PostgreSQL을 최종 채택할지 결정 필요
2. JPA/MyBatis 선택
   - 단순 CRUD 중심이면 JPA, 복잡한 검색/집계 쿼리 중심이면 MyBatis 또는 혼합 전략 검토
3. 원문 파일 저장 위치
   - DB 저장, Object Storage 저장, 저장하지 않고 hash/excerpt만 저장 중 결정 필요
4. Object Storage 사용 여부
   - README, repomix/gitingest 결과, 분석 입력 원문 저장 시 필요 가능
5. 검색 인덱스 방식
   - PostgreSQL GIN/pg_trgm으로 MVP 처리할지, OpenSearch/Meilisearch 등을 도입할지 결정 필요
6. backup/retention 정책
   - 사용자 데이터, 커뮤니티 데이터, 배치 로그, 분석 이력별 보관 기간 결정 필요
7. OAuth 토큰 저장 범위
   - GitHub API 수집이 서버 공용 토큰으로 충분한지, 사용자 OAuth 토큰 저장이 필요한지 결정 필요
8. 다형성 참조 무결성
   - `comments`, `reactions`, `reports`의 `target_type + target_id` 구조를 유지할지, 대상별 테이블을 분리할지 결정 필요
9. Summary/Analysis 재생성 정책
   - 동일 snapshot 재생성 허용 여부, prompt_version 변경 시 이력 관리 방식 결정 필요
10. 알림 생성 정책
    - Star 급증 기준, 새 Release 기준, 중복 알림 방지 방식 결정 필요
