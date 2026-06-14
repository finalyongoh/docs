# 리뷰 결과: run_20260615_001

- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-15T00:50:00+09:00

## 1. 요약
본 리뷰는 AgentHub의 최신 설계 문서(시스템정의서, 요구사항정의서, 유즈케이스, 시스템설계서, MVP_SCOPE, DB_SCHEMA, API_SPEC, openapi_draft.yaml, schema_draft.sql 등)를 대상으로 진행되었습니다.
대부분의 기능적 연계 및 개념 분리는 잘 정의되어 있으나, 일부 DTO(11종)의 구체적인 필드 정의가 API 설계서(`API_SPEC.md`)에서 누락되었고, 트렌드 버킷 조회 응답 포맷이나 custom 기간 파라미터 등에서 OpenAPI 사양서(`openapi_draft.yaml`)와 API 설계서 간의 불일치가 존재합니다.
또한, DB 물리 테이블 스키마에 추천 버킷 쿼리에서 필수적으로 요구하는 실행 보고 수 캐싱 필드(`run_reports_count`)가 누락되어 있습니다.

## 2. 입력 산출물 상태
검토된 산출물 목록과 각 문서의 무결성/상태를 기술합니다.
- **시스템정의서**: 정상 (배치 주기, 커뮤니티 신호 5대 버킷 원칙 확인)
- **요구사항정의서**: 정상 (F01~F25 기능적 요구사항 확인)
- **유즈케이스**: 정상 (UC-01~UC-12 액터 및 흐름 정의 확인)
- **시스템설계서**: 정상 (이전 API 스펙 불일치 수정 확인)
- **DB_SCHEMA 및 schema_draft.sql**: 보완 필요 (`repositories` 테이블 내 `run_reports_count` 누락)
- **API_SPEC 및 openapi_draft.yaml**: 보완 필요 (11종 DTO 누락, custom 기간 설정 파라미터 불일치, 응답 바디 래퍼 구조 불일치, status enum 잔여 불일치 등)

## 3. 핵심 이슈
다음 단계 진행에 실질적인 지장을 주는 Critical/Major 등급의 이슈를 나열합니다.

### [issue_001] repositories 테이블 및 DDL 스키마 내 run_reports_count 컬럼 누락
- **심각도**: Major
- **관점**: 정합성
- **위치**: DB_SCHEMA.md > 5.3 repositories / schema_draft.sql > repositories
- **이유**: `시스템정의서.md` 8.3절 5호 "5. 커뮤니티 검증 레포지토리: 실행 보고, 북마크, 댓글 수 등 사용자 피드백 정렬 (run_reports_count DESC)"와 `요구사항정의서.md` F04 인기 레포지토리 추천 조회 기획 요건에 따르면, 커뮤니티 검증 버킷의 정렬 지표로 `run_reports_count`를 캐싱하여 단일 지표 정렬을 지원해야 하지만, `repositories` 테이블 및 DDL 스키마에 해당 컬럼이 정의되어 있지 않음.
- **영향**: 커뮤니티 검증 버킷 기준에 따른 정렬 조회 쿼리 실행 시 DB 에러가 발생하거나 해당 기능을 구현할 수 없음.
- **재검토 조건**: DB_SCHEMA.md 및 schema_draft.sql의 repositories 테이블 정의 내에 `run_reports_count` 컬럼이 정상 명세/선언되어 있는지 확인.

## 4. 확인 질문
*정보가 불충분하여 판단을 보류했거나 사용자의 의도 확인이 필요한 질문들입니다.*
- **해당 없음** (식별된 이슈들은 문서 내부의 물리적/논리적 불일치 근거가 명확하여 즉시 해결 제안이 가능함)

## 5. 수정 권장 항목
품질 개선을 위해 수정을 적극 권장하는 Minor/Suggestion 등급의 이슈들입니다.

### [issue_002] API_SPEC.md 내 11종의 요청/응답 DTO 정의 누락
- **심각도**: Minor
- **관점**: 충분성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의
- **이유**: `API_SPEC.md` Endpoint 명세에서는 `CreateBookmarkRequest`, `UpdateReadStatusRequest` 등 다양한 DTO들을 요청 바디 또는 응답 바디 타입으로 지정하고 있지만, 7절 DTO 정의 섹션에서 해당 DTO(11종)들의 상세 필드 구조가 누락되어 있음.
- **영향**: API 구현 시 프론트엔드/백엔드 개발자가 정확한 데이터 구조(필드 명, 데이터 타입, 필수성 여부)를 파악하지 못해 의사소통 비효율 및 구현 지연을 유발함.
- **재검토 조건**: `API_SPEC.md` 7절에 11종 DTO(CreateBookmarkRequest, UpdateReadStatusRequest, ReadStatusResponse 등)의 정의 테이블이 포함되어 있는지 확인.

### [issue_003] /api/explore/trends 응답 바디 타입 명세 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > Explore/Trend > 트렌드 버킷 조회
- **이유**: `API_SPEC.md` L229 에서는 트렌드 버킷 조회 API의 Response Body가 `TrendBucketResponse[]` (배열)로 명세되어 있는 반면, `openapi_draft.yaml` L253 에서는 `$ref: '#/components/schemas/TrendBucketsResponse'` (period 필드와 buckets 배열을 포함하는 래퍼 객체)로 정의되어 있어 두 계약 문서 간 응답 타입이 일치하지 않음.
- **영향**: 개발자가 두 문서를 혼동하여 API를 클라이언트-서버 간에 연동할 때 응답 파싱 에러(JSON 파싱 오류)가 발생하게 됨.
- **재검토 조건**: `API_SPEC.md`의 트렌드 버킷 조회 API Response Body가 `TrendBucketsResponse`로 정정되어 있는지 확인.

### [issue_004] /api/repositories 에 custom 기간 설정을 위한 from, to 파라미터 누락
- **심각도**: Minor
- **관점**: 정합성
- **위치**: openapi_draft.yaml > paths > /api/repositories
- **이유**: `API_SPEC.md` L165 에는 `/api/repositories` 의 Query Parameters로 `from`, `to` 가 정의되어 있고 `period` enum에도 `custom`이 포함되어 있으나, `openapi_draft.yaml`의 `/api/repositories` GET parameters 정의에는 `from`과 `to` 파라미터가 누락되어 있음.
- **영향**: OpenAPI 스펙을 기반으로 자동 생성되는 클라이언트 코드나 API 테스트에서 custom 기간 필터링 조회가 동작하지 않음.
- **재검토 조건**: `openapi_draft.yaml` 내 `/api/repositories` GET parameters에 `from`, `to` 파라미터가 정의되어 있는지 확인.

### [issue_005] API_SPEC.md 내 ReportResponse DTO의 status enum 값 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > ReportResponse
- **이유**: 이전 런을 통해 신고 초기 상태가 `PENDING`으로 정리되었고 `openapi_draft.yaml` 에는 반영되었으나, `API_SPEC.md` L887의 `ReportResponse` DTO 정의 테이블에는 여전히 `SUBMITTED, REVIEWING, RESOLVED, REJECTED` 가 그대로 유지되고 있어, `PENDING`이 누락되고 `SUBMITTED`가 남아있는 불일치가 존재함.
- **영향**: 개발자가 `API_SPEC.md` 명세만 보고 개발 시 DB 상태값과의 매핑 오류가 발생할 우려가 있음.
- **재검토 조건**: `API_SPEC.md`의 `ReportResponse` DTO 테이블 내 `status` 컬럼 설명에 `SUBMITTED` 대신 `PENDING`이 정상 적용되었는지 확인.

### [issue_006] openapi_draft.yaml 내 actionType 및 UpdateAdminReportRequest의 actionType enum 제약조건 누락
- **심각도**: Minor
- **관점**: 명확성
- **위치**: openapi_draft.yaml > components/schemas/AdminReportResponse 및 UpdateAdminReportRequest
- **이유**: DB 스키마(`schema_draft.sql` L464) 에는 `admin_action_logs` 테이블의 `action_type`에 `('HIDE', 'DELETE', 'RESTORE', 'RESOLVE_REPORT', 'REQUEST_REANALYSIS', 'HIDE_REPOSITORY', 'UPDATE_STATUS')` 제약조건이 구체적으로 걸려있으나, `openapi_draft.yaml` L1566 및 L1868 에 정의된 `actionType` 은 단순히 `type: string` 으로 정의되어 제약값이 명시되어 있지 않음.
- **영향**: 클라이언트가 잘못된 `actionType`을 전달하여 DB 트랜잭션 에러(CHECK 제약조건 위반)가 발생할 위험이 있음.
- **재검토 조건**: `openapi_draft.yaml` 의 해당 스키마 내 `actionType` 에 DB check 제약 조건과 일치하는 enum 값이 지정되었는지 확인.

## 6. 과잉 / 삭제 권장 항목
- **해당 없음**

## 7. 재검토 조건 요약
1. `issue_001`: DB_SCHEMA.md 및 schema_draft.sql의 repositories 테이블에 `run_reports_count`가 추가되었는지 확인.
2. `issue_002`: API_SPEC.md 7절에 11종의 DTO 정의 테이블이 정상적으로 추가되었는지 확인.
3. `issue_003`: API_SPEC.md의 트렌드 버킷 조회 API의 Response Body가 `TrendBucketsResponse`로 정정되었는지 확인.
4. `issue_004`: openapi_draft.yaml의 `/api/repositories` GET parameters에 `from`, `to` 파라미터가 정의되었는지 확인.
5. `issue_005`: API_SPEC.md의 `ReportResponse` status enum 내에 `SUBMITTED` 대신 `PENDING`이 적용되었는지 확인.
6. `issue_006`: openapi_draft.yaml 내 `actionType`에 enum 제약이 추가되었는지 확인.

## 8. 기준 개선 후보
- **DTO 자동 문서화 검증 규칙**: API 설계서의 Endpoint에 지정된 요청/응답 객체가 실제 DTO 정의 목록 및 OpenAPI Schema 컴포넌트와 누락 없이 상호 매핑되어 있는지 정적으로 검증하는 규칙을 기준에 도입할 것을 제안합니다.
