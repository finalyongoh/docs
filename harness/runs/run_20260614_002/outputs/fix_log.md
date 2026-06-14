# AgentHub 산출물 문서 수정 결과서 (Fix Log)

- **실행 ID**: `run_20260614_002`

본 보고서는 `fix_packet.md`에 기재된 수정안 중 자동 반영 대상(`auto_fix`)을 산출물에 반영하고, 기획 결정이 필요한 사항(`question_required`)을 정리한 보고서입니다.

---

## 1. 수정 자동 반영 결과 (`auto_applied`)

아래 항목은 기획 및 데이터베이스 명세 기준이 명확하여, 산출물 파일(`artifacts/current/*.md`, `*.yaml`)에 자동으로 반영을 완료하였습니다.

| 수정 그룹 ID | 관련 수정 ID | 대상 파일 | 수정 내용 요약 |
| :--- | :--- | :--- | :--- |
| **group_collection_jobs_schema** | `fix_001` | `DB_SCHEMA.md` | `job_type` enum 값을 `COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS`로 수정 |
| **group_notifications_schema** | `fix_002` | `DB_SCHEMA.md` | `notification_type` enum 값을 `RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM`으로 수정 |
| **group_risk_schema** | `fix_003` | `openapi_draft.yaml` | `RiskSignalDto.severity`를 `Critical, Major, Minor, Suggestion`으로 통일 |
| **group_analysis_status_schema** | `fix_004` | `openapi_draft.yaml` | `AnalysisStatus` enum에 `not_requested` 추가 |
| **group_agent_type_schema** | `fix_005` | `openapi_draft.yaml` | `AgentType` enum에 `Unknown` 추가 |
| **group_users_schema** | `fix_006` | `openapi_draft.yaml` | `UserResponse.status` enum을 `ACTIVE, WITHDRAWN, SUSPENDED`로 변경 |
| **group_reports_schema** | `fix_007`, `fix_008` | `DB_SCHEMA.md`<br>`openapi_draft.yaml` | 신고 대상(`target_type`)을 `POST, COMMENT...`로 단일화 및 신고 사유에 `OFF_TOPIC` 추가 |
| **group_repositories_schema** | `fix_009` | `DB_SCHEMA.md` | `repositories` 테이블 컬럼 명세에 `stars_7d` 행 추가 보강 |
| **group_visibility_status_schema** | `fix_011` | `openapi_draft.yaml` | `visibilityStatus` enum 값을 `VISIBLE, HIDDEN, EXCLUDED`로 수정 |

---

## 2. 사용자 기획 피드백/의사결정 필요 사항 (`question_pending`)

아래 항목은 제품의 범위 및 우선순위 계획과 연계되어 시스템 에이전트가 임의로 판단하기 어려우므로, 기획 의사결정을 위해 대기 중인 항목입니다.

### [group_mvp_scope_alignment] 자유게시판 및 관심 알림 기능의 MVP 범위 충돌
- **관련 수정 ID**: `fix_010`
- **대상 파일**: `시스템정의서.md` (11.2 MVP 포함 방향)
- **질문 내용**:
  - `시스템정의서.md` 11.2절은 자유게시판과 관심 알림을 MVP 포함 방향으로 기재하고 있으나, `MVP_SCOPE.md`에서는 이를 후순위(Phase 3 및 Phase 4)로 지목하여 MVP에서 제외하고 있습니다.
  - **[질문]** 자유게시판(F13) 및 알림(F12) 기능을 초기 MVP(Phase 1~2) 범위에서 명시적으로 제외하고 후속 Phase 확장 대상으로 설계 문서를 정리하는 것이 기획 의도에 부합하는지 확인해 주세요.
- **수정 대안 제안**:
  - 만약 제외가 타당하다면, `시스템정의서.md` 11.2절에서 해당 항목을 삭제하고 후순위 이관 주석을 기재할 계획입니다.
