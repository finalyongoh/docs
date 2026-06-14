# AgentHub 산출물 문서 수정 계획서 (Fix Plan)

- **실행 ID**: `run_20260614_002`

본 문서는 `review_result.md`에 명세된 불일치 이슈들을 해결하기 위해, 원문의 기획 의도를 보존하면서 적용해야 하는 **최소 변경 수정안**을 정의합니다.

---

## 1. 수정 그룹 목록 및 위험도 분류

- **Group 1: collection_jobs 스케줄/배치 스펙 동기화**
  - 대상 수정: `fix_001`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`
- **Group 2: 알림(notifications) 스키마 정합성 정정**
  - 대상 수정: `fix_002`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`
- **Group 3: 위험 요소 심각도(severity) API 스펙 동기화**
  - 대상 수정: `fix_003`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`, `api`
- **Group 4: 2차 분석 상태 및 에이전트 분류 Unknown 추가**
  - 대상 수정: `fix_004`, `fix_005`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`, `api`
- **Group 5: 사용자 상태 status 매핑 정정**
  - 대상 수정: `fix_006`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`, `api`
- **Group 6: 신고 대상 리소스 및 사유 유형 일관성 확보**
  - 대상 수정: `fix_007`, `fix_008`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`, `api`
- **Group 7: repositories 테이블의 stars_7d 물리 컬럼 기술 보강**
  - 대상 수정: `fix_009`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`
- **Group 8: MVP 범위 기획 불일치 조율**
  - 대상 수정: `fix_010`
  - 위험도: `question_required` (기획 의사결정 필요)
  - 영향 영역: `mvp`, `product_scope`
- **Group 9: 카드 노출 상태 스펙 정합화**
  - 대상 수정: `fix_011`
  - 위험도: `auto_fix`
  - 영향 영역: `docs_only`, `api`

---

## 2. 상세 수정 계획 및 코드/마크다운 스니펫

### [fix_001] collection_jobs.job_type의 허용 값 불일치 수정
- **대상**: `DB_SCHEMA.md` > 6.2 상태값 후보
- **수정안**: DB_SCHEMA.md의 job_type 값을 실제 SQL 및 OpenAPI에 지정된 COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS로 수정합니다.

```diff
- | job_type | REPOSITORY_COLLECTION, SUMMARY_GENERATION, ANALYSIS_QUEUE, ANALYSIS_WORKER, REPORT_GENERATION, NOTIFICATION_DISPATCH | collection_jobs.job_type |
+ | job_type | COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS | collection_jobs.job_type |
```

### [fix_002] notifications 테이블의 알림 타입(type) Enum 불일치 수정
- **대상**: `DB_SCHEMA.md` > 6.2 상태값 후보
- **수정안**: DB_SCHEMA.md의 notification_type 값을 SQL DDL 명세에 따라 RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM으로 수정합니다.

```diff
- | notification_type | RELEASE_CREATED, STAR_SPIKE, REANALYSIS_NEEDED, REPORT_PUBLISHED, ADMIN_NOTICE | notifications.type |
+ | notification_type | RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM | notifications.type |
```

### [fix_003] 위험 요소 심각도(severity) 값의 불일치 수정
- **대상**: `openapi_draft.yaml` > components > schemas > RiskSignalDto
- **수정안**: API의 severity enum 명세를 DB 물리 명세인 Critical, Major, Minor, Suggestion으로 변경합니다.

```diff
        severity:
          type: string
-         enum: [low, medium, high, unknown]
+         enum: [Critical, Major, Minor, Suggestion]
```

### [fix_004] AnalysisStatus enum 내 not_requested 상태 보완
- **대상**: `openapi_draft.yaml` > components > schemas > AnalysisStatus
- **수정안**: 신규 수집 후 미분석 상태를 표현하기 위해 enum 명세에 not_requested를 추가합니다.

```diff
    AnalysisStatus:
      type: string
      enum:
+       - not_requested
        - queued
        - running
        - completed
        - insufficient_evidence
        - uncertain_classification
        - failed
        - reanalysis_needed
```

### [fix_005] AgentType enum 내 Unknown 상태 보완
- **대상**: `openapi_draft.yaml` > components > schemas > AgentType
- **수정안**: DB 물리 스펙과 정합성을 위해 Unknown 타입을 enum 목록에 보완합니다.

```diff
    AgentType:
      type: string
-     enum: [MCP, Skill, Eval, ToolUse, Framework, Other]
+     enum: [MCP, Skill, Eval, ToolUse, Framework, Other, Unknown]
```

### [fix_006] 사용자 상태 status 매핑 정정
- **대상**: `openapi_draft.yaml` > components > schemas > UserResponse
- **수정안**: DB 명세(ACTIVE, WITHDRAWN, SUSPENDED)에 맞춰 UserResponse.status enum을 수정합니다.

```diff
        status:
          type: string
-         enum: [ACTIVE, BLOCKED, DELETED]
+         enum: [ACTIVE, WITHDRAWN, SUSPENDED]
```

### [fix_007] 신고 대상 유형(target_type) 다자간 불일치 수정
- **대상**: `DB_SCHEMA.md` > 6.2 상태값 후보 & `openapi_draft.yaml` > ReportTargetType
- **수정안**: 신고 대상을 DDL 스크립트 스펙(POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM)으로 통일합니다.

```diff (DB_SCHEMA.md)
- | report_target_type | FREE_POST, REPOSITORY_POST, COMMENT, REPOSITORY, ANALYSIS, USER, SYSTEM | reports.target_type |
+ | report_target_type | POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | reports.target_type |
```

```diff (openapi_draft.yaml)
    ReportTargetType:
      type: string
-     enum: [POST, COMMENT, ANALYSIS, REPOSITORY_CARD]
+     enum: [POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM]
```

### [fix_008] 신고 사유 유형(reason_type)의 OFF_TOPIC 값 누락 수정
- **대상**: `openapi_draft.yaml` > components > schemas > ReportReasonType
- **수정안**: DDL과 스키마 명세에 명기된 OFF_TOPIC 사유를 OpenAPI에 추가합니다.

```diff
    ReportReasonType:
      type: string
-     enum: [ABUSE, SPAM, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER]
+     enum: [ABUSE, SPAM, OFF_TOPIC, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER]
```

### [fix_009] repositories 테이블의 stars_7d 물리 컬럼 기술 보강
- **대상**: `DB_SCHEMA.md` > 5.3 repositories
- **수정안**: 명세서에서 빠졌던 `stars_7d` 행을 repositories 컬럼 목록에 추가 보강합니다.

```diff
  | forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |
+ | stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |
  | open_issues_count | integer | N | 0 | 최신 open issue 수 캐시 | `[추정]` |
```

### [fix_010] 자유게시판 및 관심 레포지토리 알림 기능의 MVP 범위 충돌 조율
- **대상**: `시스템정의서.md` > 11.2 MVP 포함 방향
- **수정안**: [의사결정 필요] 후순위인 자유게시판 및 알림 기능을 MVP 포함 범위에서 제외하여 Phase 3~4 이관 주석을 추가합니다.

```diff
  - 비로그인/로그인/관리자 역할 구분
- - 관심 레포지토리 변경 알림 기능 (북마크한 레포지토리의 업데이트, release 등 감지 및 알림)
- - 자유게시판 기능 (AI/Agent 관련 자유 주제의 게시글 및 댓글 작성)
+ * 관심 레포지토리 변경 알림 기능 및 자유게시판 기능은 초기 MVP(Phase 1~2) 범위에서 제외하며, 관심 관리(Phase 3) 및 커뮤니티/관리자(Phase 4) 확장 단계에서 순차 적용한다.
```

### [fix_011] 카드 노출 상태 스펙 정합화
- **대상**: `openapi_draft.yaml` > components > schemas > UpdateRepositoryVisibilityRequest & RepositoryDetailResponse.visibilityStatus
- **수정안**: visibilityStatus의 상태 enum 값을 DB 스펙(VISIBLE, HIDDEN, EXCLUDED)으로 변경합니다.

```diff (UpdateRepositoryVisibilityRequest)
    UpdateRepositoryVisibilityRequest:
      type: object
      required: [visibilityStatus, reason]
      properties:
        visibilityStatus:
          type: string
-         enum: [PUBLIC, HIDDEN]
+         enum: [VISIBLE, HIDDEN, EXCLUDED]
```

```diff (RepositoryDetailResponse)
        visibilityStatus:
          type: string
-         enum: [PUBLIC, HIDDEN]
+         enum: [VISIBLE, HIDDEN, EXCLUDED]
```
