# AgentHub 산출물 문서 리뷰 결과서

- **실행 ID**: `run_20260614_002`
- **리뷰 대상 문서**:
  - `시스템정의서.md`
  - `요구사항정의서.md`
  - `유즈케이스.md`
  - `시스템설계서.md`
  - `MVP_SCOPE.md`
  - `DB_SCHEMA.md`
  - `API_SPEC.md`
  - `AI_ANALYSIS_SPEC.md`
  - `openapi_draft.yaml`
  - `schema_draft.sql`

본 리뷰 결과서는 AgentHub 프로젝트의 주요 산출물 문서들을 교차 검증하여 식별된 불일치(Inconsistency), 누락(Omission), 모호성(Ambiguity) 문제를 정리한 보고서입니다.

---

## 1. 발견된 핵심 이슈 요약

| 이슈 ID | 심각도 | 평가 관점 | 대상 산출물 | 문제 요약 | 변경 위험도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **issue_001** | Critical | 정합성 | DB 스키마 & DDL | `collection_jobs.job_type` Enum 불일치 | `auto_fix` |
| **issue_002** | Critical | 정합성 | DB 스키마 & DDL | `notifications.type` Enum 불일치 | `auto_fix` |
| **issue_003** | Critical | 정합성 | DB 스키마 & OpenAPI | `RiskSignalDto.severity` Enum 불일치 | `auto_fix` |
| **issue_004** | Major | 정합성 | OpenAPI 스펙 | `AnalysisStatus` 내 `not_requested` 누락 | `auto_fix` |
| **issue_005** | Major | 정합성 | OpenAPI 스펙 | `AgentType` 내 `Unknown` 누락 | `auto_fix` |
| **issue_006** | Major | 정합성 | DB 스키마 & OpenAPI | `UserResponse.status` Enum 불일치 | `auto_fix` |
| **issue_007** | Critical | 정합성 | DB, DDL & OpenAPI | 신고 대상 유형(`target_type`) 다자간 불일치 | `auto_fix` |
| **issue_008** | Major | 정합성 | DDL & OpenAPI | 신고 사유(`reason_type`) 내 `OFF_TOPIC` 누락 | `auto_fix` |
| **issue_009** | Major | 충분성 | DB 스키마 | `repositories` 테이블 `stars_7d` 누락 | `auto_fix` |
| **issue_010** | Major | 정합성 | 기획 & MVP 범위 | 자유게시판 및 관심 알림 MVP 범위 모순 | `question_required` |
| **issue_011** | Major | 정합성 | DB 스키마 & OpenAPI | `visibilityStatus` Enum 값 불일치 | `auto_fix` |

---

## 2. 세부 이슈 분석

### [issue_001] collection_jobs.job_type의 허용 값 불일치
- **위치**: `DB_SCHEMA.md` > 6.2 상태값 후보 & `schema_draft.sql` > `collection_jobs`
- **심각도**: Critical (정합성)
- **현황**:
  - `DB_SCHEMA.md`에는 `REPOSITORY_COLLECTION, SUMMARY_GENERATION, ANALYSIS_QUEUE, ANALYSIS_WORKER, REPORT_GENERATION, NOTIFICATION_DISPATCH`로 상세하게 분류되어 있음.
  - `schema_draft.sql` 및 `openapi_draft.yaml`에는 `COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS`로 축약된 형태의 Enum을 사용함.
- **영향**: 스냅샷 수집 및 분석 작업 로깅 적재 시 데이터베이스 제약 조건(`chk_collection_jobs_type`) 위반으로 런타임 오류가 발생함.
- **해결 방안**: DDL 스키마 및 OpenAPI 문서에 정의된 간결한 형태인 `COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS`로 스키마 정의 문서를 일치시킴.

### [issue_002] notifications 테이블의 알림 타입(type) Enum 불일치
- **위치**: `DB_SCHEMA.md` > 6.2 상태값 후보 & `schema_draft.sql` > `notifications`
- **심각도**: Critical (정합성)
- **현황**:
  - `DB_SCHEMA.md`에는 `RELEASE_CREATED, STAR_SPIKE, REANALYSIS_NEEDED, REPORT_PUBLISHED, ADMIN_NOTICE`로 명세됨.
  - `schema_draft.sql` 및 `openapi_draft.yaml`에는 `RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM`로 구현됨.
- **영향**: 알림 저장 및 발송 시 백엔드 도메인 계층과 물리 DB 스키마 간 매핑 에러로 실시간 알림 기능이 작동하지 않음.
- **해결 방안**: SQL DDL 스크립트의 값(`RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM`)에 맞춰 스키마 명세 문서를 일치시킴.

### [issue_003] 위험 요소 심각도(severity) 값의 불일치
- **위치**: `DB_SCHEMA.md` > 6.2 상태값 후보, `schema_draft.sql` > `risk_signals`, `openapi_draft.yaml` > `RiskSignalDto`
- **심각도**: Critical (정합성)
- **현황**:
  - DB 물리 및 SQL DDL 상의 제약 조건은 `Critical, Major, Minor, Suggestion`을 사용함.
  - API 정의서인 OpenAPI 스펙에는 `low, medium, high, unknown`을 사용함.
- **영향**: DB에 저장된 위험 분석 결과를 API로 반환할 때 직렬화 에러가 발생하고 화면에 수준이 정상 렌더링되지 않음.
- **해결 방안**: OpenAPI 스펙을 DB 물리 모델 기준인 `Critical, Major, Minor, Suggestion`으로 통일하여 수정함.

### [issue_004] openapi_draft.yaml의 AnalysisStatus enum에서 not_requested 상태 누락
- **위치**: `openapi_draft.yaml` > `components` > `schemas` > `AnalysisStatus`
- **심각도**: Major (정합성)
- **현황**:
  - DB 물리 모델에는 분석 시작 전 상태인 `not_requested`가 기본값으로 존재하나, OpenAPI의 상태 Enum 목록에는 제외되어 있음.
  - `AnalysisStatus` enum: `[queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed]`
- **영향**: 새로이 등록되어 2차 분석이 아직 트리거되지 않은 레포지토리 상세 페이지를 조회할 때, 프론트엔드가 API 응답 스펙 위반 예외를 일으킴.
- **해결 방안**: OpenAPI enum 목록에 `not_requested`를 명시적으로 추가함.

### [issue_005] openapi_draft.yaml의 AgentType enum에서 Unknown 상태 누락
- **위치**: `openapi_draft.yaml` > `components` > `schemas` > `AgentType`
- **심각도**: Major (정합성)
- **현황**:
  - DB 스펙은 대표 에이전트 분류 유형에 `Unknown`을 기본값으로 가지고 있으나, OpenAPI 스펙에서는 `MCP, Skill, Eval, ToolUse, Framework, Other`만 있고 `Unknown`이 누락됨.
- **영향**: 분석 에이전트가 아직 구동되지 않아 유형이 정의되지 않았거나 판단 불가인 레포지토리를 서빙할 때 직렬화 예외 발생.
- **해결 방안**: OpenAPI 스펙 내 `AgentType` enum 목록에 `Unknown`을 추가함.

### [issue_006] 사용자 상태(status) enum 스펙 불일치
- **위치**: `DB_SCHEMA.md` > 6.2 상태값 후보 및 `openapi_draft.yaml` > `UserResponse`
- **심각도**: Major (정합성)
- **현황**:
  - DB 스키마에는 사용자 상태를 `ACTIVE, WITHDRAWN, SUSPENDED`로 지정함.
  - OpenAPI DTO 스펙 및 API_SPEC.md에는 `ACTIVE, BLOCKED, DELETED`로 정의함.
- **영향**: 회원 관리, 탈퇴 및 정지 회원의 계정 조회 시 상태 필드 불일치로 버그를 야기할 수 있음.
- **해결 방안**: 데이터베이스 정의에 맞추어 OpenAPI 스펙의 enum 값을 `ACTIVE, WITHDRAWN, SUSPENDED`로 변경함.

### [issue_007] 신고 대상 유형(target_type)의 다자간 불일치
- **위치**: `DB_SCHEMA.md` > 6.2 상태값 후보, `schema_draft.sql` > `reports`, `openapi_draft.yaml` > `ReportTargetType`
- **심각도**: Critical (정합성)
- **현황**:
  - `DB_SCHEMA.md`: `FREE_POST, REPOSITORY_POST, COMMENT, REPOSITORY, ANALYSIS, USER, SYSTEM`
  - `schema_draft.sql`: `POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM`
  - `openapi_draft.yaml`: `POST, COMMENT, ANALYSIS, REPOSITORY_CARD`
- **영향**: 신고 API를 호출하고 관리자가 신고 내역을 받아 처리할 때, 데이터 호환성 실패 및 외래 키 오류로 트랜잭션이 중단됨.
- **해결 방안**: DDL(schema_draft.sql)에 선언된 가장 합리적인 범위인 `POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM`으로 정의들을 단일화함.

### [issue_008] 신고 사유 유형(reason_type)의 OFF_TOPIC 값 누락
- **위치**: `schema_draft.sql` > `reports` 및 `openapi_draft.yaml` > `ReportReasonType`
- **심각도**: Major (정합성)
- **현황**:
  - DDL(schema_draft.sql) 제약 조건에는 `OFF_TOPIC`이 허용되어 있으나, API 스펙(openapi_draft.yaml)에는 해당 사유가 제외되어 있음.
- **영향**: 주제와 맞지 않는 커뮤니티 게시글을 `OFF_TOPIC` 사유로 신고할 때 API 검증 단계에서 요청이 거부됨.
- **해결 방안**: OpenAPI 스펙 내 `ReportReasonType` enum에 `OFF_TOPIC`을 추가함.

### [issue_009] repositories 테이블의 stars_7d 물리 컬럼 정의 누락
- **위치**: `DB_SCHEMA.md` > 5.3 `repositories`
- **심각도**: Major (충분성)
- **현황**:
  - SQL 스크립트와 OpenAPI DTO 상에는 `stars_7d` 컬럼이 정의되어 정상 구동되지만, 스키마 명세 문서(`DB_SCHEMA.md`)의 `repositories` 테이블 명세표에는 stars_7d 정의가 완전히 빠져 있음.
- **영향**: 기획 검토 및 DB 상세 튜닝 시 문서의 정보 부족으로 랭킹 정렬 로직 설계에 혼란을 야기함.
- **해결 방안**: `DB_SCHEMA.md`의 `repositories` 물리 속성 표에 `stars_7d` 행을 삽입하여 보강함.

### [issue_010] 자유게시판 및 관심 레포지토리 알림 기능의 MVP 범위 충돌
- **위치**: `시스템정의서.md` > 11.2 MVP 포함 방향 vs `MVP_SCOPE.md` > 3.1 기능 요구사항
- **심각도**: Major (정합성)
- **현황**:
  - `시스템정의서.md` 11.2절은 자유게시판과 관심 알림을 **MVP 포함 방향**으로 설명함.
  - `MVP_SCOPE.md` 및 `요구사항정의서.md`는 해당 기능을 후순위(Phase 3 및 Phase 4)로 지목하여 MVP에서 제외함.
- **영향**: 기획서와 개발 범위 문서 간 범위 충돌로 리소스 계획 수립 및 일정 마일스톤 관리에 중대한 혼선을 가져옴.
- **해결 방안**: [확인 질문] MVP_SCOPE.md의 릴리즈 단계를 기준으로 삼아 시스템정의서의 MVP 포함 기능 목록에서 해당 항목을 삭제하고 후속 Phase 대상군으로 이관하는 정리가 필요함.

### [issue_011] visibilityStatus의 Enum 값 상호 불일치
- **위치**: `openapi_draft.yaml` > `UpdateRepositoryVisibilityRequest` 및 `DB_SCHEMA.md` > 6.2 상태값 후보
- **심각도**: Major (정합성)
- **현황**:
  - DB 명세서 및 DDL: `VISIBLE, HIDDEN, EXCLUDED`
  - OpenAPI DTO: `PUBLIC, HIDDEN`
- **영향**: 관리자가 카드 숨김/표시 처리 API를 호출할 때 API의 `PUBLIC`과 DB의 `VISIBLE` 값이 매칭되지 않아 런타임 저장 에러가 유발됨.
- **해결 방안**: OpenAPI 스펙을 DB에 정의된 `VISIBLE, HIDDEN, EXCLUDED` 상태로 일치시켜 변경함.
