# AgentHub DB 물리 스키마 초안

> 상태: 물리 스키마 확정 제안  
> 기준 문서: `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `시스템설계서.md`, `AI_ANALYSIS_SPEC.md`  
> 전제: PostgreSQL 채택 가정 물리 스키마.  
> 원칙: 2차 Analysis Agent의 개편된 기술 분석 파이프라인 데이터 구조(SourceChunk, Content Index, Embedding, 비동기 Job, 언어별 보고서, 사용자 요청 이력)를 반영하고 기존 Claim 중심 테이블을 deprecated로 정의하여 일관성을 맞춘다.

---

## 1. 문서 목적

본 문서는 AgentHub의 기존 논리 데이터 모델을 실제 PostgreSQL 기반 물리 스키마로 구체화하기 위한 문서이다.

2차 Analysis Agent의 설계가 README Claim 검증 중심에서 **Repository 기술 분석 보고서 생성 중심**으로 전환됨에 따라, 소스 코드 파싱, 인덱싱, 하이브리드 검색, 비동기 작업 내구성, 그리고 언어별 보고서 관리를 위한 신규 데이터 스키마를 반영한다.

---

## 2. 설계 원칙

### 2.1 Summary와 Analysis 분리 저장
1차 Summary와 2차 Analysis는 라이프사이클과 상태 모델이 다르므로 분리 저장한다.
- `repository_summaries`: README 및 메타데이터 중심 1차 요약.
- `repository_analyses`: 정적 코드 8대 영역 기술 분석의 구조화 결과 저장.

### 2.2 비동기 작업(Job)과 분석 결과의 분리
비동기 분석 실행을 관리하는 `analysis_jobs` 테이블과 최종 분석 결과를 담는 `repository_analyses` 테이블의 책임을 분리하여 비동기 처리의 내구성을 확보한다.

### 2.3 다국어 보고서 분리 저장
분석 자체는 한국어 기준으로 1회만 실행하여 구조화 JSON으로 저장하고, 영어 등 타 언어 보고서는 이 구조화 JSON을 번역 렌더링한 Markdown 결과를 `analysis_reports` 테이블에 독립적으로 분리 저장한다.

### 2.4 기존 Claim 관련 테이블의 역할 정리 정책
기존 설계에 존재하던 `analysis_claims`, `evidence_signals`, `risk_signals` 테이블은 다음과 같이 역할을 조정한다.
- **deprecated 후보**: 전체 분석 흐름이 8대 공통 영역(`AreaFinding`) 및 11대 섹션 보고서 생성으로 개편되었으므로, 구조화 결과 본체는 `repository_analyses.result_json` 내부 구조로 통합 관리하는 것을 기본으로 한다.
- **보조 검증 추적용**: 문서와 코드의 불일치 탐지, 분석 신뢰성 보조를 위한 Claim-Evidence 추적 기능이 명시적으로 필요한 경우에 한해, 하위 호환성 유지 목적으로 데이터를 제한적으로 기록하며, 향후 완전 스키마 단순화 시 Drop 마이그레이션 대상 검토 후보로 지정한다.
- **위치 정보 일치**: `evidence_signals`가 보조 추적용으로 남을 경우에도, AI 분석 스펙 문서에서 정의한 위치 정보(`chunk_id`, `line_start`, `line_end`, `content_excerpt`, `content_hash`) 컬럼을 포함시켜 일관성을 맞춘다.

### 2.5 Embedding 외부 저장소 연계 및 생명주기
- **개념적 Embedding 저장소 연계**: `source_chunks` 테이블의 개별 Chunk에 대한 Embedding 벡터 데이터(예: 1536차원 등)는 pgvector 인덱스(pgvector 도입 및 물리 마이그레이션 정책은 PostgreSQL 표준 확장을 통해 수행한다)에 저장·인덱싱되며, 물리적으로 `chunk_id`를 매핑 키로 참조하여 하이브리드 검색의 후보 Chunk 탐색을 수행한다.
- **인덱싱 생명주기**: 새 인덱스가 빌드 중(`BUILDING` 상태)인 동안에는 기존 `COMPLETED` 상태의 사용 가능한 인덱스를 유지하여 검색 서비스를 계속 제공한다.
- **임의 종합 점수제 금지**: 검색 순위나 스코어는 후보 탐색의 참고 정보로만 사용되며, 최종 Chunk 선택을 위해 다차원 검색 결과를 가중치로 합산하는 임의의 종합 점수제는 적용하지 않는다.

---

## 3. 주요 엔티티 그룹

### 3.1 User/Auth
- `users`: GitHub OAuth 로그인 사용자 정보
- `user_auth_tokens`: OAuth Access/Refresh 토큰 정보

### 3.2 Repository & Snapshot
- `repositories`: 레포지토리 기본 정보
- `repository_snapshots`: 수집 시점별 GitHub 메트릭 스냅샷
- `repository_files`: README 및 수집 대상 파일 정보

### 3.3 Source Code Indexing
- `source_chunks`: 소스 코드의 의미 단위(Semantic) 분할 Chunk 데이터
- `content_indices`: Snapshot 기준 chunking 및 embedding 버전 제어 인덱스 정보

### 3.4 Analysis & Job
- `analysis_jobs`: 비동기 Analysis 실행 라이프사이클 관리
- `repository_analyses`: 8대 영역 분석 구조화 JSON 결과 저장
- `user_analysis_requests`: 사용자별 상세 분석 요청 이력 관리
- `analysis_reports`: 렌더링된 언어별 Markdown 보고서 저장
- `analysis_claims`, `evidence_signals`, `risk_signals` *(보조 추적 및 deprecated 후보)*

---

## 4. 테이블 목록

| 테이블명 | 그룹 | 설명 | 비고 |
|---|---|---|---|
| users | User/Auth | GitHub OAuth 로그인 사용자 | |
| user_auth_tokens | User/Auth | GitHub OAuth 토큰 저장 | |
| repositories | Repository | GitHub 레포지토리 기본 정보 | |
| repository_snapshots | Repository | 시점별 메타데이터 스냅샷 | |
| repository_files | Repository | 수집 대상 파일 정보 | |
| source_chunks | Indexing | 의미 단위 소스 코드 Chunk | **목표 설계 신규 반영** |
| content_indices | Indexing | Snapshot 기준 인덱스 버전 제어 | **목표 설계 신규 반영** |
| repository_summaries | Analysis | 1차 요약 결과 | |
| analysis_jobs | Analysis | 비동기 분석 실행 상태 관리 | **목표 설계 신규 반영** |
| repository_analyses | Analysis | 2차 분석 공통 결과 | **목표 설계 개편 반영** |
| user_analysis_requests | Analysis | 사용자 분석 요청 이력 | **목표 설계 신규 반영** |
| analysis_reports | Analysis | 언어별 Markdown 보고서 | **목표 설계 신규 반영** |
| analysis_claims | Analysis | README Claim 추출 결과 | *deprecated 후보* |
| evidence_signals | Analysis | 구현 근거 신호 | *deprecated 후보* (위치 정보 동기화) |
| risk_signals | Analysis | Risk 후보 신호 | *deprecated 후보* |
| reports_documents | Trend/Report | 주간/월간 탐색 리포트 | |
| bookmarks | Interest | 사용자 북마크 | |
| read_statuses | Interest | 레포지토리 읽음 상태 | |
| notifications | Notification | 알림 정보 | |
| free_posts | Community | 자유게시글 | |
| repository_posts | Community | 레포지토리 토론글 | |
| comments | Community | 댓글 | |
| reactions | Community | 반응 | |
| reports | Report/Admin | 신고/오류 제보 | |
| admin_action_logs | Report/Admin | 관리자 조치 로그 | |
| collection_jobs | Batch/Operation | 배치 작업 상태 | |
| change_events | Batch/Operation | 변경 이벤트 | |

---

## 5. 분석 관련 테이블 물리 컬럼 정의 (목표 설계)

### 5.0 repository_snapshots (기존 컬럼 보완)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| snapshot_id | uuid | N | gen_random_uuid() | 스냅샷 PK | |
| repository_id | uuid | N | | 레포지토리 FK | repositories |
| commit_sha | varchar(40) | N | | 수집 및 분석 시점의 고정 commit SHA | |
| stars | integer | N | 0 | 스타 수 | |
| forks | integer | N | 0 | 포크 수 | |
| open_issues | integer | N | 0 | 오픈 이슈 수 | |
| watchers | integer | N | 0 | 와쳐 수 | |
| commits_30d | integer | Y | | 최근 30일 커밋 수 | |
| releases_count | integer | Y | | 릴리즈 수 | |
| latest_release_tag | varchar(255) | Y | | 최신 릴리즈 태그 | |
| latest_release_published_at | timestamptz | Y | | 최신 릴리즈 게시일 | |
| pushed_at | timestamptz | Y | | 최종 푸시 시간 | |
| github_updated_at | timestamptz | Y | | 깃허브 업데이트 시간 | |
| captured_at | timestamptz | N | now() | 수집 시간 | |
| created_at | timestamptz | N | now() | 생성 시간 | |


### 5.1 source_chunks (신규)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| chunk_id | uuid | N | gen_random_uuid() | Chunk PK | |
| snapshot_id | uuid | N | | 스냅샷 FK | repository_snapshots |
| file_path | text | N | | 원본 파일 경로 | |
| content | text | N | | Chunk 텍스트 본문 | |
| start_line | integer | Y | | 원본 파일 시작 라인 | 1-indexed |
| end_line | integer | Y | | 원본 파일 종료 라인 | 1-indexed, inclusive |
| content_hash | varchar(64) | N | | Chunk 본문 SHA-256 해시 | |
| chunk_type | varchar(30) | N | 'code' | Chunk 속성 | code, doc, config, other |
| embedding | vector(1536) | Y | | Chunk 텍스트의 1536차원 Embedding 데이터 | pgvector 확장 사용 |
| created_at | timestamptz | N | now() | 생성 시각 | |

### 5.2 content_indices (신규)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| index_id | uuid | N | gen_random_uuid() | 인덱스 제어 PK | |
| snapshot_id | uuid | N | | 스냅샷 FK | repository_snapshots |
| chunking_version | varchar(50) | N | | Chunking 알고리즘 버전 | |
| embedding_model | varchar(100) | N | | Embedding 생성 모델 | |
| embedding_dimension | integer | N | | Vector 차원 수 | |
| index_version | varchar(50) | N | | 인덱스 구조 버전 | |
| status | varchar(30) | N | 'PENDING' | 인덱스 빌드 상태 | PENDING, BUILDING, COMPLETED, FAILED |
| error_message | text | Y | | 인덱싱 실패 사유 | |
| created_at | timestamptz | N | now() | 생성 시각 | |
| updated_at | timestamptz | N | now() | 수정 시각 | |

### 5.3 analysis_jobs (신규)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| job_id | uuid | N | gen_random_uuid() | Job PK | |
| repository_id | uuid | N | | 레포지토리 FK | repositories |
| snapshot_id | uuid | N | | 스냅샷 FK | repository_snapshots |
| analysis_version | varchar(50) | N | | 요청된 분석 버전 식별자 (예: analysis-v2) | |
| analysis_id | uuid | Y | | 완료 후 생성된 분석 결과 FK | repository_analyses (Nullable) |
| status | varchar(30) | N | 'QUEUED' | 진행 상태 | QUEUED, RUNNING, COMPLETED, FAILED |
| error_message | text | Y | | 실행 실패 에러 로그 | |
| started_at | timestamptz | Y | | 실제 작업 시작 시각 | Worker 기동 시 갱신 |
| heartbeat_at | timestamptz | Y | | 최종 활성 신호 시각 | 30초마다 갱신 (5분 stale 판정) |
| created_at | timestamptz | N | now() | 생성 시각 | |
| updated_at | timestamptz | N | now() | 수정 시각 | |

### 5.4 repository_analyses (개편)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| analysis_id | uuid | N | gen_random_uuid() | 분석 PK | |
| repository_id | uuid | N | | 레포지토리 FK | repositories |
| snapshot_id | uuid | N | | 스냅샷 FK | repository_snapshots |
| analysis_version | varchar(50) | N | | 분석 버전 식별자 (예: analysis-v2) | 중복 및 버전별 재사용 계약 매핑 |
| status | varchar(40) | N | | 분석 성공 등급 | completed, completed_with_limitations |
| agent_type | varchar(30) | N | 'Unknown' | 대표 Agent 유형 | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown |
| result_json | jsonb | N | | 8대 영역 구조화 JSON 결과 | AreaFindings, EvidenceRefs, ReportSections 포함 (LocalizedText 제거) |
| model_name | varchar(120) | Y | | 분석 모델 정보 | |
| prompt_version | varchar(80) | Y | | 프롬프트 템플릿 버전 | |
| analysis_completed_at | timestamptz | Y | | 분석이 실제 완료된 일시 | |
| created_at | timestamptz | N | now() | 생성 시각 | |
| updated_at | timestamptz | N | now() | 수정 시각 | |

*※ `status` 값 범위는 `chk_repository_analyses_status` 제약에 의해 completed, completed_with_limitations 2가지로 제한되며, failed인 경우 repository_analyses에 레코드를 저장하지 않고 analysis_jobs 테이블에 status='FAILED'로만 기록한다.*
*※ 동일한 (repository_id, snapshot_id, analysis_version)에 대해 고유한 분석 결과만 저장된다.*

### 5.5 user_analysis_requests (신규)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| request_id | uuid | N | gen_random_uuid() | 요청 PK | |
| user_id | uuid | N | | 요청 사용자 FK | users |
| repository_id | uuid | N | | 대상 레포지토리 FK | repositories |
| snapshot_id | uuid | N | | 대상 스냅샷 FK | repository_snapshots |
| analysis_id | uuid | Y | | 연결된 분석 결과 FK | repository_analyses |
| requested_lang | varchar(10) | N | 'ko' | 요청 언어 | ko, en 등 |
| requested_at | timestamptz | N | now() | 요청 일시 | |

### 5.6 analysis_reports (신규)

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| report_id | uuid | N | gen_random_uuid() | 보고서 PK | |
| analysis_id | uuid | N | | 분석 결과 FK | repository_analyses |
| lang | varchar(10) | N | | 보고서 언어 | ko, en 등 |
| title | varchar(255) | N | | 보고서 제목 | |
| body_markdown | text | N | | 11대 섹션 Markdown 본문 | Mermaid 다이어그램 포함 |
| created_at | timestamptz | N | now() | 생성 시각 | |
| updated_at | timestamptz | N | now() | 수정 시각 | |

---

## 6. 기존 Claim 관련 테이블 (보조 추적 및 deprecated 후보)

아래 테이블들은 Claim-Evidence 추적의 보조 기능 제공을 위해 최소한의 구조를 유지하되, 향후 스키마 단순화를 위해 결과 JSON(`repository_analyses.result_json`) 구조로 단일화 시 완전히 제거(Drop)할 수 있는 Deprecated 후보 상태로 정의한다.

### 6.1 analysis_claims (deprecated 후보)
- `claim_id` (uuid, PK)
- `analysis_id` (uuid, FK -> repository_analyses)
- `claim_text` (text)
- `claim_source_path` (text)
- `evidence_status` (varchar(30))
- `confidence` (numeric(4,3))
- `created_at` (timestamptz)

### 6.2 evidence_signals (deprecated 후보 - 위치 정보 동기화)

AI 분석 스펙 문서에서 요구하는 Evidence(Chunk, 라인, 원문 위치) 정보 규격과 테이블 스펙의 일치화를 위해 물리 컬럼을 재정의하였다.

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| evidence_id | uuid | N | gen_random_uuid() | Evidence PK | |
| analysis_id | uuid | N | | 분석 FK | repository_analyses |
| claim_id | uuid | Y | | Claim FK | analysis_claims |
| signal_type | varchar(80) | N | | 신호 유형 | code, doc, config, other 등 |
| path | text | Y | | 근거 파일 경로 | |
| chunk_id | uuid | Y | | 근거가 위치한 SourceChunk ID | source_chunks (Nullable) |
| line_start | integer | Y | | 근거 시작 라인 번호 | 1-indexed (Nullable) |
| line_end | integer | Y | | 근거 종료 라인 번호 | 1-indexed, inclusive (Nullable) |
| content_excerpt | text | Y | | 근거 코드/문서 원문 발췌 | (Nullable) |
| content_hash | varchar(64) | Y | | 발췌문 SHA-256 해시 | (Nullable) |
| summary | jsonb | Y | | 근거 요약 텍스트 | |
| confidence | numeric(4,3) | Y | | 신뢰도 | |
| created_at | timestamptz | N | now() | 생성 시각 | |

### 6.3 risk_signals (deprecated 후보)
- `risk_id` (uuid, PK)
- `analysis_id` (uuid, FK -> repository_analyses)
- `risk_type` (varchar(80))
- `summary` (jsonb)
- `severity` (varchar(20))
- `created_at` (timestamptz)

---

## 7. Index & Unique 제약 추가 설계

### 7.1 신규 Index
- `idx_chunks_snapshot`: `source_chunks (snapshot_id)`
- `idx_chunks_path`: `source_chunks (file_path)`
- `idx_indices_version`: `content_indices (snapshot_id, chunking_version, embedding_model, embedding_dimension)`
- `idx_jobs_status`: `analysis_jobs (status, created_at)`
- `idx_analyses_snapshot_version`: `repository_analyses (repository_id, snapshot_id, analysis_version)`
- `idx_requests_user`: `user_analysis_requests (user_id, requested_at DESC)`
- `idx_reports_analysis_lang`: `analysis_reports (analysis_id, lang)`

### 7.2 Unique 제약
- `uq_content_indices_key`: `content_indices (snapshot_id, chunking_version, embedding_model, embedding_dimension, index_version)`
- `uq_repository_analyses_key`: `repository_analyses (repository_id, snapshot_id, analysis_version)`
- `uq_analysis_reports_key`: `analysis_reports (analysis_id, lang)`
