# Fix 적용 기록: run_20260615_001

## 자동 적용
- **`group_api_dto_completion`**:
  - **적용 내용**: `API_SPEC.md`에 Endpoint 명세에서 호출되나 누락되었던 11종의 요청/응답 DTO 테이블 정의 추가.
  - **수정 파일**:
    - `artifacts/current/API_SPEC.md` (before: `33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2`, after: `0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388`)
  - **근거**: DTO 상세 구조를 OpenAPI 스펙과 연계 보완하여 설계서의 충분성을 확보합니다.

- **`group_api_spec_consistency`**:
  - **적용 내용**: `API_SPEC.md` 내 트렌드 버킷 조회 API 응답 바디 타입을 `TrendBucketsResponse`로 정정하고, `ReportResponse` status enum 중 `SUBMITTED`로 남아있던 오기를 `PENDING`으로 통일 정정.
  - **수정 파일**:
    - `artifacts/current/API_SPEC.md` (before: `33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2`, after: `0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388`)
  - **근거**: OpenAPI 명세서 및 이전 런의 의결 사양에 기반하여 잔여 명세서 오기를 수정하고 정합성을 보정합니다.

- **`group_openapi_param_addition`**:
  - **적용 내용**: `openapi_draft.yaml` 내 `/api/repositories` 에 custom 기간 설정을 위한 `from`, `to` 파라미터 추가 정의.
  - **수정 파일**:
    - `artifacts/current/openapi_draft.yaml` (before: `501837393406449852eab8feee52dc8beed37beffdb63333651d8a060c39492d`, after: `ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0`)
  - **근거**: custom 기간 조회를 정상 작동시키기 위해 누락되었던 query parameter를 계약 규격에 보강합니다.

- **`group_openapi_enum_addition`**:
  - **적용 내용**: `openapi_draft.yaml` 의 `AdminReportResponse` 및 `UpdateAdminReportRequest` 내 `actionType` 필드에 DB check 제약조건에 상응하는 enum 제약 조건 기재.
  - **수정 파일**:
    - `artifacts/current/openapi_draft.yaml` (before: `501837393406449852eab8feee52dc8beed37beffdb63333651d8a060c39492d`, after: `ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0`)
  - **근거**: DB 스키마와 API Schema의 enum 범위를 완전히 동기화하여 유효하지 않은 입력 전달에 따른 DB insert 에러를 차단합니다.

## 승인 대기
- **`group_db_run_reports_count`**:
  - **승인 필요 이유**: 데이터베이스 물리 스키마(테이블 컬럼)를 직접 변경하며, 기획에 캐싱 필드를 새로 추가하는 사항이므로 시스템 설계 및 DB 영향도 관리를 위해 사람의 승인이 필요합니다.
  - **영향 영역**: `db`, `system_design`
  - **제안 요약**: `repositories` 테이블 및 DDL 스키마에 `run_reports_count` integer NOT NULL DEFAULT 0 컬럼을 추가 명세 및 추가 정의합니다.

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_db_run_reports_count",
      "suggestion_ids": ["fix_001"],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "데이터베이스 물리 테이블(repositories)의 컬럼 추가는 DB/API 변경에 해당하여 사람의 명시적 승인이 요구됩니다. 따라서 적용을 유보하고 승인 대기 상태로 기록합니다.",
      "approval_summary": "수정이 보류되었습니다. 사람의 승인 후 prepare-approved-fix 과정을 거쳐 적용될 수 있습니다.",
      "questions": []
    },
    {
      "change_group_id": "group_api_dto_completion",
      "suggestion_ids": ["fix_002"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/API_SPEC.md",
          "before_sha256": "33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2",
          "after_sha256": "0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388"
        }
      ],
      "rationale": "API 명세에 누락되었던 11종의 요청/응답 DTO 테이블 정의를 추가하여 충분성을 확보하였습니다.",
      "approval_summary": "",
      "questions": []
    },
    {
      "change_group_id": "group_api_spec_consistency",
      "suggestion_ids": ["fix_003", "fix_005"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/API_SPEC.md",
          "before_sha256": "33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2",
          "after_sha256": "0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388"
        }
      ],
      "rationale": "트렌드 버킷 조회 API의 Response Body 타입을 TrendBucketsResponse 로 정정하고, ReportResponse DTO status 설명 내의 SUBMITTED를 PENDING으로 변경하여 명세서 간 일치성을 보완했습니다.",
      "approval_summary": "",
      "questions": []
    },
    {
      "change_group_id": "group_openapi_param_addition",
      "suggestion_ids": ["fix_004"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/openapi_draft.yaml",
          "before_sha256": "501837393406449852eab8feee52dc8beed37beffdb63333651d8a060c39492d",
          "after_sha256": "ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0"
        }
      ],
      "rationale": "custom 기간 조회를 위한 from, to 파라미터를 openapi_draft.yaml GET /api/repositories에 추가 정의했습니다.",
      "approval_summary": "",
      "questions": []
    },
    {
      "change_group_id": "group_openapi_enum_addition",
      "suggestion_ids": ["fix_006"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/openapi_draft.yaml",
          "before_sha256": "501837393406449852eab8feee52dc8beed37beffdb63333651d8a060c39492d",
          "after_sha256": "ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0"
        }
      ],
      "rationale": "AdminReportResponse 및 UpdateAdminReportRequest의 actionType 필드에 DB check 제약조건에 상응하는 enum 값을 적용했습니다.",
      "approval_summary": "",
      "questions": []
    }
  ]
}
```
