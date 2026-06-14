# Fix Packet: run_20260614_004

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
    "sha256": "c005038321954c20ec955a0e1ccd42ed98ce57c41b9100d26d4bab1dbb9b8842"
  },
  {
    "name": "DB_SCHEMA.md",
    "path": "artifacts/current/DB_SCHEMA.md",
    "sha256": "5cf703b8994656315b97f2d3cfdc464f479974c9d136602bf94f4fb3cf4e8799"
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
    "sha256": "ad145df7596155d2d666ec73caaebbd4f175e1505f479af1f994f972d2e89918"
  },
  {
    "name": "schema_draft.sql",
    "path": "artifacts/current/schema_draft.sql",
    "sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
  }
]
```

## Fix Plan
# 수정 제안서: run_20260614_004

- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-14T23:36:08+09:00

이 문서는 리뷰 이슈를 해결하기 위한 수정 제안과 변경 위험도를 기록합니다. 자동수정 가능한 항목과 사람 승인이 필요한 항목을 분리합니다.

## 수정 가이드라인 목록

### [fix_001] CreateReactionRequest 스키마 enum 속성 확장
- **연결된 이슈 ID**: issue_001
- **변경 그룹 ID**: group_reaction_schema_sync
- **대상 산출물**: openapi_draft.yaml > components/schemas/CreateReactionRequest
- **수정 유형**: 명확화
- **변경 위험도**: approval_required
- **영향 영역**: api | product_scope
- **사람 승인 필요**: true
- **위험도 판단 근거**: API 요청 스펙의 유효성 검증 형식을 수정하여 지원하는 데이터 형식을 확장하므로, 프론트엔드와 백엔드의 반응 요청 인터페이스 및 검증 핸들러 구현부에 영향을 주어 사람의 확인과 명시적 승인이 요구됩니다.
- **제안하는 변경 방향**: `openapi_draft.yaml`의 `CreateReactionRequest` 스키마 내 반응 대상과 반응 유형 enum값을 DB 물리 설계(`reactions` 테이블) 수준으로 동기화 확장합니다.
- **수정 예시 (Diff)**:
```diff
     CreateReactionRequest:
       type: object
       required: [targetType, targetId, reactionType]
       properties:
         targetType:
           type: string
-          enum: [POST, COMMENT]
+          enum: [FREE_POST, REPOSITORY_POST, COMMENT]
         targetId:
           type: string
         reactionType:
           type: string
-          enum: [LIKE]
+          enum: [LIKE, HELPFUL, TRIED, INSIGHTFUL]
```
- **근거**: DB 물리 설계의 CHECK 제약조건과 OpenAPI API 명세를 통일하여 런타임 저장 예외를 예방하고 설계서 정합성을 보장합니다.
- **기대 효과**: 사용자가 게시글 및 댓글에 대해 기획된 다양한 반응(LIKE, HELPFUL, TRIED, INSIGHTFUL)을 정상 등록할 수 있으며, 런타임 저장 에러가 방지됩니다.
- **재검토 조건**: `openapi_draft.yaml` 파일 내 `CreateReactionRequest` 스키마의 `targetType` 및 `reactionType` enum 구성이 수정 전후 diff 예시와 일치하게 변경되었는지 확인합니다.

---

### [fix_002] ReportStatus 초기값 명칭 변경 (SUBMITTED -> PENDING)
- **연결된 이슈 ID**: issue_002
- **변경 그룹 ID**: group_report_status_sync
- **대상 산출물**: openapi_draft.yaml > components/schemas/ReportStatus
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: api | docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: DB 제약조건과 API 모델 간의 단순 명칭 불일치를 기수정된 DB 물리 테이블 상태 정의에 맞춰 동기화하는 작업이므로 위험도가 낮아 자동 수정(auto_fix) 처리가 적합합니다.
- **제안하는 변경 방향**: `openapi_draft.yaml`의 `ReportStatus` 정의에서 초기 수집 완료 상태를 나타내는 `SUBMITTED` 문자열을 DB 제약조건인 `PENDING`으로 정정합니다.
- **수정 예시 (Diff)**:
```diff
     ReportStatus:
       type: string
-      enum: [SUBMITTED, REVIEWING, RESOLVED, REJECTED]
+      enum: [PENDING, REVIEWING, RESOLVED, REJECTED]
```
- **근거**: DB reports.status의 CHECK constraint(`status IN ('PENDING', 'REVIEWING', 'RESOLVED', 'REJECTED')`) 명세와 API 데이터 사양을 동기화시킵니다.
- **기대 효과**: 신고 데이터 생성 시 상태값 매핑 위반으로 유발되던 DB insert 런타임 예외가 차단됩니다.
- **재검토 조건**: `openapi_draft.yaml`의 `ReportStatus` enum 명세 내 `SUBMITTED` 문자열이 `PENDING`으로 올바르게 수정되었는지 확인합니다.

---

### [fix_003] UserResponse DTO status 설명 수정
- **연결된 이슈 ID**: issue_003
- **변경 그룹 ID**: group_user_status_sync
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의 > UserResponse
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 소스코드 구현이나 아키텍처에 영향이 없는 명세 문서 내의 단순 설명 오기를 바로잡는 사안이므로 자동 수정이 가능합니다.
- **제안하는 변경 방향**: `API_SPEC.md`의 `UserResponse` DTO 표에서 `status` 필드의 설명 내에 불일치하게 명세되어 있는 상태값을 실제 DB 상태 표준 규격인 `ACTIVE, WITHDRAWN, SUSPENDED`로 교정합니다.
- **수정 예시 (Diff)**:
```diff
 ### UserResponse
 | 필드명 | 타입 | nullable | 설명 | 비고 |
 |---|---|---:|---|---|
 ...
-| `status` | enum | false | ACTIVE, BLOCKED, DELETED | `[추정]` |
+| `status` | enum | false | ACTIVE, WITHDRAWN, SUSPENDED | |
```
- **근거**: `DB_SCHEMA.md` L3848 및 `openapi_draft.yaml` L7662 등 다른 모든 문서의 사용자 계정 상태 모델 정의와 명세를 동일하게 일치시킵니다.
- **기대 효과**: DTO 개발 시 상태 코드에 대한 작업자 혼선을 방지하고 명세 품질을 향상시킵니다.
- **재검토 조건**: `API_SPEC.md` 문서 내 `UserResponse` DTO 정의 표의 status 행 설명이 정상 교정되었는지 확인합니다.

---

### [fix_004] 재분석 API Request Body 포맷 최신화
- **연결된 이슈 ID**: issue_004
- **변경 그룹 ID**: group_reanalyze_request_sync
- **대상 산출물**: 시스템설계서.md > 6.2.9 관리자 재분석 요청 API
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: OpenAPI와 백엔드 DTO(ReanalyzeRequest)에 기구축된 최신 데이터 포맷과 상위 설계 명세서 상의 예시를 통일시키는 텍스트 정합성 수정이므로 위험이 없습니다.
- **제안하는 변경 방향**: `시스템설계서.md` 6.2.9절 of Request JSON 예시에 필수 속성인 `target` 필드와 선택 속성인 `force` 필드를 추가합니다.
- **수정 예시 (Diff)**:
```diff
 #### 6.2.9 관리자 재분석 요청 API
 ...
 - Request:
     
     ```json
     {
+      "target": "SUMMARY | ANALYSIS | ALL",
-      "reason": "string"
+      "reason": "string",
+      "force": false
     }
     ```
```
- **근거**: 재분석 DTO 및 `openapi_draft.yaml` 사양과 상위 설계서의 정합성을 보장합니다.
- **기대 효과**: 설계 명세의 신뢰도를 확보하고, 개발자가 파라미터 누락으로 인한 연동 실패 예외를 사전 방지하도록 가이드합니다.
- **재검토 조건**: `시스템설계서.md` 6.2.9절 내 요청 예시 코드 블록에 `target` 및 `force`가 올바르게 보완되었는지 검증합니다.

---

### [fix_005] job_status 스펠링 오기 교정 (CANCELED -> CANCELLED)
- **연결된 이슈 ID**: issue_005
- **변경 그룹 ID**: group_spelling_alignment
- **대상 산출물**: DB_SCHEMA.md > 6.2 상태값 후보
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 단순 설계서 상의 철자 정정이므로 아키텍처나 기능에 아무런 지장을 주지 않는 수준입니다.
- **제안하는 변경 방향**: `DB_SCHEMA.md` 문서 내 `job_status` 표에 기재된 `CANCELED` 영문 스펠링을 타 스펙들과 일치하는 `CANCELLED`로 변경합니다.
- **수정 예시 (Diff)**:
```diff
- | job_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELED, PARTIAL_SUCCESS | collection_jobs.status |
+ | job_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | collection_jobs.status |
```
- **근거**: DDL SQL(`schema_draft.sql` L8517) 및 OpenAPI(`openapi_draft.yaml` L7619)의 철자와 동기화합니다.
- **기대 효과**: 데이터베이스 설계 명세와 실제 형상 간의 미세한 스펠링 차이로 발생하는 상수 매핑 오류나 빌드 경고를 예방합니다.
- **재검토 조건**: `DB_SCHEMA.md` 파일에서 `job_status` 행의 철자가 `CANCELLED`로 수정되었는지 확인합니다.

---

### [fix_006] CommentResponse DTO에 postType 다형성 필드 보완
- **연결된 이슈 ID**: issue_006
- **변경 그룹 ID**: group_comment_polymorphism_support
- **대상 산출물**: openapi_draft.yaml > components/schemas/CommentResponse
- **수정 유형**: 추가
- **변경 위험도**: approval_required
- **영향 영역**: api | product_scope
- **사람 승인 필요**: true
- **위험도 판단 근거**: API 계약 구조에 새로운 필드를 영구적으로 추가하는 작업이므로, 프론트/백엔드 데이터 모델 직렬화 로직 변경 및 검증을 위해 반드시 승인이 수반되어야 합니다.
- **제안하는 변경 방향**: `openapi_draft.yaml`의 `CommentResponse` 스키마 내에 해당 댓글이 작성된 상위 게시글의 성격(FREE 또는 REPOSITORY)을 식별하는 `postType` 속성을 보완 추가합니다.
- **수정 예시 (Diff)**:
```diff
     CommentResponse:
       type: object
       properties:
         commentId:
           type: string
         postId:
           type: string
+        postType:
+          type: string
+          enum: [FREE, REPOSITORY]
         body:
           type: string
```
- **근거**: `comments` 물리 테이블의 polymorphic schema 구조인 `post_type`을 API 출력 DTO 명세에도 매칭시켜 논리 데이터 완성도를 향상시킵니다.
- **기대 효과**: 프론트엔드가 댓글 목록이나 검색 결과 등의 단독 조회 화면에서 상위 게시글 상세 페이지로 즉각 진입할 수 있는 동적 라우팅 경로를 안정적으로 빌드할 수 있습니다.
- **재검토 조건**: `openapi_draft.yaml` 파일 내 `CommentResponse` 스키마 정의의 properties에 `postType`이 정의되고 `[FREE, REPOSITORY]` enum 제약조건이 추가되었는지 검증합니다.


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "openapi_draft.yaml > components/schemas/CreateReactionRequest",
    "change_type": "명확화",
    "proposed_change": "CreateReactionRequest 스키마의 targetType 및 reactionType enum 값들을 DB 제약조건과 기획 설계서 스펙에 맞게 FREE_POST, REPOSITORY_POST, COMMENT 및 LIKE, HELPFUL, TRIED, INSIGHTFUL로 확장합니다.",
    "example": "```diff\n     CreateReactionRequest:\n       type: object\n       required: [targetType, targetId, reactionType]\n       properties:\n         targetType:\n           type: string\n-          enum: [POST, COMMENT]\n+          enum: [FREE_POST, REPOSITORY_POST, COMMENT]\n         targetId:\n           type: string\n         reactionType:\n           type: string\n-          enum: [LIKE]\n+          enum: [LIKE, HELPFUL, TRIED, INSIGHTFUL]\n```",
    "rationale": "기획 스펙과 DB 물리 스키마 상의 반응 기능 스펙이 정상적으로 매핑되도록 API 요청 데이터 유효성 검증 규칙을 보완합니다.",
    "expected_effect": "사용자가 게시글 및 댓글에 대해 좋아요, 사용해봄, 유용함, 통찰력 등 다양한 피드백 반응을 남길 수 있게 되며, 런타임 저장 에러가 제거됩니다.",
    "recheck_condition": "CreateReactionRequest 내 targetType enum에 FREE_POST와 REPOSITORY_POST가 추가되고, reactionType enum에 HELPFUL, TRIED, INSIGHTFUL이 추가되어 정상 빌드/파싱되는지 검증.",
    "change_risk": "approval_required",
    "change_group_id": "group_reaction_schema_sync",
    "risk_reason": "API 명세 상의 유효성 검증 규칙을 변경하므로, 프론트엔드와 백엔드의 반응 요청 처리 기능 구현과 API 스펙 합의를 위해 사람의 승인이 필요합니다.",
    "affected_areas": [
      "api",
      "product_scope"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "openapi_draft.yaml > components/schemas/ReportStatus",
    "change_type": "명확화",
    "proposed_change": "openapi_draft.yaml 내 ReportStatus enum 및 DTO 스펙의 SUBMITTED 문자열을 DB 물리 제약조건 값인 PENDING으로 통일 변경합니다.",
    "example": "```diff\n     ReportStatus:\n       type: string\n-      enum: [SUBMITTED, REVIEWING, RESOLVED, REJECTED]\n+      enum: [PENDING, REVIEWING, RESOLVED, REJECTED]\n```",
    "rationale": "데이터베이스(DEFAULT 'PENDING' 및 check 제약조건)와 API 응답 계약 상의 초기 접수 상태 명칭을 동기화하여 매핑 오류를 사전에 차단합니다.",
    "expected_effect": "사용자의 신고 등록 및 신고 상태 변경 시 상태값 불일치로 인한 DB 저장 에러가 방지되고, 일관된 상태 값 흐름이 확보됩니다.",
    "recheck_condition": "openapi_draft.yaml의 ReportStatus enum 항목이 PENDING으로 수정되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_report_status_sync",
    "risk_reason": "단순 오타 및 정합성 조정을 위한 enum 값 변경이며 기획 정책이나 신규 스펙 확장이 아니므로 자동 적용 대상입니다.",
    "affected_areas": [
      "api",
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의 > UserResponse",
    "change_type": "명확화",
    "proposed_change": "UserResponse DTO 정의 표에서 status 필드의 비고/설명 중 ACTIVE, BLOCKED, DELETED를 DB 및 OpenAPI 표준값인 ACTIVE, WITHDRAWN, SUSPENDED로 정정합니다.",
    "example": "```diff\n ### UserResponse\n | 필드명 | 타입 | nullable | 설명 | 비고 |\n |---|---|---:|---|---|\n ...\n-| `status` | enum | false | ACTIVE, BLOCKED, DELETED | `[추정]` |\n+| `status` | enum | false | ACTIVE, WITHDRAWN, SUSPENDED | |\n```",
    "rationale": "설계 명세 문서 상의 DTO 설명 불일치 오기를 실제 DB 상태 CHECK constraint 및 OpenAPI의 통일된 모델링 규격으로 바로잡습니다.",
    "expected_effect": "개발자가 설계서를 기반으로 사용자 도메인 로직을 개발할 때 오기된 상태값으로 인한 버그를 미연에 방지합니다.",
    "recheck_condition": "API_SPEC.md의 UserResponse DTO 정의 내 status 설명 문구가 ACTIVE, WITHDRAWN, SUSPENDED로 변경되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_user_status_sync",
    "risk_reason": "제품 소스나 데이터 구조 변경이 아닌 문서 상의 DTO 설명 정합성을 맞추는 단순 텍스트 수정이므로 위험도가 없습니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "시스템설계서.md > 6.2.9 관리자 재분석 요청 API",
    "change_type": "추가",
    "proposed_change": "시스템설계서.md 내 재분석 API의 Request JSON 예시에 필수 필드인 target과 선택 필드인 force를 포함하는 구조로 변경하여 명세 일치성을 보완합니다.",
    "example": "```diff\n #### 6.2.9 관리자 재분석 요청 API\n ...\n - Request:\n     \n     ```json\n     {\n+      \"target\": \"SUMMARY | ANALYSIS | ALL\",\n-      \"reason\": \"string\"\n+      \"reason\": \"string\",\n+      \"force\": false\n     }\n     ```\n```",
    "rationale": "재분석 요청 API의 백엔드 DTO(ReanalyzeRequest) 규격과 이를 호출하는 상위 흐름 문서인 시스템설계서 상의 API 요청 가이드를 동일하게 맞춥니다.",
    "expected_effect": "설계서의 예시 포맷만 보고 호출부를 개발하는 과정에서 target 등 필수 파라미터가 누락되어 발생하는 Bad Request 예외를 방지합니다.",
    "recheck_condition": "시스템설계서.md의 6.2.9절 예시 JSON에 target과 force 필드가 명시되었는지 검증.",
    "change_risk": "auto_fix",
    "change_group_id": "group_reanalyze_request_sync",
    "risk_reason": "이미 명세된 DTO/OpenAPI 사양에 설계서의 단순 텍스트 예시를 정합하게 동기화시키는 마이너 수정이므로 위험이 없습니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "DB_SCHEMA.md > 6.2 상태값 후보",
    "change_type": "명확화",
    "proposed_change": "DB_SCHEMA.md의 job_status 후보 상태값 영문 표기를 CANCELED에서 CANCELLED로 교정합니다.",
    "example": "```diff\n- | job_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELED, PARTIAL_SUCCESS | collection_jobs.status |\n+ | job_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | collection_jobs.status |\n```",
    "rationale": "실제 DDL 스크립트와 OpenAPI 정의에서 표준으로 사용하고 있는 CANCELLED(L 2개) 스펠링과 논리 설계 명세서 상의 영문 철자를 통일합니다.",
    "expected_effect": "영문 철자 차이로 인해 발생할 수 있는 소스코드 상수 정의 오류나 DB 상태 매핑 실패 테스트 에러를 방지합니다.",
    "recheck_condition": "DB_SCHEMA.md의 job_status 표에서 철자가 CANCELLED로 정상 변경되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_spelling_alignment",
    "risk_reason": "단순 오탈자 수정 수준의 정합성 텍스트 변경 작업입니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "openapi_draft.yaml > components/schemas/CommentResponse",
    "change_type": "추가",
    "proposed_change": "CommentResponse DTO 및 스키마에 댓글이 속한 원글의 게시판 카테고리를 명시하는 postType 필드를 추가합니다.",
    "example": "```diff\n     CommentResponse:\n       type: object\n       properties:\n         commentId:\n           type: string\n         postId:\n           type: string\n+        postType:\n+          type: string\n+          enum: [FREE, REPOSITORY]\n         body:\n           type: string\n```",
    "rationale": "comments 테이블이 post_type 및 post_id 다형성 관계를 가짐에 따라, API 수준에서도 해당 댓글이 달린 게시판의 종류를 식별할 수 있는 정보를 제공해 응답의 완성도를 높입니다.",
    "expected_effect": "클라이언트가 댓글 목록 또는 댓글 단독 조회를 수행할 때, 상위 게시글이 자유게시판(FREE) 글인지 레포지토리 토론(REPOSITORY) 글인지에 따라 적절한 뷰 경로로 라우팅을 손쉽게 수행할 수 있습니다.",
    "recheck_condition": "openapi_draft.yaml 내 CommentResponse DTO의 properties에 postType 필드가 정상 반영되고 ko, en enum 제약조건이 잡히는지 확인.",
    "change_risk": "approval_required",
    "change_group_id": "group_comment_polymorphism_support",
    "risk_reason": "API 응답 계약에 새로운 필드가 추가되어 프론트엔드와 백엔드의 데이터 모델 변경 및 추가 매핑이 필요하므로 사람의 승인이 필요합니다.",
    "affected_areas": [
      "api",
      "product_scope"
    ],
    "requires_human_approval": true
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
