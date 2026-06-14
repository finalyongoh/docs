# Fix Packet: run_20260614_002

## Agent Task
Apply auto_fix suggestions to artifacts/current/*.md. Do not apply approval_required or question_required changes; write proposals/questions for them. Work only in `artifacts/current/`. Do not edit root docs, criteria, prompts, or harness rules. Do not mark issues resolved.

## Mode
auto-and-proposal

## Current Artifact Hashes
```json
[
  {
    "name": "시스템정의서.md",
    "path": "artifacts/current/시스템정의서.md",
    "sha256": "622bd4ee690afefd91079e0b77fb0900840c95d9cbf49dd58af96fe9c6666725"
  },
  {
    "name": "요구사항정의서.md",
    "path": "artifacts/current/요구사항정의서.md",
    "sha256": "2d7038567bb3823108e9457bf0e1d186080563e721150ab4255864169464a77d"
  },
  {
    "name": "유즈케이스.md",
    "path": "artifacts/current/유즈케이스.md",
    "sha256": "ef189f83e03325e35dd50902fd1369b1c948ca5b27a62d0239b226d12f78f996"
  },
  {
    "name": "시스템설계서.md",
    "path": "artifacts/current/시스템설계서.md",
    "sha256": "a97d4e223448d761a75813238f9fc2e13aa21a52b289761fd3ce8272054fd29f"
  },
  {
    "name": "MVP_SCOPE.md",
    "path": "artifacts/current/MVP_SCOPE.md",
    "sha256": "1ca921b2257f681ee7145f88901bc4e8baa3e195819127c6df213919ecdcd148"
  },
  {
    "name": "DB_SCHEMA.md",
    "path": "artifacts/current/DB_SCHEMA.md",
    "sha256": "b4722fe97bdcd2a0dbf2403d84ec92192d71495d68d7aef5cabb98a4eb677514"
  },
  {
    "name": "API_SPEC.md",
    "path": "artifacts/current/API_SPEC.md",
    "sha256": "158eb53d67b49406ab7cfc5efa1a8b716aba679370c5b2810a86d12ab38e63da"
  },
  {
    "name": "AI_ANALYSIS_SPEC.md",
    "path": "artifacts/current/AI_ANALYSIS_SPEC.md",
    "sha256": "831245e57ca2563068fe6389cf258ebd62586cb8e137b3bde1fca9e8b8393268"
  },
  {
    "name": "openapi_draft.yaml",
    "path": "artifacts/current/openapi_draft.yaml",
    "sha256": "5f3cf9bd9c6e8f09b132b84d45a198a5e9cd48b5d2fdb41e19dc9d1994617d3d"
  },
  {
    "name": "schema_draft.sql",
    "path": "artifacts/current/schema_draft.sql",
    "sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
  }
]
```

## Fix Plan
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


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "DB_SCHEMA.md > 6.2 상태값 후보",
    "change_type": "명확화",
    "proposed_change": "DB_SCHEMA.md의 job_type 값을 schema_draft.sql에 맞춰 COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS로 수정",
    "example": "[수정 전]\\n| job_type | REPOSITORY_COLLECTION, SUMMARY_GENERATION, ANALYSIS_QUEUE, ANALYSIS_WORKER, REPORT_GENERATION, NOTIFICATION_DISPATCH | collection_jobs.job_type |\\n\\n[수정 후]\\n| job_type | COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS | collection_jobs.job_type |",
    "rationale": "실제 데이터베이스와 OpenAPI 스펙에서 사용하는 간결한 Enum 값을 문서에도 동일하게 정의함.",
    "expected_effect": "DB와 문서 형상 간 정합성 확보로 배치 작업 상태 로깅 기능의 개발 혼란 제거.",
    "recheck_condition": "DB_SCHEMA.md L613 행의 job_type 허용 값이 COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS로 수정되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_collection_jobs_schema",
    "risk_reason": "문서 내부 근거에 입각하여 schema_draft.sql에 맞춰 용어 정합성을 확보하는 단순 수정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "DB_SCHEMA.md > 6.2 상태값 후보",
    "change_type": "명확화",
    "proposed_change": "DB_SCHEMA.md의 notification_type 값을 schema_draft.sql에 맞춰 RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM으로 수정",
    "example": "[수정 전]\\n| notification_type | RELEASE_CREATED, STAR_SPIKE, REANALYSIS_NEEDED, REPORT_PUBLISHED, ADMIN_NOTICE | notifications.type |\\n\\n[수정 후]\\n| notification_type | RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM | notifications.type |",
    "rationale": "SQL DDL에 적용된 타입 명세에 맞추어 스키마 정의 문서의 값을 일치시킴.",
    "expected_effect": "알림 데이터 적재 및 API 응답 스펙의 불일치 원인을 근본적으로 해결.",
    "recheck_condition": "DB_SCHEMA.md L607 행의 notification_type 값이 RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM으로 변경되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_notifications_schema",
    "risk_reason": "SQL 스펙에 따른 문서 정합성 보정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "openapi_draft.yaml > components > schemas > RiskSignalDto",
    "change_type": "명확화",
    "proposed_change": "openapi_draft.yaml의 RiskSignalDto.severity enum 정의를 Critical, Major, Minor, Suggestion으로 수정",
    "example": "[수정 전]\\n        severity:\\n          type: string\\n          enum: [low, medium, high, unknown]\\n\\n[수정 후]\\n        severity:\\n          type: string\\n          enum: [Critical, Major, Minor, Suggestion]",
    "rationale": "DB 스키마 명세서와 SQL 제약 조건에 이미 맞춰진 값으로 OpenAPI 명세를 수정하여 정합성을 일치시킴.",
    "expected_effect": "프론트엔드와 백엔드 간의 위험 요소 심각도 데이터 직렬화 에러 예방 및 UI 렌더링 일관성 확보.",
    "recheck_condition": "openapi_draft.yaml 파일 내 RiskSignalDto.severity의 enum 값이 Critical, Major, Minor, Suggestion으로 일치하는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_risk_schema",
    "risk_reason": "DB 정의 문서와 DDL 기준에 맞추어 API 명세를 정합화하는 단순 수정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "openapi_draft.yaml > components > schemas > AnalysisStatus",
    "change_type": "추가",
    "proposed_change": "openapi_draft.yaml의 AnalysisStatus enum에 not_requested를 추가",
    "example": "[수정 전]\\n    AnalysisStatus:\\n      type: string\\n      enum: [queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed]\\n\\n[수정 후]\\n    AnalysisStatus:\\n      type: string\\n      enum: [not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed]",
    "rationale": "분석 대기 전의 최초 기본 상태인 not_requested를 OpenAPI 스펙에 추가하여 데이터 직렬화 에러를 수정함.",
    "expected_effect": "신규 수집 상태의 레포지토리에 대한 API 응답 파싱 에러 방지.",
    "recheck_condition": "openapi_draft.yaml 파일 L1076 부근의 AnalysisStatus enum에 not_requested가 명시되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_analysis_status_schema",
    "risk_reason": "도메인 설계 및 DB에 기정의된 필수 상태를 OpenAPI에 매칭하는 정합성 보정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "openapi_draft.yaml > components > schemas > AgentType",
    "change_type": "추가",
    "proposed_change": "openapi_draft.yaml의 AgentType enum에 Unknown을 추가",
    "example": "[수정 전]\\n    AgentType:\\n      type: string\\n      enum: [MCP, Skill, Eval, ToolUse, Framework, Other]\\n\\n[수정 후]\\n    AgentType:\\n      type: string\\n      enum: [MCP, Skill, Eval, ToolUse, Framework, Other, Unknown]",
    "rationale": "DB 스키마 명세 및 제약조건에 선언된 Unknown 상태를 API 스펙에도 동일하게 적용하여 직렬화 예외를 방지함.",
    "expected_effect": "분류 미완료/분류 불가 상태인 레포지토리에 대한 API 응답 안정성 확보.",
    "recheck_condition": "openapi_draft.yaml 파일 L1070 부근의 AgentType enum에 Unknown이 추가되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_agent_type_schema",
    "risk_reason": "DB 명세 정합성 보정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "openapi_draft.yaml > components > schemas > UserResponse",
    "change_type": "명확화",
    "proposed_change": "openapi_draft.yaml의 UserResponse 내 status enum을 ACTIVE, WITHDRAWN, SUSPENDED로 변경",
    "example": "[수정 전]\\n        status:\\n          type: string\\n          enum: [ACTIVE, BLOCKED, DELETED]\\n\\n[수정 후]\\n        status:\\n          type: string\\n          enum: [ACTIVE, WITHDRAWN, SUSPENDED]",
    "rationale": "사용자 계정 상태에 대한 DB 물리 모델 명세에 맞추어 API 상의 enum 스키마를 정합화함.",
    "expected_effect": "탈퇴 및 정지 회원의 상태 관리 기능 개발 시 데이터 무결성 불일치 원인 차단.",
    "recheck_condition": "openapi_draft.yaml 파일 L1137 부근의 UserResponse.status enum에 WITHDRAWN, SUSPENDED가 반영되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_users_schema",
    "risk_reason": "DB 명세에 준거하여 API 명세를 맞추는 용어 정합성 정정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_007",
    "linked_issue_id": "issue_007",
    "target_artifact": "DB_SCHEMA.md > 6.2 상태값 후보 및 openapi_draft.yaml > ReportTargetType",
    "change_type": "명확화",
    "proposed_change": "DB_SCHEMA.md와 openapi_draft.yaml의 신고 대상 유형을 schema_draft.sql에 정의된 POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM으로 통일",
    "example": "[수정 전 (DB_SCHEMA.md)]\\n| report_target_type | FREE_POST, REPOSITORY_POST, COMMENT, REPOSITORY, ANALYSIS, USER, SYSTEM | reports.target_type |\\n\\n[수정 후 (DB_SCHEMA.md)]\\n| report_target_type | POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | reports.target_type |\\n\\n[수정 전 (openapi_draft.yaml)]\\n    ReportTargetType:\\n      type: string\\n      enum: [POST, COMMENT, ANALYSIS, REPOSITORY_CARD]\\n\\n[수정 후 (openapi_draft.yaml)]\\n    ReportTargetType:\\n      type: string\\n      enum: [POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM]",
    "rationale": "SQL DDL의 스펙에 맞추어 신고 가능한 리소스 대상을 스키마 정의서와 API 명세에도 동일하게 매핑함.",
    "expected_effect": "신고 접수 API와 데이터베이스 저장 로직 간의 대상 식별자 호환성 예외 완벽 해결.",
    "recheck_condition": "DB_SCHEMA.md L610의 report_target_type과 openapi_draft.yaml L1082의 ReportTargetType이 POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM으로 정의되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_reports_schema",
    "risk_reason": "SQL DDL 기준에 맞춰 DB_SCHEMA.md 및 API를 동기화하는 구조 정합성 수정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_008",
    "linked_issue_id": "issue_008",
    "target_artifact": "openapi_draft.yaml > components > schemas > ReportReasonType",
    "change_type": "추가",
    "proposed_change": "openapi_draft.yaml of ReportReasonType enum에 OFF_TOPIC을 추가",
    "example": "[수정 전]\\n    ReportReasonType:\\n      type: string\\n      enum: [ABUSE, SPAM, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER]\\n\\n[수정 후]\\n    ReportReasonType:\\n      type: string\\n      enum: [ABUSE, SPAM, OFF_TOPIC, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER]",
    "rationale": "SQL DDL(chk_reports_reason_type)에 선언된 OFF_TOPIC 제약 조건 값을 API 명세에도 누락 없이 정합화함.",
    "expected_effect": "커뮤니티 신고 기능 구현 시 주제 외 게시물 신고 경로의 오류 방지.",
    "recheck_condition": "openapi_draft.yaml 파일 L1085 부근 of ReportReasonType enum에 OFF_TOPIC이 정의되어 있는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_reports_schema",
    "risk_reason": "SQL 제약 조건에 맞춘 API 스펙 동기화이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_009",
    "linked_issue_id": "issue_009",
    "target_artifact": "DB_SCHEMA.md > 5.3 repositories",
    "change_type": "추가",
    "proposed_change": "DB_SCHEMA.md의 repositories 테이블 정의표에 stars_7d 컬럼 명세를 추가",
    "example": "[수정 전]\\n| forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |\\n| open_issues_count | integer | N | 0 | 최신 open issue 수 캐시 | `[추정]` |\\n\\n[수정 후]\\n| forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |\\n| stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |\\n| open_issues_count | integer | N | 0 | 최신 open issue 수 캐시 | `[추정]` |",
    "rationale": "SQL 스크립트에 반영된 stars_7d 물리 컬럼의 누락을 스키마 명세서에 추가하여 설계의 완결성을 확보함.",
    "expected_effect": "급상승 추천 버킷 및 정렬 로직 개발 시 스키마 불일치로 인한 오인지 방지.",
    "recheck_condition": "DB_SCHEMA.md 파일의 repositories 테이블 정의 영역에 stars_7d 행이 정상 삽입되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_repositories_schema",
    "risk_reason": "SQL DDL 기준을 문서에 보완하는 작업이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_010",
    "linked_issue_id": "issue_010",
    "target_artifact": "시스템정의서.md > 11. MVP 방향 > 11.2 MVP 포함 방향",
    "change_type": "검증 필요",
    "proposed_change": "시스템정의서.md의 11.2 절에서 후순위로 조정된 자유게시판 및 변경 알림 기능 등의 문구를 제거하거나 Phase 3~4 확장 대상으로 명확히 구분하여 기술",
    "example": "[수정 전]\\n- 최소 커뮤니티 신호 기능\\n- 비로그인/로그인/관리자 역할 구분\\n- 관심 레포지토리 변경 알림 기능 (북마크한 레포지토리의 업데이트, release 등 감지 및 알림)\\n- 자유게시판 기능 (AI/Agent 관련 자유 주제의 게시글 및 댓글 작성)\\n\\n[수정 후]\\n- 최소 커뮤니티 신호 기능\\n- 비로그인/로그인/관리자 역할 구분\\n* 관심 레포지토리 변경 알림 기능 및 자유게시판 기능은 초기 MVP(Phase 1~2) 범위에서 제외하며, 관심 관리(Phase 3) 및 커뮤니티/관리자(Phase 4) 확장 단계에서 순차 적용한다.",
    "rationale": "MVP_SCOPE.md 및 실제 구현 제약을 고려하여, 초기 MVP 단계에서 구현 불가능한 후순위 기능군을 MVP 정의서 상에서도 제외 처리함으로써 기획상의 충돌을 차단함.",
    "expected_effect": "초기 개발 착수 시 MVP 구현 타겟 범위를 명확히 싱크하여 프로젝트 관리 효율 증대.",
    "recheck_condition": "시스템정의서.md의 11.2 절에서 자유게시판 및 변경 알림 기능이 Phase 3~4 후순위 확장군으로 별도 분리/수정되었는지 확인.",
    "change_risk": "question_required",
    "change_group_id": "group_mvp_scope_alignment",
    "risk_reason": "제품 범위와 개발 일정에 직접적인 영향을 주며 기획자 및 사용자의 판단과 의사결정이 필요하므로 question_required로 분류함.",
    "affected_areas": [
      "mvp",
      "product_scope"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_011",
    "linked_issue_id": "issue_011",
    "target_artifact": "openapi_draft.yaml > components > schemas > UpdateRepositoryVisibilityRequest",
    "change_type": "명확화",
    "proposed_change": "openapi_draft.yaml의 UpdateRepositoryVisibilityRequest 및 RepositoryDetailResponse에서 visibilityStatus 값을 VISIBLE, HIDDEN, EXCLUDED로 수정",
    "example": "[수정 전]\\n    UpdateRepositoryVisibilityRequest:\\n      type: object\\n      required: [visibilityStatus, reason]\\n      properties:\\n        visibilityStatus:\\n          type: string\\n          enum: [PUBLIC, HIDDEN]\\n\\n[수정 후]\\n    UpdateRepositoryVisibilityRequest:\\n      type: object\\n      required: [visibilityStatus, reason]\\n      properties:\\n        visibilityStatus:\\n          type: string\\n          enum: [VISIBLE, HIDDEN, EXCLUDED]",
    "rationale": "데이터베이스의 visibility_status 제약 조건 스펙에 일치하도록 OpenAPI 스펙 상의 enum 값을 동일하게 수정함.",
    "expected_effect": "관리자 조치 API 적용 시 상태 전환 에러 차단.",
    "recheck_condition": "openapi_draft.yaml L1889 부근의 UpdateRepositoryVisibilityRequest.visibilityStatus enum에 VISIBLE이 정의되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_visibility_status_schema",
    "risk_reason": "DB 명세 제약조건에 API 스펙을 동기화하는 용어 정정이므로 auto_fix로 분류함.",
    "affected_areas": [
      "docs_only",
      "api"
    ],
    "requires_human_approval": false
  }
]
```

## Fix Log JSON Contract
```json
{
  "fixes": [{
    "change_group_id": "string",
    "suggestion_ids": ["string"],
    "change_risk": "auto_fix | approval_required | question_required",
    "status": "auto_applied | approval_pending | question_pending | approved_applied | skipped",
    "affected_files": [{"path":"artifacts/current/file.md","before_sha256":"string","after_sha256":"string"}],
    "rationale": "string",
    "approval_summary": "string",
    "questions": ["string"]
  }]
}
```
