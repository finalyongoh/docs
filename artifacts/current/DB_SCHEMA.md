# AgentHub DB 물리 스키마 정의서

本 문서는 AgentHub 시스템의 실제 데이터베이스 구조([agenthub-backend](file:///Users/wolyong/workspace/AgentHub/agenthub-backend)의 JPA Entity와 Mapping 기준)를 명세하는 물리 스키마 정의서이다. PostgreSQL 환경을 기반으로 모델링되었다.

---

## 1. 설계 원칙

1. **테이블 구조 단순화**: N개의 스냅샷 이력을 일일이 축적하고 정규화하는 복잡한 연관 구조 대신, 최종 스냅샷 정보를 메인 테이블 및 1:1 매핑 테이블에 최신 갱신(Update)하는 구조를 취한다.
2. **반정형 데이터의 JSONB 통합**: AI 심화 분석 상세 결과(Claims 대조 및 위험 요소 진단 정보)는 스키마 DDL 수정에 구애받지 않도록 `repository_analyses` 테이블의 `result_json` (JSONB) 단일 필드에 통합 보관한다.
3. **용량 및 IO 오버헤드 감소**: 수집 대상의 전체 파일 구조는 개별 Row로 인서트하지 않고, `repository_file_trees` 테이블의 `tree_json` (TEXT) 단일 필드에 전체 구조를 파싱해 담아둔다.

---

## 2. 테이블 목록

| 번호 | 테이블명 | 설명 | 주요 PK/FK 관계 |
|---|---|---|---|
| **1** | **users** | GitHub 소셜 로그인 사용자 정보 | PK: `id` |
| **2** | **repositories** | GitHub 레포지토리 정보 및 1차 요약 메타데이터 | PK: `id` |
| **3** | **repository_readmes** | 수집한 레포지토리의 README 원본 텍스트 | PK: `id`, FK: `repository_id` (1:1) |
| **4** | **repository_file_trees** | 수집한 레포지토리의 전체 파일 구조 트리 | PK: `id`, FK: `repository_id` (1:1) |
| **5** | **repository_analyses** | 2차 심화 구조 분석 결과 (JSONB 데이터 적재) | PK: `analysis_id`, FK: `repository_id` |
| **6** | **repository_bookmarks** | 사용자의 관심 레포지토리 북마크 정보 | PK: `id`, FK: `user_id`, `repository_id` |
| **7** | **repository_notifications** | 관심 레포지토리 변경 감지 사이트 내 알림 | PK: `id`, FK: `user_id`, `repository_id` |
| **8** | **repository_discussions** | 레포지토리 상세 페이지 내 토론방 게시글 | PK: `id`, FK: `repository_id`, `user_id` |
| **9** | **posts** | 커뮤니티 자유게시판 게시글 | PK: `id`, FK: `user_id` |
| **10** | **batch_sync_logs** | Spring Batch 수집 및 동기화 작업 이력 로그 | PK: `id` |
| **11** | **repository_change_logs**| 수집 배치 시점의 파일 및 속성 변경 이력 | PK: `id`, FK: `repository_id` |

---

## 3. 테이블별 상세 물리 정의

### 3.1 users (사용자)
* **설명**: GitHub OAuth 로그인 사용자 계정 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 사용자 PK |
| github_id | varchar(100) | N | | GitHub 사용자 고유 식별 ID (Unique) |
| github_login | varchar(100) | N | | GitHub 사용자 아이디 (Unique) |
| display_name | varchar(150) | Y | | 사용자 프로필 표시 이름 |
| role | varchar(50) | N | 'USER' | 사용자 권한 등급 (USER, ADMIN) |
| status | varchar(50) | N | 'ACTIVE' | 계정 상태 (ACTIVE, SUSPENDED 등) |
| created_at | timestamp | N | now() | 생성 시각 |
| updated_at | timestamp | N | now() | 최종 수정 시각 |

### 3.2 repositories (레포지토리 및 1차 요약 정보)
* **설명**: GitHub에서 탐색/수집된 오픈소스 프로젝트 테이블이며, 1차 요약 메타데이터를 직접 내포함.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 레포지토리 PK |
| github_id | bigint | N | | GitHub Repository ID (Unique) |
| full_name | varchar(300) | N | | 레포지토리 풀네임 (Unique) |
| owner | varchar(150) | N | | 소유자 / 조직명 |
| name | varchar(150) | N | | 레포지토리명 |
| description | text | Y | | GitHub 기본 설명글 |
| html_url | varchar(500) | Y | | GitHub 웹 링크 |
| clone_url | varchar(500) | Y | | GitHub clone 주소 |
| homepage | varchar(500) | Y | | 웹사이트 홈 주소 |
| default_branch | varchar(100) | Y | | 디폴트 브랜치명 |
| language | varchar(100) | Y | | 대표 개발 언어 |
| topics | text | Y | | 토픽 리스트 (쉼표 구분) |
| stars | integer | N | 0 | Star 수 |
| forks | integer | N | 0 | Fork 수 |
| watchers | integer | N | 0 | Watcher 수 |
| open_issues | integer | N | 0 | 오픈 이슈 수 |
| license | varchar(200) | Y | | 라이선스 유형 |
| pushed_at | timestamp | Y | | 최종 Commit Push 시각 |
| github_created_at | timestamp | Y | | GitHub 생성 시각 |
| github_updated_at | timestamp | Y | | GitHub 수정 시각 |
| archived | boolean | N | false | 아카이브 여부 |
| fork | boolean | N | false | Fork 여부 |
| agent_score | integer | N | 0 | AgentEngineering 가중치 점수 |
| is_agent_related | boolean | N | false | AgentEngineering 관련 프로젝트 판정 여부 |
| agent_category | varchar(50) | Y | | Agent 분류 유형 (MCP, Skill, Eval 등) |
| readme_summary | varchar(500) | Y | | 1차 README 한 줄 요약 본문 |
| last_fetched_at | timestamp | Y | | 동기화 갱신 시각 |
| created_at | timestamp | N | now() | 생성 시각 |
| updated_at | timestamp | N | now() | 수정 시각 |

### 3.3 repository_readmes (README 텍스트 원본)
* **설명**: `repositories` 와 1:1 관계를 맺고 README의 텍스트 원문을 보관하는 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 리드미 PK |
| repository_id | uuid | N | | 대상 레포지토리 FK (Unique) |
| path | varchar(200) | N | | 파일 경로 (예: README.md) |
| sha | varchar(100) | Y | | GitHub 커밋 해시값 |
| content | text | Y | | README 마크다운 원문 |
| content_length | integer | N | 0 | 글자수 길이 |
| is_truncated | boolean | N | false | 축소 여부 (길이 초과 시) |
| fetched_at | timestamp | N | | 수집 시각 |
| created_at | timestamp | N | now() | 생성 시각 |
| updated_at | timestamp | N | now() | 수정 시각 |

### 3.4 repository_file_trees (정적 파일 구조 정보)
* **설명**: `repositories` 와 1:1 관계를 맺고 수집된 전체 디렉터리 구조를 JSON 문자열로 저장하는 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 파일트리 PK |
| repository_id | uuid | N | | 대상 레포지토리 FK (Unique) |
| tree_json | text | N | | 소스코드 트리 데이터 (JSON 포맷 텍스트) |
| path_count | integer | N | 0 | 감지된 총 파일/폴더 경로 수 |
| fetched_at | timestamp | N | | 수집 시각 |
| created_at | timestamp | N | now() | 생성 시각 |
| updated_at | timestamp | N | now() | 수정 시각 |

### 3.5 repository_analyses (2차 AI 심화 구조 분석 결과)
* **설명**: 2차 비동기 심화 분석 에이전트의 구조화 findings 데이터를 보관하는 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| analysis_id | uuid | N | | 분석 PK |
| repository_id | uuid | N | | 대상 레포지토리 FK |
| snapshot_id | uuid | N | | 대상 스냅샷 ID |
| status | varchar(50) | N | | 분석 수행 상태 (queued, running, completed, failed 등) |
| result_json | jsonb | Y | | Claims 대조 증거, 위험 신호 등을 담은 JSONB 필드 |
| error_message | text | Y | | 예외 발생 시 에러 로깅 텍스트 |
| created_at | timestamp | N | now() | 생성 시각 |
| updated_at | timestamp | N | now() | 수정 시각 |

### 3.6 repository_bookmarks (관심 북마크)
* **설명**: 사용자가 등록한 관심 레포지토리 매핑 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 북마크 PK |
| user_id | uuid | N | | 사용자 FK |
| repository_id | uuid | N | | 대상 레포지토리 FK |
| created_at | timestamp | N | now() | 생성 시각 |

### 3.7 repository_notifications (변경 알림)
* **설명**: 북마크한 레포지토리의 업데이트 정보를 로그인 사용자에게 발송하는 웹 알림창 보관함.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 알림 PK |
| user_id | uuid | N | | 수신 사용자 FK |
| repository_id | uuid | N | | 대상 레포지토리 FK |
| type | varchar(50) | N | | 알림 유형 (STAR_SPIKE, RELEASE 등) |
| change_key | varchar(200) | N | | 알림 고유 변경 키(중복 발송 방지용) |
| message | varchar(500) | N | | 알림창 표시 문장 |
| old_sha | varchar(100) | Y | | 이전 커밋 SHA |
| new_sha | varchar(100) | Y | | 현재 변경 커밋 SHA |
| is_read | boolean | N | false | 읽음 여부 |
| read_at | timestamp | Y | | 읽은 일시 |
| created_at | timestamp | N | now() | 알림 생성 시각 |
| updated_at | timestamp | N | now() | 수정 시각 |

### 3.8 repository_discussions (레포지토리 토론 게시글)
* **설명**: 특정 오픈소스의 상세 화면에 딸린 전용 토론 게시글 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 토론글 PK |
| repository_id | uuid | N | | 대상 레포지토리 FK |
| user_id | uuid | N | | 작성 사용자 FK |
| content | text | N | | 본문 텍스트 |
| created_at | timestamp | N | now() | 생성 시각 |

### 3.9 posts (자유게시판 게시글)
* **설명**: AI/Agent 엔지니어링 전반에 관한 의견 소통용 범용 자유게시판 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 게시글 PK |
| user_id | uuid | N | | 작성 사용자 FK |
| title | varchar(255) | N | | 글 제목 |
| content | text | N | | 본문 텍스트 |
| status | varchar(50) | N | 'PUBLISHED' | 노출 상태 (PUBLISHED, HIDDEN 등) |
| created_at | timestamp | N | now() | 작성 시각 |
| updated_at | timestamp | N | now() | 수정 시각 |

### 3.10 batch_sync_logs (동기화 작업 배치 로그)
* **설명**: 12시간 주기 Spring Batch 작업 결과 및 이력 감사 테이블.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 배치 로그 PK |
| job_name | varchar(100) | N | | 배치 작업 명칭 (예: RepositoryBatchJob) |
| status | varchar(20) | N | | 진행 상태 (STARTED, COMPLETED, FAILED) |
| started_at | timestamp | N | | 배치 구동 시작 시각 |
| ended_at | timestamp | Y | | 배치 구동 완료 시각 |
| searched_count | integer | N | 0 | API 탐색 레포지토리 건수 |
| saved_count | integer | N | 0 | 신규/수정 적재 완료 레포지토리 건수 |
| readme_fetched_count | integer | N | 0 | README 데이터 갱신 완료 건수 |
| agent_related_count | integer | N | 0 | Agent 유효 프로젝트 판정 건수 |
| skipped_count | integer | N | 0 | 갱신 무시(최근 활동 없음) 건수 |
| failed_count | integer | N | 0 | 연동 실패 건수 |
| error_message | text | Y | | 배치 Job 중단 시 예외 스택 메시지 |
| created_at | timestamp | N | now() | 생성 일시 |

### 3.11 repository_change_logs (변경 이력 로그)
* **설명**: GitHub API 대조 시점의 메타 및 리드미 커밋 변경 이력을 순차 기록하는 감사 로그.

| 컬럼명 | 타입 | Null | 기본값 | 설명 |
|---|---|---|---|---|
| id | uuid | N | | 변경 로그 PK |
| repository_id | uuid | N | | 대상 레포지토리 FK |
| change_type | varchar(50) | N | | 변경 영역 (METADATA, README, FILE_TREE 등) |
| field_name | varchar(100) | N | | 변경 필드 명칭 (stars, content 등) |
| old_value | text | Y | | 변경 전 텍스트 정보 |
| new_value | text | Y | | 변경 후 텍스트 정보 |
| old_sha | varchar(100) | Y | | 이전 커밋 SHA |
| new_sha | varchar(100) | Y | | 신규 커밋 SHA |
| detected_at | timestamp | N | now() | 감지 시각 (PK 생성 시각) |
