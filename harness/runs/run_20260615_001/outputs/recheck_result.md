# 재검토 결과 보고서: run_20260615_001

- **재검토 기준 리뷰 ID**: run_20260615_001
- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-15T00:55:00+09:00

이 문서는 `run_20260615_001`에서 제안된 이슈들의 수정안이 반영되었는지 재검토 조건을 기반으로 검증한 결과를 담고 있습니다.

## 1. 재검토 요약
*기존 이슈들의 해결 현황 요약 테이블입니다.*

| 상태 | 개수 | 비고 |
|---|---|---|
| 해결됨 | 6 | 기존 문제가 성공적으로 해결됨 |
| 부분 해결 | 0 | 일부 반영되었으나 추가 보완 필요 |
| 미해결 | 0 | 반영되지 않았거나 미비함 |
| 새 이슈 발생 | 0 | 수정 과정에서 다른 문제 또는 모순 발생 |
| 확인 필요 | 0 | 추가 질문에 대한 확인이 필요함 |

## 2. 이슈별 재검토 상세 결과

### issue_001 (repositories 테이블 및 DDL 스키마 내 run_reports_count 컬럼 누락) -> 해결됨
- **재검토 조건**: DB_SCHEMA.md 및 schema_draft.sql의 repositories 테이블 정의 내에 `run_reports_count` 컬럼이 정상 명세/선언되어 있는지 확인.
- **수정 확인 결과**: `DB_SCHEMA.md` L268에 `run_reports_count` 컬럼 명세가 정상 추가되었으며, `schema_draft.sql` L114 에 `run_reports_count integer NOT NULL DEFAULT 0,` 컬럼 선언 및 L129 에 `chk_repositories_counts CHECK` 제약 조건 내에 `AND run_reports_count >= 0` 검증식이 올바르게 적용되어 있음을 확인하였습니다.
- **판단 근거**: 사용자의 승인에 의거하여 테이블 명세 및 DDL 스키마 상에 `run_reports_count` 캐싱 컬럼이 정상적으로 정의 완료되었습니다.
- **후속 조치**: 없음

### issue_002 (API_SPEC.md 내 11종의 요청/응답 DTO 정의 누락) -> 해결됨
- **재검토 조건**: API_SPEC.md 7절에 11종 DTO(CreateBookmarkRequest, UpdateReadStatusRequest, ReadStatusResponse 등)의 정의 테이블이 포함되어 있는지 확인.
- **수정 확인 결과**: `API_SPEC.md` 7. 주요 DTO 정의 섹션(L839~990 범위)의 각 관련 도메인 위치에 11종 DTO(`CreateBookmarkRequest`, `UpdateReadStatusRequest`, `ReadStatusResponse`, `CreateCommunityPostRequest`, `UpdateCommunityPostRequest`, `CreateCommentRequest`, `UpdateCommentRequest`, `CreateReactionRequest`, `ReactionResponse`, `CreateReportRequest`, `ReanalyzeRequest`) 정의 테이블이 누락 없이 모두 추가되었음을 확인하였습니다.
- **판단 근거**: 상위 OpenAPI YAML 설계와 일치하도록 명세 누락 DTO들의 상세 필드, 데이터 타입, nullable 구조가 완벽하게 확보되었습니다.
- **후속 조치**: 없음

### issue_003 (/api/explore/trends 응답 바디 타입 명세 불일치) -> 해결됨
- **재검토 조건**: API_SPEC.md 의 트렌드 버킷 조회 API Response Body가 TrendBucketsResponse 로 정정되어 있는지 확인.
- **수정 확인 결과**: `API_SPEC.md` L229의 트렌드 버킷 조회 API의 Response Body 타입이 `TrendBucketResponse[]` 에서 `TrendBucketsResponse` 로 정상 정정되어 있음을 확인하였습니다.
- **판단 근거**: API 명세와 OpenAPI 사양서 간 응답 데이터 포맷 불일치가 해결되어 연동 파싱 오류 가능성이 제거되었습니다.
- **후속 조치**: 없음

### issue_004 (/api/repositories 에 custom 기간 설정을 위한 from, to 파라미터를 openapi_draft.yaml에 누락) -> 해결됨
- **재검토 조건**: openapi_draft.yaml 내 /api/repositories GET parameters에 from, to 파라미터가 정의되어 있는지 확인.
- **수정 확인 결과**: `openapi_draft.yaml` L139-148의 `/api/repositories` GET 메소드 parameters 하위에 `from` 및 `to` (string, format: date) 쿼리 파라미터가 정상적으로 선언되어 있음을 확인하였습니다.
- **판단 근거**: custom 기간 범위로 레포지토리 검색 및 트렌드를 쿼리하는 파라미터 규격이 OpenAPI 계약서에 완전히 반영되었습니다.
- **후속 조치**: 없음

### issue_005 (API_SPEC.md 내 ReportResponse DTO의 status enum 값 불일치) -> 해결됨
- **재검토 조건**: API_SPEC.md 의 ReportResponse DTO 테이블 내 status 컬럼 설명에 SUBMITTED 대신 PENDING 이 정상 적용되었는지 확인.
- **수정 확인 결과**: `API_SPEC.md` 의 `ReportResponse` DTO 테이블의 status 값 설명(L935) 내 enum 값이 기존 `SUBMITTED, REVIEWING, RESOLVED, REJECTED` 에서 `PENDING, REVIEWING, RESOLVED, REJECTED` 로 올바르게 수정되어 있음을 확인하였습니다.
- **판단 근거**: 신고 초기 상태 표준 규격(`PENDING`)에 맞추어 명세 불일치 텍스트가 정상 동기화되었습니다.
- **후속 조치**: 없음

### issue_006 (openapi_draft.yaml 내 actionType 및 UpdateAdminReportRequest의 actionType enum 제약조건 누락) -> 해결됨
- **재검토 조건**: openapi_draft.yaml 의 해당 스키마 내 actionType 에 DB check 제약 조건과 일치하는 enum 값이 지정되었는지 확인.
- **수정 확인 결과**: `openapi_draft.yaml` 의 `AdminReportResponse`(L1578) 및 `UpdateAdminReportRequest`(L1881) 스키마의 actionType 에 `enum: [HIDE, DELETE, RESTORE, RESOLVE_REPORT, REQUEST_REANALYSIS, HIDE_REPOSITORY, UPDATE_STATUS]` 제약조건이 구체적으로 추가되어 있음을 확인하였습니다.
- **판단 근거**: DB check constraint의 유효 허용치가 OpenAPI 스펙에도 명확히 동기화되어 런타임 저장 예외가 사전에 방지됩니다.
- **후속 조치**: 없음
