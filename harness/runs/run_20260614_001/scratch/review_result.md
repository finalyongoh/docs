# AgentHub 산출물 정적 리뷰 보고서 (run_20260614_001)

본 문서는 AgentHub 시스템 산출물 10종에 대해 `criteria_v1.0.yaml`을 기준으로 정적 리뷰를 수행한 결과를 요약한 보고서입니다.

## 1. 리뷰 요약

*   **리뷰 대상 산출물**: 시스템정의서, 요구사항정의서, 유즈케이스, 시스템설계서, MVP_SCOPE, DB_SCHEMA, API_SPEC, AI_ANALYSIS_SPEC, openapi_draft.yaml, schema_draft.sql (총 10종)
*   **발견된 주요 이슈**: 총 10건 (Major 7건, Minor 2건, Suggestion 1건)
*   **평가 관점 분류**:
    *   **정합성 (Consistency)**: 9건
    *   **명확성 (Clarity)**: 1건

---

## 2. 발견된 이슈 요약표

| ID | 카테고리 | 등급 | 관점 | 위치 | 요약 | 위험도 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **issue_001** | 문제 | Major | 정합성 | DB_SCHEMA / DDL | `read_statuses.status` 제약조건과 OpenAPI/API 명세 enum 불일치 (`FOLLOW_UP` 누락) | approval_required |
| **issue_002** | 문제 | Major | 정합성 | DB_SCHEMA / DDL | `notifications` 테이블과 OpenAPI 간 알림 유형(`type`) 명칭 불일치 | approval_required |
| **issue_003** | 문제 | Major | 정합성 | DB_SCHEMA / DDL | `collection_jobs.job_type`과 OpenAPI `BatchJobType` 명칭 불일치 및 `REANALYSIS` 누락 | approval_required |
| **issue_004** | 문제 | Minor | 정합성 | DB_SCHEMA / DDL | `collection_jobs.status` 철자 불일치 (`CANCELED` vs `CANCELLED`) 및 `PARTIAL_SUCCESS` 누락 | approval_required |
| **issue_005** | 문제 | Minor | 정합성 | DB_SCHEMA / DTO | `analysis_claims.evidence_status` 제약조건과 DTO 명세 용어 불일치 | approval_required |
| **issue_006** | 문제 | Major | 정합성 | DB_SCHEMA / DDL | `reports.target_type` 제약조건과 OpenAPI `ReportTargetType` enum 불일치 | approval_required |
| **issue_007** | 문제 | Major | 정합성 | DB_SCHEMA / DDL | `reports.reason_type` 제약조건과 OpenAPI `ReportReasonType` enum 불일치 | approval_required |
| **issue_008** | 문제 | Major | 정합성 | AI_SPEC / Schema | `AI_ANALYSIS_SPEC.md`와 DB/OpenAPI 간의 `agent_type` enum 불일치 | approval_required |
| **issue_009** | 문제 | Major | 정합성 | DDL / 설계 | 급상승 정렬에 필요한 `stars_7d` 컬럼이 `repositories` 테이블에 누락 | approval_required |
| **issue_010** | 제안 | Suggestion | 명확성 | 요구사항 / 설계 / MVP | 지침 위반 문구(부정적 서술형 표현 배제 및 장황 수식어구 배제 규칙 위반) | auto_fix |

---

## 3. 세부 이슈 내용 및 수정 제안

### [issue_001] read_statuses.status 제약조건 불일치
*   **내용**: DDL의 `chk_read_statuses_status` 제약조건은 `('READ', 'UNREAD')`만 허용하지만, OpenAPI 및 `API_SPEC.md`에서는 `UNREAD`, `READ`, `FOLLOW_UP` 세 가지 상태가 명세되어 있어 불일치가 발생합니다.
*   **영향**: 사용자가 '읽음 상태 저장' API 호출을 통해 `FOLLOW_UP`으로 설정할 때 DB 제약조건 위반으로 insert/update가 실패하게 됩니다.
*   **수정 방향**: DDL 제약조건에 `'FOLLOW_UP'`을 추가합니다.

### [issue_002] notifications.type 명칭 불일치
*   **내용**: DDL의 `chk_notifications_type` 제약조건(`RELEASE_CREATED`, `STAR_SPIKE` 등)과 OpenAPI `NotificationResponse.type` enum(`RELEASE`, `STAR_SURGE` 등)의 명칭이 서로 다릅니다.
*   **영향**: 알림 저장 및 조회 API 연동 시 직렬화/역직렬화 오류가 발생하여 런타임 장애로 이어집니다.
*   **수정 방향**: DDL 제약조건의 명칭을 OpenAPI 스펙의 표준형태(`RELEASE`, `STAR_SURGE`, `REANALYSIS_COMPLETED`, `SYSTEM`)로 변경합니다.

### [issue_003] collection_jobs.job_type 명칭 및 상태 누락
*   **내용**: DDL의 배치 Job 유형 명칭(`REPOSITORY_COLLECTION` 등)과 OpenAPI `BatchJobType`(`COLLECT` 등)이 다르고, DDL에는 관리자 재분석을 위한 `REANALYSIS` 유형이 누락되어 있습니다.
*   **영향**: 관리자 재분석 API 요청 및 배치 모니터링 시 DB 적재 실패가 발생합니다.
*   **수정 방향**: DDL 제약조건을 OpenAPI 스펙(`COLLECT`, `SUMMARY`, `ANALYSIS`, `REPORT`, `REANALYSIS`)으로 통일합니다.

### [issue_004] collection_jobs.status 철자 불일치
*   **내용**: DDL은 `'CANCELED'`(L 하나)을 사용하고, OpenAPI 및 `API_SPEC.md`는 `'CANCELLED'` (L 두 개)를 정의하고 있어 철자 차이가 발생하며, `'PARTIAL_SUCCESS'` 상태의 처리 일관성이 없습니다.
*   **영향**: 상태 변경 및 모니터링 시 철자 불일치로 인한 데이터 정합성 깨짐 및 통신 에러가 발생합니다.
*   **수정 방향**: DDL의 철자를 `'CANCELLED'`로 교정하고, OpenAPI 스펙(`openapi_draft.yaml`)의 `BatchJobStatus` enum에 `'PARTIAL_SUCCESS'`를 추가하여 명세를 동기화합니다.

### [issue_005] evidence_status 용어 불일치
*   **내용**: DDL은 `partially_supported`, `unsupported`인 반면, DTO 설계(`API_SPEC.md`)는 `partial`, `not_found`를 사용합니다.
*   **영향**: DB와 API 데이터 직렬화 단계에서 불일치로 인한 시스템 에러 위험이 있습니다.
*   **수정 방향**: `API_SPEC.md`의 명세를 DB DDL 기준에 맞춰 변경합니다.

### [issue_006] reports.target_type 불일치
*   **내용**: DDL은 `FREE_POST`, `REPOSITORY_POST`를 명시적으로 구분하지만 OpenAPI는 `POST`로 통합하며, `USER`, `SYSTEM` 등 DDL의 일부 분류가 OpenAPI에는 정의되지 않았습니다.
*   **영향**: 신고 API 처리 시 특정 다형성 참조 타겟을 DB에 저장할 수 없는 상황이 벌어집니다.
*   **수정 방향**: DDL 제약조건을 API 다형성 정의와 일치하도록 최적화합니다.

### [issue_007] reports.reason_type 불일치
*   **내용**: DDL의 사유 유형(`WRONG_ANALYSIS`, `REPOSITORY_SUGGESTION` 등)과 OpenAPI 명세(`ANALYSIS_ERROR`, `EVIDENCE_SUGGESTION` 등)의 명칭 및 구성이 충돌합니다.
*   **영향**: 사용자가 특정 사유로 신고/제보를 접수할 시 500 내부 에러가 유발됩니다.
*   **수정 방향**: DDL의 제약조건을 API 명세 규격으로 동기화합니다.

### [issue_008] AI_ANALYSIS_SPEC.md 내 agent_type 불일치
*   **내용**: AI 분석 스펙에는 `agent_framework`, `coding_agent` 등 상세 snake_case 유형을 정의하고 있으나, DB DDL 및 OpenAPI에서는 `MCP`, `Skill` 등의 대분류 UPPER_CASE 형식을 대표 유형으로 채택하고 있습니다.
*   **영향**: AI 분석기가 생성한 JSON 스키마 검증 시 DB 제약조건과 충돌하여 적재가 실패합니다.
*   **수정 방향**: AI 분석 스펙의 대표 agent_type enum 정의를 대분류 체계로 정비합니다.

### [issue_009] repositories.stars_7d 컬럼 누락
*   **내용**: 시스템 정의, 요구사항, 유즈케이스 등 모든 문서에서 급상승 버킷 조회를 위해 `stars_7d DESC` 정렬을 요구하고 있지만, `repositories` 테이블에 `stars_7d` 컬럼과 인덱스가 누락되어 있습니다.
*   **영향**: 실시간 집계 쿼리로 정렬을 유도할 시 3초 이내 응답 조건(NF01)을 충족하지 못하고 성능 저하가 극심할 것입니다.
*   **수정 방향**: `repositories` 테이블에 `stars_7d` 컬럼을 생성하고 내림차순 인덱스를 지정합니다.

### [issue_010] 명확성 지침 위반 문구 수정 (Clarity)
*   **내용**: F04의 '단일 랭킹 산식이 아닌', 시스템설계서의 '확정 진단이 아닌', MVP_SCOPE.md의 '1차 요약을 넘어' 표현은 부정적 서술 및 장황 수식어구 배제 규칙에 어긋납니다.
*   **영향**: 문서 해석 시 해석 주체에 따라 이해의 명확도가 낮아질 위험이 있습니다.
*   **수정 방향**: 직관적이고 긍정적인 서술형 문장(Positive & Concise definition)으로 자구를 수정합니다.
