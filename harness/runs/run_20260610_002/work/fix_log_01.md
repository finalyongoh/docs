# Fix 적용 기록: run_20260610_002

## 자동 적용
- **`group_db_schema`**:
  - **적용 내용**: repository_summaries 및 repository_analyses 테이블 status ENUM 허용값 명세 보완
  - **수정 파일**:
    - `artifacts/current/시스템설계서.md` (before: `d4a73f...`, after: `3069c5...`)
  - **근거**: 요구사항 및 유즈케이스 상의 구체적 상태 모델을 DB 스펙 명세에 추가하여 설계 일관성 확보

## 승인 대기
- **`group_api_schema`**:
  - **승인 필요 이유**: 레포지토리 상세조회 API Response 스키마 변경 및 상태 모델의 소문자 통일을 포함하여 아키텍처/인터페이스 조정이 수반됨
  - **영향 영역**: `system_design`, `api`
  - **제안 요약**: GET /repositories/{id} Response JSON 스키마를 summary와 analysis 객체로 분리 정의하고 상태값 예시를 소문자로 통일

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_db_schema",
      "suggestion_ids": [
        "fix_006"
      ],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/시스템설계서.md",
          "before_sha256": "d4a73f76f4a31dc75132e3733f178dcd820b95cde90a45998a311bd9b48a42f5",
          "after_sha256": "3069c5d2f1e2efddf48a4cd8cc212dc1604d347db7f5f71f9a1aac4b897613d8"
        }
      ],
      "rationale": "repository_summaries 및 repository_analyses 테이블 정의 비고란에 구체적인 status ENUM 스펙 값을 텍스트로 명기하여 설계서 상의 모호성을 제거하고 구현 일치성을 확보함."
    },
    {
      "change_group_id": "group_api_schema",
      "suggestion_ids": [
        "fix_005"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "레포지토리 상세조회 Response JSON 스키마를 1차 요약 및 2차 분석 객체로 명확히 분해 및 정렬하는 변경은 API 설계 스펙 조정이 수반되므로 수동 적용을 보류하고 관리자 승인을 요청함."
    }
  ]
}
```
