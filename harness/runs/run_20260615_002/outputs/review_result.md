# 리뷰 결과: run_20260615_002

- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-15T13:30:00+09:00

## 1. 요약
본 리뷰는 AgentHub의 최신 설계 문서(시스템정의서, 요구사항정의서, 유즈케이스, 시스템설계서, MVP_SCOPE, DB_SCHEMA, API_SPEC, openapi_draft.yaml, schema_draft.sql 등)를 대상으로 진행되었습니다.
이전 런에서 지적되었던 DTO 누락 및 DDL 스키마 내 컬럼 누락(`run_reports_count`) 등의 이슈는 잘 반영되어 수정되었습니다.
다만, 자유게시판(`free_posts`)과 레포지토리 토론방(`repository_posts`)이 물리적으로 분리되었음에도 불구하고 `reports` 테이블의 `target_type`이나 API 스펙에서 이를 'POST'라는 단일 값으로만 통합 관리하여 신고 대상 식별에 한계가 있는 정합성 문제가 존재합니다.
또한, API 명세서(`API_SPEC.md`)와 OpenAPI 사양서(`openapi_draft.yaml`) 간의 DTO 모델 구조 및 enum 스펙 상의 자잘한 불일치(레포지토리 비교 응답 DTO 불일치, visibilityStatus 명칭 차이, agentType 내 Unknown 누락, severity enum 차이, BatchJobStatus 내 PARTIAL_SUCCESS 누락)가 식별되었습니다.

## 2. 입력 산출물 상태
검토된 산출물 목록과 각 문서의 무결성/상태를 기술합니다.
- **시스템정의서**: 정상 (배치 및 커뮤니티, 다국어 i18n 등 MVP 방향성 일치)
- **요구사항정의서**: 정상 (F01~F25 및 NF01~NF10 요구사항 명세 완료)
- **유즈케이스**: 정상 (UC-01~UC-12 흐름 및 조건 정의)
- **시스템설계서**: 정상 (인터페이스 및 모듈 관계 정의 일치)
- **DB_SCHEMA 및 schema_draft.sql**: 보완 필요 (`reports` 테이블 내 `target_type` 식별 보완 필요)
- **API_SPEC 및 openapi_draft.yaml**: 보완 필요 (RepositoryCompare DTO 불일치 및 기타 enum 스펙 불일치 5종 보완 필요)

## 3. 핵심 이슈
다음 단계 진행에 실질적인 지장을 주는 Critical/Major 등급의 이슈를 나열합니다.

### [issue_001] reports 테이블 및 DDL 스키마, API 스펙 내 target_type에 FREE_POST와 REPOSITORY_POST 구분 누락
- **심각도**: Major
- **관점**: 정합성
- **위치**: DB_SCHEMA.md > 5.30 reports / schema_draft.sql > reports / openapi_draft.yaml > components/schemas/ReportTargetType
- **이유**: `free_posts`와 `repository_posts` 테이블이 물리적으로 완전히 분리되어 있으나, `reports` 테이블의 `target_type` 제약조건과 API의 `ReportTargetType` enum은 이를 'POST'로만 통합하고 있음. 이로 인해 신고된 게시글이 자유게시판 글인지 레포지토리 토론 글인지 식별하기 어려움. `reactions` 테이블에서 `FREE_POST`와 `REPOSITORY_POST`를 명확히 구분하고 있는 것과 상반됨.
- **영향**: 관리자가 신고된 POST를 처리할 때 해당 포스트가 어느 테이블(free_posts 또는 repository_posts)에 저장되어 있는지 확인하기 위해 두 테이블을 교차 검색해야 하는 추가적인 서버 로직이 필요하거나, 최악의 경우 ID 중복 시 잘못 조치할 위험이 있음.
- **재검토 조건**: DB_SCHEMA.md, schema_draft.sql, openapi_draft.yaml 내 ReportTargetType enum 및 제약조건에 FREE_POST, REPOSITORY_POST가 추가되고 POST가 제외되었는지 확인.

## 4. 확인 질문
*정보가 불충분하여 판단을 보류했거나 사용자의 의도 확인이 필요한 질문들입니다.*
- **해당 없음** (식별된 이슈들은 문서 내부의 물리적/논리적 불일치 근거가 명확하여 즉시 해결 제안이 가능함)

## 5. 수정 권장 항목
품질 개선을 위해 수정을 적극 권장하는 Minor/Suggestion 등급의 이슈들입니다.

### [issue_002] RepositoryCompareResponse 내 items 배열 요소 타입의 API_SPEC.md 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: openapi_draft.yaml > components/schemas/RepositoryCompareResponse
- **이유**: `API_SPEC.md`에서는 레포지토리 비교 응답 바디 내 items의 요소가 claim, evidence, risk 등을 직접 1차 뎁스 필드로 가지는 비교용 경량 DTO 구조를 취하고 있으나, `openapi_draft.yaml`에서는 `RepositoryDetailResponse` 객체 자체를 items 배열의 요소로 매핑하고 있어 두 계약 문서의 명세가 완전히 다름. 추가적으로 `API_SPEC.md` 7절에 해당 DTO(RepositoryCompareRequest, RepositoryCompareResponse)의 정의 테이블 또한 누락되어 있음.
- **영향**: 프론트엔드 개발자가 `API_SPEC.md`를 보고 API 연동 로직을 구현 시 서버에서 전송되는 스키마 구조와 달라 런타임 JSON 파싱 에러를 유발함.
- **재검토 조건**: openapi_draft.yaml 및 API_SPEC.md의 RepositoryCompareResponse DTO 명세가 동일한 구조로 맞추어졌는지 확인.

### [issue_003] RepositoryDetailResponse 내 visibilityStatus enum값 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > RepositoryDetailResponse
- **이유**: `repositories` 테이블 및 DDL 스키마, `UpdateRepositoryVisibilityRequest`의 visibilityStatus는 `VISIBLE, HIDDEN, EXCLUDED`로 명세되어 있으나, `RepositoryDetailResponse` DTO 정의 내 visibilityStatus는 `PUBLIC, HIDDEN`으로 명세되어 명칭 및 지원 범위가 일치하지 않음.
- **영향**: 백엔드 DB의 상태값과 API 응답 모델 간 매핑 규칙에 명칭 변환(VISIBLE -> PUBLIC) 예외가 추가되어 개발 혼선을 주며, EXCLUDED 상태 등 상세 제어 누락 우려가 있음.
- **재검토 조건**: RepositoryDetailResponse DTO 정의의 visibilityStatus enum 값들이 DB 및 다른 DTO와 동일하게 VISIBLE, HIDDEN, EXCLUDED 로 일치되어 있는지 확인.

### [issue_004] RepositoryListItem 및 RepositoryAnalysisResponse DTO 내 agentType enum값 불일치 (Unknown 누락)
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > RepositoryListItem, RepositoryAnalysisResponse
- **이유**: `repositories` DDL 스키마와 `openapi_draft.yaml`의 `AgentType` enum 정의에는 `Unknown`이 포함되어 있으나, `API_SPEC.md` 내 DTO들의 `agentType` 필드 enum 설명에는 `Unknown`이 누락되어 있음.
- **영향**: 분석 결과가 `Unknown`으로 저장될 경우 API를 통해 프론트엔드로 전달될 때 해당 enum 값이 유효성 검증을 통과하지 못해 에러가 발생함.
- **재검토 조건**: API_SPEC.md DTO 정의의 agentType enum에 Unknown이 올바르게 명시되었는지 확인.

### [issue_005] RiskSignalDto 내 severity enum값의 DB 및 OpenAPI 스펙 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > RiskSignalDto
- **이유**: `risk_signals` DDL 스키마 및 `openapi_draft.yaml`의 `RiskSignalDto.severity` enum 정의는 `Critical, Major, Minor, Suggestion`이나, `API_SPEC.md`의 `RiskSignalDto.severity` 설명은 `low, medium, high, unknown`으로 불일치하게 기재되어 있음.
- **영향**: 개발자가 `API_SPEC.md`를 신뢰하여 enum 값을 매핑할 시 DB 저장 제약이나 OpenAPI 스펙과 달라 통신 및 매핑 에러가 발생함.
- **재검토 조건**: API_SPEC.md RiskSignalDto의 severity enum이 타 문서 표준(Critical, Major, Minor, Suggestion)으로 일치되어 있는지 확인.

### [issue_006] BatchJobResponse DTO 내 status enum값에 PARTIAL_SUCCESS 누락
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > BatchJobResponse
- **이유**: `collection_jobs` DDL 스키마 및 `openapi_draft.yaml`의 `BatchJobStatus` enum 정의에는 `PARTIAL_SUCCESS`가 명시되어 있으나, `API_SPEC.md`의 `BatchJobResponse` status enum에는 `QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED`만 표시되어 있고 `PARTIAL_SUCCESS`가 누락되어 있음.
- **영향**: 배치 작업이 부분 성공 상태(`PARTIAL_SUCCESS`)가 되었을 때, `API_SPEC.md` 명세를 기준으로 개발된 클라이언트에서 유효하지 않은 status 값으로 간주하여 에러를 일으키거나 UI에서 올바른 상태를 렌더링하지 못함.
- **재검토 조건**: API_SPEC.md BatchJobResponse의 status enum에 PARTIAL_SUCCESS가 포함되어 있는지 확인.

## 6. 과잉 / 삭제 권장 항목
- **해당 없음**

## 7. 재검토 조건 요약
1. `issue_001`: schema_draft.sql, DB_SCHEMA.md, openapi_draft.yaml 의 ReportTargetType 및 target_type enum 제약 조건에 'POST'가 빠지고 'FREE_POST', 'REPOSITORY_POST'가 추가되었는지 확인.
2. `issue_002`: openapi_draft.yaml에 RepositoryCompareItem이 추가되고 RepositoryCompareResponse가 이를 사용하도록 참조하며, API_SPEC.md에 RepositoryCompareRequest/Response DTO 정의가 추가되었는지 확인.
3. `issue_003`: API_SPEC.md의 RepositoryDetailResponse 내 visibilityStatus enum 설명이 VISIBLE, HIDDEN, EXCLUDED로 갱신되었는지 확인.
4. `issue_004`: API_SPEC.md DTO 목록 내의 RepositoryListItem 및 RepositoryAnalysisResponse agentType 설명에 Unknown이 포함되었는지 확인.
5. `issue_005`: API_SPEC.md 내 RiskSignalDto severity 설명이 Critical, Major, Minor, Suggestion으로 갱신되었는지 확인.
6. `issue_006`: API_SPEC.md의 BatchJobResponse status enum에 PARTIAL_SUCCESS가 정상 명세되었는지 확인.

## 8. 기준 개선 후보
- **다형성 식별 데이터(Polymorphic Data) 모델링 표준**: 여러 엔티티(테이블)가 물리적으로 분리되어 있고 상위 테이블/API에서 다형적으로(polymorphic) 통합하여 취급하는 경우, DB 제약 조건 및 API 스펙 상의 대상 유형 enum과 check constraints가 항상 동일하게 세분화되어 맵핑되도록 정적 정합성 매핑 검증 규칙을 기준에 반영하는 것을 제안합니다.
