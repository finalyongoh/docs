# Fix Packet: run_20260615_002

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
    "sha256": "a0f30a8656913c1b1c1a65a28ccd3753040d35114e0d05d4d6329fbccb514b54"
  },
  {
    "name": "MVP_SCOPE.md",
    "path": "artifacts/current/MVP_SCOPE.md",
    "sha256": "c005038321954c20ec955a0e1ccd42ed98ce57c41b9100d26d4bab1dbb9b8842"
  },
  {
    "name": "DB_SCHEMA.md",
    "path": "artifacts/current/DB_SCHEMA.md",
    "sha256": "f0b0d67ac346ec96950ecbcc9bf1e71f7373b41dd9c6c43243a43a3a9070b2e4"
  },
  {
    "name": "API_SPEC.md",
    "path": "artifacts/current/API_SPEC.md",
    "sha256": "0cf6f16aef3285e377f833035eea1b56f59f6589fa78cfc84782ecf5d2385388"
  },
  {
    "name": "AI_ANALYSIS_SPEC.md",
    "path": "artifacts/current/AI_ANALYSIS_SPEC.md",
    "sha256": "831245e57ca2563068fe6389cf258ebd62586cb8e137b3bde1fca9e8b8393268"
  },
  {
    "name": "openapi_draft.yaml",
    "path": "artifacts/current/openapi_draft.yaml",
    "sha256": "ede76ff2e1861c7b134af8cbdb06517ca57c1fad675638b8274b3bae6c5d1ac0"
  },
  {
    "name": "schema_draft.sql",
    "path": "artifacts/current/schema_draft.sql",
    "sha256": "b38cd60253affa9c1b0d34f09e2618c84b964acb53e55a6253da18b819ffa3df"
  }
]
```

## Fix Plan
# 수정 제안서: run_20260615_002

- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-15T13:30:00+09:00

이 문서는 리뷰 이슈를 해결하기 위한 수정 제안과 변경 위험도를 기록합니다. 자동수정 가능한 항목과 사람 승인이 필요한 항목을 분리합니다.

## 수정 가이드라인 목록

### [fix_001] reports 테이블 및 DDL 스키마, API 스펙 내 target_type에 FREE_POST와 REPOSITORY_POST 세분화 적용
- **연결된 이슈 ID**: issue_001
- **변경 그룹 ID**: group_report_target_type_refactoring
- **대상 산출물**: DB_SCHEMA.md > 5.30 reports / schema_draft.sql > reports / openapi_draft.yaml > components/schemas/ReportTargetType
- **수정 유형**: 명확화
- **변경 위험도**: approval_required
- **영향 영역**: db | api | system_design
- **사람 승인 필요**: true
- **위험도 판단 근거**: DB 스키마 DDL의 제약 조건과 API 스펙의 공통 enum을 변경하는 작업으로, 제품 설계 및 DB 설계 승인이 필요합니다.
- **제안하는 변경 방향**: reports 테이블의 chk_reports_target_type 제약조건, DB_SCHEMA.md 내 reports target_type 설명 및 openapi_draft.yaml의 ReportTargetType enum 내 'POST' 값을 제거하고 'FREE_POST', 'REPOSITORY_POST'로 세분화하여 대체합니다.
- **수정 예시 (Diff)**:
  `schema_draft.sql` L420 근처 수정 예시:
  ```diff
      CONSTRAINT chk_reports_target_type CHECK (target_type IN (
  -       'POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'
  +       'FREE_POST', 'REPOSITORY_POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'
      )),
  ```
  `openapi_draft.yaml` L1100 근처 수정 예시:
  ```diff
      ReportTargetType:
        type: string
  -     enum: [POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM]
  +     enum: [FREE_POST, REPOSITORY_POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM]
  ```
- **근거**: 자유게시판과 레포지토리 토론 게시판이 물리적으로 나뉘어 존재하므로, 신고 대상을 'POST'로 묶어 처리하면 어느 테이블의 대상인지 정확하게 식별하기 어려움. 이를 명확하게 구분하여 데이터 참조 일관성을 확보합니다.
- **기대 효과**: 신고 처리 API 및 백엔드 로직에서 대상 포스트의 종류를 명확히 구분하여 해당 테이블(free_posts 또는 repository_posts)에서 데이터를 올바르게 조회 및 숨김 조치할 수 있음.
- **재검토 조건**: schema_draft.sql, DB_SCHEMA.md, openapi_draft.yaml 의 ReportTargetType 및 target_type enum 제약 조건에 'POST'가 빠지고 'FREE_POST', 'REPOSITORY_POST'가 추가되었는지 확인.

---

### [fix_002] RepositoryCompareResponse DTO 구조 통일 및 API_SPEC.md 정의 추가
- **연결된 이슈 ID**: issue_002
- **변경 그룹 ID**: group_api_compare_dto_consistency
- **대상 산출물**: openapi_draft.yaml > components/schemas/RepositoryCompareResponse 및 API_SPEC.md > 7. 주요 DTO 정의
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 기존에 누락되었거나 명세가 불일치했던 API DTO들을 일치시키고 보강하는 단순 문서 정합성 작업이므로 위험도가 없습니다.
- **제안하는 변경 방향**: openapi_draft.yaml 에 RepositoryCompareItem 스키마를 신설하고 RepositoryCompareResponse가 이를 참조하도록 변경하며, API_SPEC.md의 주요 DTO 정의에 RepositoryCompareRequest와 RepositoryCompareResponse 정의 테이블을 추가 보강합니다.
- **수정 예시 (Diff)**:
  `openapi_draft.yaml` L1725 근처 수정 예시:
  ```diff
      RepositoryCompareResponse:
        type: object
        properties:
          items:
            type: array
            items:
  -             $ref: '#/components/schemas/RepositoryDetailResponse'
  +             $ref: '#/components/schemas/RepositoryCompareItem'
  +   RepositoryCompareItem:
  +     type: object
  +     properties:
  +       repositoryId:
  +         type: string
  +       fullName:
  +         type: string
  +       agentType:
  +         $ref: '#/components/schemas/AgentType'
  +       claims:
  +         type: array
  +         items:
  +           type: string
  +       evidenceSignals:
  +         type: array
  +         items:
  +           type: string
  +       riskSignals:
  +         type: array
  +         items:
  +           type: string
  +       communitySummary:
  +         type: string
  +         nullable: true
  ```
- **근거**: API_SPEC.md와 openapi_draft.yaml 간의 응답 DTO 필드 불일치를 해소하여 클라이언트-서버 통신 계약의 정합성을 확보합니다.
- **기대 효과**: 서버 API 응답 포맷과 클라이언트 파싱 모델이 정확하게 일치하게 되어 API 연동 상의 JSON 파싱 오류를 원천 차단함.
- **재검토 조건**: openapi_draft.yaml에 RepositoryCompareItem이 추가되고 RepositoryCompareResponse가 이를 사용하도록 참조하며, API_SPEC.md에 RepositoryCompareRequest/Response DTO 정의가 추가되었는지 확인.

---

### [fix_003] RepositoryDetailResponse 내 visibilityStatus enum값 일치
- **연결된 이슈 ID**: issue_003
- **변경 그룹 ID**: group_api_spec_consistency
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의 > RepositoryDetailResponse
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: API 스펙의 enum 명칭을 내부 표준에 부합하게 보정하는 단순 정합성 작업이므로 위험도가 없습니다.
- **제안하는 변경 방향**: RepositoryDetailResponse DTO의 visibilityStatus enum 값을 PUBLIC, HIDDEN에서 VISIBLE, HIDDEN, EXCLUDED 로 수정하여 DB 및 타 DTO 사양과 일치시킵니다.
- **수정 예시 (Diff)**:
  `API_SPEC.md` L738 근처 수정 예시:
  ```diff
  - | `visibilityStatus` | enum | false | PUBLIC, HIDDEN | |
  + | `visibilityStatus` | enum | false | VISIBLE, HIDDEN, EXCLUDED | |
  ```
- **근거**: DB의 repositories 테이블 제약조건 및 UpdateRepositoryVisibilityRequest DTO에서 정의한 visibilityStatus 사양(VISIBLE, HIDDEN, EXCLUDED)과 일치시켜 설계상의 용어 혼선을 줄입니다.
- **기대 효과**: 백엔드 데이터 모델의 상태 값과 API 응답 DTO 필드 간의 1:1 매핑 정합성이 보장됨.
- **재검토 조건**: API_SPEC.md의 RepositoryDetailResponse 내 visibilityStatus enum 설명이 VISIBLE, HIDDEN, EXCLUDED로 갱신되었는지 확인.

---

### [fix_004] RepositoryListItem 및 RepositoryAnalysisResponse DTO 내 agentType enum값에 Unknown 추가
- **연결된 이슈 ID**: issue_004
- **변경 그룹 ID**: group_api_spec_consistency
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의 > RepositoryListItem, RepositoryAnalysisResponse
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 누락된 enum 필드 사양을 스키마 규격에 맞게 동기화하는 단순 문서 보정 작업이므로 위험도가 없습니다.
- **제안하는 변경 방향**: RepositoryListItem 및 RepositoryAnalysisResponse DTO 정의의 agentType enum값에 Unknown을 추가합니다.
- **수정 예시 (Diff)**:
  `API_SPEC.md` L720 및 L780 근처 수정 예시:
  ```diff
  - | `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other | |
  + | `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
  ```
- **근거**: DB 스키마(CHECK 제약조건) 및 openapi_draft.yaml(AgentType enum)에는 Unknown이 정의되어 있으나 API_SPEC.md의 DTO 스펙에만 누락되어 있어 발생한 불일치를 수정합니다.
- **기대 효과**: 2차 분석 에이전트의 분석 결과가 Unknown으로 분류되었을 때 API 응답 모델 유효성 검증 에러를 예방할 수 있음.
- **재검토 조건**: API_SPEC.md DTO 목록 내의 RepositoryListItem 및 RepositoryAnalysisResponse agentType 설명에 Unknown이 포함되었는지 확인.

---

### [fix_005] RiskSignalDto 내 severity enum값을 Critical, Major, Minor, Suggestion 으로 일치
- **연결된 이슈 ID**: issue_005
- **변경 그룹 ID**: group_api_spec_consistency
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의 > RiskSignalDto
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 위험도 등급 명세의 불일치 사항을 다른 사양 문서들과 일관성 있게 일치시키는 단순 보정 작업이므로 위험도가 없습니다.
- **제안하는 변경 방향**: RiskSignalDto DTO의 severity enum 설명을 low, medium, high, unknown에서 Critical, Major, Minor, Suggestion 으로 변경합니다.
- **수정 예시 (Diff)**:
  `API_SPEC.md` L810 근처 수정 예시:
  ```diff
  - | `severity` | enum | false | low, medium, high, unknown | |
  + | `severity` | enum | false | Critical, Major, Minor, Suggestion | |
  ```
- **근거**: DB 스키마(risk_signals 테이블 severity CHECK 제약조건)와 openapi_draft.yaml, AI_ANALYSIS_SPEC.md 내의 severity 규격인 Critical, Major, Minor, Suggestion과 API_SPEC.md의 설명을 동기화합니다.
- **기대 효과**: 위험도 등급 기준 설계의 혼선을 제거하고, 올바른 enum 값을 기반으로 위험도가 UI에 정상 노출됨.
- **재검토 조건**: API_SPEC.md 내 RiskSignalDto severity 설명이 Critical, Major, Minor, Suggestion으로 갱신되었는지 확인.

---

### [fix_006] BatchJobResponse DTO 내 status enum값에 PARTIAL_SUCCESS 추가
- **연결된 이슈 ID**: issue_006
- **변경 그룹 ID**: group_api_spec_consistency
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의 > BatchJobResponse
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 사양에 정의된 상태값을 DTO 설명에 추가하는 정합성 보강 작업이므로 위험도가 없습니다.
- **제안하는 변경 방향**: BatchJobResponse DTO 정의의 status enum값에 PARTIAL_SUCCESS를 보강합니다.
- **수정 예시 (Diff)**:
  `API_SPEC.md` L980 근처 수정 예시:
  ```diff
  - | `status` | enum | false | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED | |
  + | `status` | enum | false | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | |
  ```
- **근거**: DB 스키마(collection_jobs 테이블) 및 OpenAPI 스펙(BatchJobStatus enum)에 있는 PARTIAL_SUCCESS 상태가 API DTO 가이드에서만 누락되어 있어 이를 보완합니다.
- **기대 효과**: 배치 부분 성공 시 백엔드가 반환하는 상태값을 프론트엔드가 문제없이 수용하여 대시보드 등에 정상 표시할 수 있음.
- **재검토 조건**: API_SPEC.md의 BatchJobResponse status enum에 PARTIAL_SUCCESS가 정상 명세되었는지 확인.


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "schema_draft.sql > reports",
    "change_type": "명확화",
    "proposed_change": "reports 테이블의 chk_reports_target_type 제약조건, DB_SCHEMA.md 내 reports target_type 설명 및 openapi_draft.yaml의 ReportTargetType enum 내 'POST' 값을 제거하고 'FREE_POST', 'REPOSITORY_POST'로 세분화하여 대체한다.",
    "example": "[수정 전]\n```sql\n    CONSTRAINT chk_reports_target_type CHECK (target_type IN (\n        'POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'\n    )),\n```\n[수정 후]\n```sql\n    CONSTRAINT chk_reports_target_type CHECK (target_type IN (\n        'FREE_POST', 'REPOSITORY_POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'\n    )),\n```",
    "rationale": "자유게시판과 레포지토리 토론 게시판이 물리적으로 나뉘어 존재하므로, 신고 대상을 'POST'로 묶어 처리하면 어느 테이블의 대상인지 정확하게 식별하기 어려움. 이를 명확하게 구분하여 데이터 참조 일관성을 확보함.",
    "expected_effect": "신고 처리 API 및 백엔드 로직에서 대상 포스트의 종류를 명확히 구분하여 해당 테이블(free_posts 또는 repository_posts)에서 데이터를 올바르게 조회 및 숨김 조치할 수 있음.",
    "recheck_condition": "schema_draft.sql, DB_SCHEMA.md, openapi_draft.yaml 의 ReportTargetType 및 target_type enum 제약 조건에 'POST'가 빠지고 'FREE_POST', 'REPOSITORY_POST'가 추가되었는지 확인.",
    "change_risk": "approval_required",
    "change_group_id": "group_report_target_type_refactoring",
    "risk_reason": "DB 스키마 DDL의 제약 조건과 API 스펙의 공통 enum을 변경하는 작업으로, 제품 설계 및 DB 설계 승인이 필요함.",
    "affected_areas": [
      "db",
      "api",
      "system_design"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "openapi_draft.yaml > components/schemas/RepositoryCompareResponse",
    "change_type": "추가",
    "proposed_change": "openapi_draft.yaml 에 RepositoryCompareItem 스키마를 신설하고 RepositoryCompareResponse가 이를 참조하도록 변경하며, API_SPEC.md의 주요 DTO 정의에 RepositoryCompareRequest와 RepositoryCompareResponse 정의 테이블을 추가 보강한다.",
    "example": "[수정 전]\n```yaml\n    RepositoryCompareResponse:\n      type: object\n      properties:\n        items:\n          type: array\n          items:\n            $ref: '#/components/schemas/RepositoryDetailResponse'\n```\n[수정 후]\n```yaml\n    RepositoryCompareResponse:\n      type: object\n      properties:\n        items:\n          type: array\n          items:\n            $ref: '#/components/schemas/RepositoryCompareItem'\n    RepositoryCompareItem:\n      type: object\n      properties:\n        repositoryId:\n          type: string\n        fullName:\n          type: string\n        agentType:\n          $ref: '#/components/schemas/AgentType'\n        claims:\n          type: array\n          items:\n            type: string\n        evidenceSignals:\n          type: array\n          items:\n            type: string\n        riskSignals:\n          type: array\n          items:\n            type: string\n        communitySummary:\n          type: string\n          nullable: true\n```",
    "rationale": "API_SPEC.md와 openapi_draft.yaml 간의 응답 DTO 필드 불일치를 해소하여 클라이언트-서버 통신 계약의 정합성을 확보함.",
    "expected_effect": "서버 API 응답 포맷과 클라이언트 파싱 모델이 정확하게 일치하게 되어 API 연동 상의 JSON 파싱 오류를 원천 차단함.",
    "recheck_condition": "openapi_draft.yaml에 RepositoryCompareItem이 추가되고 RepositoryCompareResponse가 이를 사용하도록 참조하며, API_SPEC.md에 RepositoryCompareRequest/Response DTO 정의가 추가되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_compare_dto_consistency",
    "risk_reason": "기존에 누락되었거나 명세가 불일치했던 API DTO들을 일치시키고 보강하는 단순 문서 정합성 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의 > RepositoryDetailResponse",
    "change_type": "명확화",
    "proposed_change": "RepositoryDetailResponse DTO의 visibilityStatus enum 값을 PUBLIC, HIDDEN에서 VISIBLE, HIDDEN, EXCLUDED 로 수정하여 DB 및 타 DTO 사양과 일치시킨다.",
    "example": "[수정 전]\n```markdown\n| `visibilityStatus` | enum | false | PUBLIC, HIDDEN | |\n```\n[수정 후]\n```markdown\n| `visibilityStatus` | enum | false | VISIBLE, HIDDEN, EXCLUDED | |\n```",
    "rationale": "DB의 repositories 테이블 제약조건 및 UpdateRepositoryVisibilityRequest DTO에서 정의한 visibilityStatus 사양(VISIBLE, HIDDEN, EXCLUDED)과 일치시켜 설계상의 용어 혼선을 줄임.",
    "expected_effect": "백엔드 데이터 모델의 상태 값과 API 응답 DTO 필드 간의 1:1 매핑 정합성이 보장됨.",
    "recheck_condition": "API_SPEC.md의 RepositoryDetailResponse 내 visibilityStatus enum 설명이 VISIBLE, HIDDEN, EXCLUDED로 갱신되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_spec_consistency",
    "risk_reason": "API 스펙의 enum 명칭을 내부 표준에 부합하게 보정하는 단순 정합성 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의 > RepositoryListItem, RepositoryAnalysisResponse",
    "change_type": "추가",
    "proposed_change": "RepositoryListItem 및 RepositoryAnalysisResponse DTO 정의의 agentType enum값에 Unknown을 추가한다.",
    "example": "[수정 전]\n```markdown\n| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other | |\n```\n[수정 후]\n```markdown\n| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |\n```",
    "rationale": "DB 스키마(CHECK 제약조건) 및 openapi_draft.yaml(AgentType enum)에는 Unknown이 정의되어 있으나 API_SPEC.md의 DTO 스펙에만 누락되어 있어 발생한 불일치를 수정함.",
    "expected_effect": "2차 분석 에이전트의 분석 결과가 Unknown으로 분류되었을 때 API 응답 모델 유효성 검증 에러를 예방할 수 있음.",
    "recheck_condition": "API_SPEC.md DTO 목록 내의 RepositoryListItem 및 RepositoryAnalysisResponse agentType 설명에 Unknown이 포함되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_spec_consistency",
    "risk_reason": "누락된 enum 필드 사양을 스키마 규격에 맞게 동기화하는 문서 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의 > RiskSignalDto",
    "change_type": "명확화",
    "proposed_change": "RiskSignalDto DTO의 severity enum 설명을 low, medium, high, unknown에서 Critical, Major, Minor, Suggestion 으로 변경한다.",
    "example": "[수정 전]\n```markdown\n| `severity` | enum | false | low, medium, high, unknown | |\n```\n[수정 후]\n```markdown\n| `severity` | enum | false | Critical, Major, Minor, Suggestion | |\n```",
    "rationale": "DB 스키마(risk_signals 테이블 severity CHECK 제약조건)와 openapi_draft.yaml, AI_ANALYSIS_SPEC.md 내의 severity 규격인 Critical, Major, Minor, Suggestion과 API_SPEC.md의 설명을 동기화함.",
    "expected_effect": "위험도 등급 기준 설계의 혼선을 제거하고, 올바른 enum 값을 기반으로 위험도가 UI에 정상 노출됨.",
    "recheck_condition": "API_SPEC.md 내 RiskSignalDto severity 설명이 Critical, Major, Minor, Suggestion으로 갱신되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_spec_consistency",
    "risk_reason": "위험도 등급 명세의 불일치 사항을 다른 사양 문서들과 일관성 있게 일치시키는 단순 보정 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의 > BatchJobResponse",
    "change_type": "추가",
    "proposed_change": "BatchJobResponse DTO 정의의 status enum값에 PARTIAL_SUCCESS를 보강한다.",
    "example": "[수정 전]\n```markdown\n| `status` | enum | false | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED | |\n```\n[수정 후]\n```markdown\n| `status` | enum | false | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | |\n```",
    "rationale": "DB 스키마(collection_jobs 테이블) 및 OpenAPI 스펙(BatchJobStatus enum)에 있는 PARTIAL_SUCCESS 상태가 API DTO 가이드에서만 누락되어 있어 이를 보완함.",
    "expected_effect": "배치 부분 성공 시 백엔드가 반환하는 상태값을 프론트엔드가 문제없이 수용하여 대시보드 등에 정상 표시할 수 있음.",
    "recheck_condition": "API_SPEC.md의 BatchJobResponse status enum에 PARTIAL_SUCCESS가 정상 명세되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_spec_consistency",
    "risk_reason": "사양에 정의된 상태값을 DTO 설명에 추가하는 정합성 보강 작업임.",
    "affected_areas": [
      "docs_only"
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
