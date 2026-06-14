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
