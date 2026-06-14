# AgentHub 산출물 문서 재검토 결과서 (Recheck Result)

- **실행 ID**: `run_20260614_002`

본 결과서는 이전 리뷰 단계에서 발행된 총 11개의 이슈에 대하여, 문서 수정 및 사용자 피드백 반영 완료 후의 해결 상태를 검증한 보고서입니다.

---

## 1. 종합 검증 요약

* **총 검토 이슈**: 11개
* **해결됨 (`resolved`)**: 10개
* **미해결 (`unresolved`)**: 1개 (기획 조율 보류)

| 이슈 ID | 검증 상태 | 기존 재검토 조건 | 검증 발견 사실 및 판단 근거 |
| :--- | :--- | :--- | :--- |
| **issue_001** | resolved | `job_type`이 COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS로 일치할 것 | `DB_SCHEMA.md` L613 행의 값이 해당 Enum으로 수정되었음을 확인함. |
| **issue_002** | resolved | `notifications.type`이 RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM으로 일치할 것 | `DB_SCHEMA.md` L607 행의 값이 해당 Enum으로 수정되었음을 확인함. |
| **issue_003** | resolved | severity enum 정의가 Critical, Major, Minor, Suggestion으로 일치할 것 | `openapi_draft.yaml` L1370의 severity enum이 해당 값들로 교정 완료됨. |
| **issue_004** | resolved | OpenAPI AnalysisStatus에 `not_requested`가 포함될 것 | `openapi_draft.yaml` L1076의 enum 명세에 not_requested가 성공적으로 주입됨. |
| **issue_005** | resolved | OpenAPI AgentType에 `Unknown`이 포함될 것 | `openapi_draft.yaml` L1070의 enum 명세에 Unknown이 성공적으로 주입됨. |
| **issue_006** | resolved | UserResponse.status enum이 ACTIVE, WITHDRAWN, SUSPENDED로 일치할 것 | `openapi_draft.yaml` L1137의 status enum이 DB 명세 수준으로 교정 완료됨. |
| **issue_007** | resolved | 신고 대상 target_type이 POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM으로 일치할 것 | `DB_SCHEMA.md` 및 `openapi_draft.yaml` 모두 해당 리소스 종류로 일치화됨. |
| **issue_008** | resolved | OpenAPI ReportReasonType에 `OFF_TOPIC`이 포함될 것 | `openapi_draft.yaml` L1085의 enum 명세에 OFF_TOPIC이 성공적으로 보완됨. |
| **issue_009** | resolved | DB_SCHEMA.md repositories 테이블에 `stars_7d` 컬럼이 추가될 것 | `DB_SCHEMA.md` L266 하위에 stars_7d 물리 컬럼 명세 행이 보강됨. |
| **issue_010** | unresolved | 시스템정의서 MVP 범위와 MVP_SCOPE.md MVP 정의가 완벽히 얼라인될 것 | [기획 반려] 제외 제안이 사용자 피드백에 의해 기각되었으나, 여전히 두 문서 간 우선순위 매핑 충돌이 존재함. (하단 상세 기술) |
| **issue_011** | resolved | visibilityStatus enum이 VISIBLE, HIDDEN, EXCLUDED로 일치될 것 | `openapi_draft.yaml` 내 Request 및 Response 모델의 enum이 DB 스펙으로 통일됨. |

---

## 2. 미해결 이슈 상세 분석 및 후속 조치 가이드

### [issue_010] 자유게시판 및 관심 레포지토리 알림 기능의 MVP 범위 충돌
- **검증 상태**: 미해결 (`unresolved`)
- **이전 재검토 조건**: `시스템정의서.md`의 11.2 MVP 포함 방향에 기재된 기능 범위와 `MVP_SCOPE.md`의 MVP 핵심 정의가 완벽히 얼라인될 것.
- **검증 발견 사실**: 
  - 자유게시판 및 알림 기능을 MVP에서 제외하고 Phase 3~4로 연기하도록 설명 문구를 보정하는 수정 제안(`fix_010`)은 사용자 피드백("빨리 구현이 필요하다")에 의하여 기각(`rejected`)되었습니다.
  - 이에 따라 원본 문서들의 임의 조정을 중단하고 수정안을 반려 처리하였습니다.
- **판단 근거**:
  - 제외 수정안이 기각되었기 때문에 기획서 임의 제외 수정은 방지되었으나, 여전히 `시스템정의서.md`(MVP 포함)와 `MVP_SCOPE.md`(Phase 3~4 분류) 간의 마일스톤 정합성이 어긋나 있는 모순 상태는 그대로 존치 중입니다.
- **후속 요구 조치 (Action Required)**:
  - 기획 의도를 충실히 맞추기 위해, 향후 **`MVP_SCOPE.md`** 내에서 해당 기능들(F12 관심 알림, F13 자유게시판 등)의 릴리즈 배포 일정을 **Phase 1~2(초기 MVP 범위)로 앞당겨 조정하는 별도의 기획 보정 마이그레이션이 필요**합니다.
