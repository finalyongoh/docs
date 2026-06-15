# Fix 적용 기록: run_20260615_002

## 자동 적용
- **`group_api_compare_dto_consistency`**:
  - **적용 내용**: `openapi_draft.yaml`에 `RepositoryCompareItem` 스키마를 신설하고 `RepositoryCompareResponse`가 이를 참조하도록 스키마를 맞췄으며, `API_SPEC.md` 7절 주요 DTO 정의에 `RepositoryCompareRequest`/`Response` DTO 테이블을 추가 보완함.
  - **수정 파일**:
    - `artifacts/current/openapi_draft.yaml` (before: `ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0`, after: `01780ff0157de8d7be84ae00be1300a692319b6671727057f09b04e9d9e29824`)
    - `artifacts/current/API_SPEC.md` (before: `0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388`, after: `d2d5cca98177939c96351571a0035b7833a262c4afc5463d17c74dc33ece9e6a`)
  - **근거**: 비교 API의 응답 구조에 대한 두 문서 간 상이한 스펙을 비교용 경량 DTO를 정의함으로써 일치시켰습니다.

- **`group_api_spec_consistency`**:
  - **적용 내용**: `API_SPEC.md` 내의 여러 DTO 정의에서 타 문서 스펙과 일치하지 않던 enum 명세(visibilityStatus의 PUBLIC->VISIBLE/EXCLUDED, agentType 내 Unknown 누락, severity 내 low/medium/high->Critical/Major/Minor/Suggestion, status 내 PARTIAL_SUCCESS 누락)를 보정 및 추가함.
  - **수정 파일**:
    - `artifacts/current/API_SPEC.md` (before: `0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388`, after: `d2d5cca98177939c96351571a0035b7833a262c4afc5463d17c74dc33ece9e6a`)
  - **근거**: DB 제약조건 및 OpenAPI YAML 명세서 표준에 맞게 DTO enum 설명서들의 오기를 바로잡아 정합성을 확보했습니다.

## 승인 대기
- **`group_report_target_type_refactoring`**:
  - **승인 필요 이유**: 신고 대상 분류인 target_type에 FREE_POST와 REPOSITORY_POST 구분을 적용하는 것은 DB 스키마 구조(chk_reports_target_type 제약 조건) 및 OpenAPI 사양을 변경하는 것과 연관되므로 제품 설계 및 DB 영향도 관리를 위해 사람의 승인이 필요합니다.
  - **영향 영역**: `db`, `api`, `system_design`
  - **제안 요약**: reports 테이블의 chk_reports_target_type 제약조건, DB_SCHEMA.md 내 reports target_type 설명 및 openapi_draft.yaml의 ReportTargetType enum 내 'POST' 값을 제거하고 'FREE_POST', 'REPOSITORY_POST'로 세분화하여 대체합니다.

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_report_target_type_refactoring",
      "suggestion_ids": ["fix_001"],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "신고 대상 분류인 target_type에 FREE_POST와 REPOSITORY_POST 구분을 적용하는 것은 DB 스키마 구조(chk_reports_target_type 제약 조건) 및 OpenAPI 사양을 변경하는 것과 연관되므로 사람의 명시적 승인이 요구됩니다. 따라서 적용을 유보하고 승인 대기 상태로 기록합니다.",
      "approval_summary": "수정이 보류되었습니다. 사람의 승인 후 prepare-approved-fix 과정을 거쳐 적용될 수 있습니다.",
      "questions": []
    },
    {
      "change_group_id": "group_api_compare_dto_consistency",
      "suggestion_ids": ["fix_002"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/openapi_draft.yaml",
          "before_sha256": "ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0",
          "after_sha256": "01780ff0157de8d7be84ae00be1300a692319b6671727057f09b04e9d9e29824"
        },
        {
          "path": "artifacts/current/API_SPEC.md",
          "before_sha256": "0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388",
          "after_sha256": "d2d5cca98177939c96351571a0035b7833a262c4afc5463d17c74dc33ece9e6a"
        }
      ],
      "rationale": "openapi_draft.yaml 에 RepositoryCompareItem 스키마를 신설하고 RepositoryCompareResponse가 이를 참조하도록 스펙을 일치시켰으며, API_SPEC.md의 주요 DTO 정의에 RepositoryCompare DTO 정의 테이블을 추가 보강하여 정합성을 일치시켰습니다.",
      "approval_summary": "",
      "questions": []
    },
    {
      "change_group_id": "group_api_spec_consistency",
      "suggestion_ids": ["fix_003", "fix_004", "fix_005", "fix_006"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/API_SPEC.md",
          "before_sha256": "0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388",
          "after_sha256": "d2d5cca98177939c96351571a0035b7833a262c4afc5463d17c74dc33ece9e6a"
        }
      ],
      "rationale": "API_SPEC.md의 RepositoryDetailResponse 내 visibilityStatus, RepositoryListItem 및 RepositoryAnalysisResponse 내 agentType, RiskSignalDto 내 severity, BatchJobResponse 내 status의 enum 값을 타 문서 사양 표준에 맞추어 보정하고 누락된 상태를 추가하여 정합성을 일치시켰습니다.",
      "approval_summary": "",
      "questions": []
    }
  ]
}
```
