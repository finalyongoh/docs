# Fix Packet: run_20260615_001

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
    "sha256": "e61e3f0a595d3bb338cb5867f4b102d92458d5aca9ae497c7ce3e22870deb4c0"
  },
  {
    "name": "API_SPEC.md",
    "path": "artifacts/current/API_SPEC.md",
    "sha256": "33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2"
  },
  {
    "name": "AI_ANALYSIS_SPEC.md",
    "path": "artifacts/current/AI_ANALYSIS_SPEC.md",
    "sha256": "831245e57ca2563068fe6389cf258ebd62586cb8e137b3bde1fca9e8b8393268"
  },
  {
    "name": "openapi_draft.yaml",
    "path": "artifacts/current/openapi_draft.yaml",
    "sha256": "501837393406449852eab8feee52dc8beed37beffdb63333651d8a060c39492d"
  },
  {
    "name": "schema_draft.sql",
    "path": "artifacts/current/schema_draft.sql",
    "sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
  }
]
```

## Fix Plan
# 수정 제안서: run_20260615_001

- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-15T00:50:00+09:00

이 문서는 리뷰 이슈를 해결하기 위한 수정 제안과 변경 위험도를 기록합니다. 자동수정 가능한 항목과 사람 승인이 필요한 항목을 분리합니다.

## 수정 가이드라인 목록

### [fix_001] repositories 테이블 명세 및 schema_draft.sql에 run_reports_count 컬럼 추가
- **연결된 이슈 ID**: issue_001
- **변경 그룹 ID**: group_db_run_reports_count
- **대상 산출물**: DB_SCHEMA.md > 5.3 repositories / schema_draft.sql > repositories
- **수정 유형**: 추가
- **변경 위험도**: approval_required
- **영향 영역**: db | system_design
- **사람 승인 필요**: true
- **위험도 판단 근거**: 데이터베이스 물리 구조(테이블 컬럼 추가)를 변경하며, 기획상 캐싱 컬럼을 도입하는 내용이므로 인프라 및 DB 스키마 설계 승인이 필요합니다.
- **제안하는 변경 방향**: repositories 테이블 명세 및 schema_draft.sql에 run_reports_count 컬럼을 추가 정의하여 기획서 정렬 요건을 지원합니다.
- **수정 예시 (Diff)**:
  `DB_SCHEMA.md` 수정 예시:
  ```diff
  | forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |
  | stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |
  +| run_reports_count | integer | N | 0 | 실행 보고 횟수 캐시 | `[추정]` |
  ```
  `schema_draft.sql` 수정 예시:
  ```diff
      stars_7d integer NOT NULL DEFAULT 0,
      forks_total integer NOT NULL DEFAULT 0,
      open_issues_count integer NOT NULL DEFAULT 0,
      watchers_count integer NOT NULL DEFAULT 0,
+     run_reports_count integer NOT NULL DEFAULT 0,
  ```
- **근거**: 기획 사양인 커뮤니티 검증 추천 버킷의 단일 지표 정렬(run_reports_count DESC)을 데이터베이스 차원에서 온전히 지원할 수 있게 합니다.
- **기대 효과**: 커뮤니티 검증 추천 버킷 정렬 조회를 단일 인덱스 쿼리로 신속하게 지원 가능.
- **재검토 조건**: DB_SCHEMA.md 및 schema_draft.sql의 repositories 테이블 정의 내에 run_reports_count 컬럼이 정상 추가되었는지 확인.

---

### [fix_002] API_SPEC.md 내 누락된 DTO 11종의 정의 테이블 추가
- **연결된 이슈 ID**: issue_002
- **변경 그룹 ID**: group_api_dto_completion
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 문서 내 누락된 DTO 명세를 추가하는 것으로, 상위 OpenAPI 스펙 문서와의 일관성을 맞추는 단순 정합성 보완 작업이므로 위험도가 없습니다.
- **제안하는 변경 방향**: API_SPEC.md 7. 주요 DTO 정의 섹션 하단에 openapi_draft.yaml 사양에 기반한 11종 DTO 스키마 테이블을 보강합니다.
- **수정 예시 (Diff)**:
  `API_SPEC.md` L850 근처 수정 예시:
  ```diff
  ### BookmarkResponse
  | 필드명 | 타입 | nullable | 설명 | 비고 |
  |---|---|---:|---|---|
  ...
  
+ ### CreateBookmarkRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `repositoryId` | string | false | Repository ID | |
+ 
+ ### UpdateReadStatusRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `repositoryId` | string | false | Repository ID | |
+ | `status` | enum | false | UNREAD, READ, FOLLOW_UP | |
+ 
+ ### ReadStatusResponse
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `repositoryId` | string | false | Repository ID | |
+ | `status` | enum | false | UNREAD, READ, FOLLOW_UP | |
+ | `readAt` | datetime | true | 읽음 완료 시각 | |
+ 
+ ### CreateCommunityPostRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `boardType` | enum | false | FREE, REPOSITORY | |
+ | `repositoryId` | string | true | 연결 Repository ID | GUEST/USER |
+ | `title` | string | false | 게시글 제목 | |
+ | `body` | string | false | 게시글 본문 | |
+ 
+ ### UpdateCommunityPostRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `title` | string | true | 수정 게시글 제목 | |
+ | `body` | string | true | 수정 게시글 본문 | |
+ 
+ ### CreateCommentRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `body` | string | false | 댓글 본문 | |
+ 
+ ### UpdateCommentRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `body` | string | false | 수정 댓글 본문 | |
+ 
+ ### CreateReactionRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `targetType` | enum | false | FREE_POST, REPOSITORY_POST, COMMENT | |
+ | `targetId` | string | false | 대상 ID | |
+ | `reactionType` | enum | false | LIKE, HELPFUL, TRIED, INSIGHTFUL | |
+ 
+ ### ReactionResponse
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `targetType` | enum | false | FREE_POST, REPOSITORY_POST, COMMENT | |
+ | `targetId` | string | false | 대상 ID | |
+ | `reactionType` | enum | false | LIKE, HELPFUL, TRIED, INSIGHTFUL | |
+ | `active` | boolean | false | 반응 활성화 여부 | |
+ 
+ ### CreateReportRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `targetType` | enum | false | POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | |
+ | `targetId` | string | false | 대상 ID | |
+ | `reasonType` | enum | false | ABUSE, SPAM, OFF_TOPIC, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER | |
+ | `description` | string | true | 상세 신고 설명 | |
+ 
+ ### ReanalyzeRequest
+ | 필드명 | 타입 | nullable | 설명 | 비고 |
+ |---|---|---:|---|---|
+ | `target` | enum | false | SUMMARY, ANALYSIS, ALL | |
+ | `reason` | string | false | 재분석 요청 사유 | |
+ | `force` | boolean | false | 강제 재분석 실행 여부 | |
  ```
- **근거**: 설계서에 빠져있던 하위 DTO 스펙을 구체화하여 계약 충분성을 보완합니다.
- **기대 효과**: 개발자 혼선을 줄이고 명세의 가독성 및 완성도 제고.
- **재검토 조건**: API_SPEC.md 7절에 해당 11종의 DTO 정의 테이블이 정상적으로 포함되어 있는지 확인.

---

### [fix_003] 트렌드 버킷 조회 API의 Response Body 타입을 TrendBucketsResponse로 정정
- **연결된 이슈 ID**: issue_003
- **변경 그룹 ID**: group_api_spec_consistency
- **대상 산출물**: API_SPEC.md > Explore/Trend > 트렌드 버킷 조회
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: API 스펙 문서와 OpenAPI YAML 정의 간의 불일치를 바로잡는 명확화 조치이므로 위험도가 없습니다.
- **제안하는 변경 방향**: API_SPEC.md의 트렌드 버킷 조회 API Response Body 타입을 openapi_draft.yaml 에 정의된 TrendBucketsResponse 객체로 정정합니다.
- **수정 예시 (Diff)**:
  ```diff
  #### 트렌드 버킷 조회
  ...
  - Request Query Parameters: `period`, `bucket`, `agentType`, `language`, `limit`
  - Request Body: 없음
- - Response Body: `TrendBucketResponse[]`
+ - Response Body: `TrendBucketsResponse`
  ```
- **근거**: 설계 문서 간의 연동 데이터 타입을 일치시켜 일관성을 확보합니다.
- **기대 효과**: 클라이언트 파싱 에러 방지 및 명세 신뢰도 확보.
- **재검토 조건**: API_SPEC.md의 트렌드 버킷 조회 API Response Body가 TrendBucketsResponse로 기재되어 있는지 확인.

---

### [fix_004] GET /api/repositories query parameters에 from, to 파라미터 추가
- **연결된 이슈 ID**: issue_004
- **변경 그룹 ID**: group_openapi_param_addition
- **대상 산출물**: openapi_draft.yaml > paths > /api/repositories
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: API 설계서 명세에 이미 포함된 custom 기간 필터를 OpenAPI 사양서에 보강하는 단순 정합성 추가 작업이므로 위험이 없습니다.
- **제안하는 변경 방향**: openapi_draft.yaml의 /api/repositories GET 메소드 파라미터 정의에 from, to 파라미터를 보완합니다.
- **수정 예시 (Diff)**:
  ```diff
          - name: analysisStatus
            in: query
            required: false
            schema:
              $ref: '#/components/schemas/AnalysisStatus'
+         - name: from
+           in: query
+           required: false
+           schema:
+             type: string
+             format: date
+         - name: to
+           in: query
+           required: false
+           schema:
+             type: string
+             format: date
          - $ref: '#/components/parameters/Page'
  ```
- **근거**: custom 기간 검색 설계 명세에 맞추어 API 계약 규격을 완전하게 보강합니다.
- **기대 효과**: custom 기간 필터링 조회가 OpenAPI 스펙을 통해서도 지원 가능.
- **재검토 조건**: openapi_draft.yaml의 /api/repositories GET parameter 정의 내에 from, to 파라미터가 정상 선언되었는지 확인.

---

### [fix_005] ReportResponse DTO의 status enum 값 정정
- **연결된 이슈 ID**: issue_005
- **변경 그룹 ID**: group_api_spec_consistency
- **대상 산출물**: API_SPEC.md > 7. 주요 DTO 정의 > ReportResponse
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 이미 결정 및 반영된 표준 상태 명세를 API_SPEC.md 문서에도 전파 적용하는 단순 정합성 보정이므로 위험도가 없습니다.
- **제안하는 변경 방향**: ReportResponse DTO status 컬럼 설명의 enum 값에서 SUBMITTED를 PENDING으로 변경합니다.
- **수정 예시 (Diff)**:
  ```diff
  ### ReportResponse
  | 필드명 | 타입 | nullable | 설명 | 비고 |
  |---|---|---:|---|---|
  ...
- | `status` | enum | false | SUBMITTED, REVIEWING, RESOLVED, REJECTED | |
+ | `status` | enum | false | PENDING, REVIEWING, RESOLVED, REJECTED | |
  ```
- **근거**: 신고 초기 상태 표준 명세와 API_SPEC.md 사양의 잔여 불일치를 없애고 동일하게 맞춥니다.
- **기대 효과**: 런타임 상태값 오류나 빌드 경고 예방.
- **재검토 조건**: API_SPEC.md 내 ReportResponse DTO status 설명에 PENDING 이 정상 적용되었는지 확인.

---

### [fix_006] AdminReportResponse 및 UpdateAdminReportRequest 내 actionType에 enum 제약 추가
- **연결된 이슈 ID**: issue_006
- **변경 그룹 ID**: group_openapi_enum_addition
- **대상 산출물**: openapi_draft.yaml > components/schemas/AdminReportResponse 및 UpdateAdminReportRequest
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: DB 제약조건의 사양을 API 사양에 동일하게 동기화하고 입력을 제한하는 문서 정합성 강화이므로 소스코드/아키텍처 영향은 없습니다.
- **제안하는 변경 방향**: openapi_draft.yaml의 actionType 필드 정의에 DB check constraint에 매핑되는 enum 값을 지정합니다.
- **수정 예시 (Diff)**:
  ```diff
              actionType:
                type: string
                nullable: true
+               enum: [HIDE, DELETE, RESTORE, RESOLVE_REPORT, REQUEST_REANALYSIS, HIDE_REPOSITORY, UPDATE_STATUS]
  ```
- **근거**: DB check constraint와 OpenAPI 데이터 구조의 완벽한 일관성을 꾀합니다.
- **기대 효과**: 유효하지 않은 actionType 입력으로 인한 DB 에러(CHECK 제약 위반) 예방.
- **재검토 조건**: openapi_draft.yaml의 AdminReportResponse 및 UpdateAdminReportRequest 스키마 내 actionType 에 enum 제약조건이 추가되었는지 확인.


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "DB_SCHEMA.md > 5.3 repositories",
    "change_type": "추가",
    "proposed_change": "repositories 테이블 명세 및 schema_draft.sql에 run_reports_count 컬럼 추가",
    "example": "[수정 전]\n```markdown\n| forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |\n| stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |\n```\n[수정 후]\n```markdown\n| forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |\n| stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |\n| run_reports_count | integer | N | 0 | 실행 보고 횟수 캐시 | `[추정]` |\n```",
    "rationale": "기획 요건인 커뮤니티 검증 추천 버킷의 단일 지표 정렬(run_reports_count DESC)을 위해, 캐싱된 실행 보고 횟수 컬럼을 추가 정의함.",
    "expected_effect": "커뮤니티 검증 추천 버킷 정렬 조회를 단일 인덱스 쿼리로 신속하게 지원 가능.",
    "recheck_condition": "DB_SCHEMA.md 및 schema_draft.sql에 run_reports_count 컬럼이 추가되었는지 확인.",
    "change_risk": "approval_required",
    "change_group_id": "group_db_run_reports_count",
    "risk_reason": "데이터베이스 물리 구조(테이블 컬럼 추가)를 변경하며, 기획상 캐싱 컬럼을 도입하는 내용이므로 인프라 및 DB 스키마 설계 승인이 필요함.",
    "affected_areas": [
      "db",
      "system_design"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의",
    "change_type": "추가",
    "proposed_change": "누락된 DTO 11종의 정의 테이블 추가",
    "example": "[수정 전]\n```markdown\n### NotificationResponse\n...\n\n### CommunityPostResponse\n```\n[수정 후]\n(11종 DTO의 정의 테이블 추가)",
    "rationale": "Endpoint 상세 명세에서 언급하고 있으나 DTO 정의부에서 빠진 DTO 필드 세부 정보를 openapi_draft.yaml 스펙 기준으로 명세하여 충분성을 확보함.",
    "expected_effect": "DTO 설계의 모호함을 줄이고 프론트/백엔드 간 원활한 연동 보장.",
    "recheck_condition": "API_SPEC.md 7절에 11종 DTO에 대한 상세 테이블 정의가 추가되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_dto_completion",
    "risk_reason": "문서 내 누락된 DTO 명세를 추가하는 것으로, 상위 OpenAPI 스펙 문서와의 일관성을 맞추는 단순 정합성 보완 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "API_SPEC.md > Explore/Trend > 트렌드 버킷 조회",
    "change_type": "명확화",
    "proposed_change": "트렌드 버킷 조회 API의 Response Body 타입을 TrendBucketResponse[]에서 TrendBucketsResponse로 정정",
    "example": "[수정 전]\n- Response Body: `TrendBucketResponse[]`\n[수정 후]\n- Response Body: `TrendBucketsResponse`",
    "rationale": "openapi_draft.yaml 에 래퍼 객체 형태로 정의된 TrendBucketsResponse 와 일치시켜 두 문서 간 계약을 통일함.",
    "expected_effect": "클라이언트 코드 자동 생성 및 연동 테스트 시 JSON 포맷 불일치로 인한 오류 예방.",
    "recheck_condition": "API_SPEC.md의 트렌드 버킷 조회 API Response Body가 TrendBucketsResponse로 되어 있는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_spec_consistency",
    "risk_reason": "API 스펙 문서와 OpenAPI YAML 정의 간의 불일치를 바로잡는 명확화 조치임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "openapi_draft.yaml > paths > /api/repositories",
    "change_type": "추가",
    "proposed_change": "GET /api/repositories query parameters에 from, to 파라미터 추가",
    "example": "[수정 전]\n```yaml\n        - name: analysisStatus\n          in: query\n          required: false\n          schema:\n            $ref: '#/components/schemas/AnalysisStatus'\n        - $ref: '#/components/parameters/Page'\n```\n[수정 후]\n```yaml\n        - name: analysisStatus\n          in: query\n          required: false\n          schema:\n            $ref: '#/components/schemas/AnalysisStatus'\n        - name: from\n          in: query\n          required: false\n          schema:\n            type: string\n            format: date\n        - name: to\n          in: query\n          required: false\n          schema:\n            type: string\n            format: date\n        - $ref: '#/components/parameters/Page'\n```",
    "rationale": "API_SPEC.md에 정의되어 있고 custom 기간 조회 시 필수적인 from, to 쿼리 파라미터를 OpenAPI 스펙에 반영하여 정합성을 일치시킴.",
    "expected_effect": "OpenAPI 스펙 및 자동 생성 SDK 상에서 custom 기간 범위 지정 검색 지원 가능.",
    "recheck_condition": "openapi_draft.yaml의 /api/repositories GET 메소드에 from, to 파라미터가 선언되어 있는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_openapi_param_addition",
    "risk_reason": "API 설계서 명세에 이미 포함된 custom 기간 필터를 OpenAPI 사양서에 보강하는 단순 정합성 추가 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "API_SPEC.md > 7. 주요 DTO 정의 > ReportResponse",
    "change_type": "명확화",
    "proposed_change": "ReportResponse DTO의 status enum 값을 PENDING, REVIEWING, RESOLVED, REJECTED 로 정정",
    "example": "[수정 전]\n| `status` | enum | false | SUBMITTED, REVIEWING, RESOLVED, REJECTED | |\n[수정 후]\n| `status` | enum | false | PENDING, REVIEWING, RESOLVED, REJECTED | |\n",
    "rationale": "이전 런에서 의결된 신고 상태 표준(PENDING)에 따라 API_SPEC.md의 잔여 SUBMITTED 텍스트를 PENDING으로 보정함.",
    "expected_effect": "신고 상태 표준화에 따른 런타임 저장 에러 및 코드 불일치 차단.",
    "recheck_condition": "API_SPEC.md의 ReportResponse DTO status 컬럼 설명 내에 PENDING 이 적용되어 있는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_api_spec_consistency",
    "risk_reason": "이미 결정 및 반영된 표준 상태 명세를 API_SPEC.md 문서에도 전파 적용하는 정합성 보정 작업임.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "openapi_draft.yaml > components/schemas/AdminReportResponse",
    "change_type": "명확화",
    "proposed_change": "AdminReportResponse 및 UpdateAdminReportRequest 내 actionType에 enum 제약 추가",
    "example": "[수정 전]\n```yaml\n            actionType:\n              type: string\n              nullable: true\n```\n[수정 후]\n```yaml\n            actionType:\n              type: string\n              nullable: true\n              enum: [HIDE, DELETE, RESTORE, RESOLVE_REPORT, REQUEST_REANALYSIS, HIDE_REPOSITORY, UPDATE_STATUS]\n```",
    "rationale": "DB 제약조건과 일치하는 enum을 OpenAPI 스펙에 상세 기재하여 클라이언트 입력 검증을 명확화함.",
    "expected_effect": "유효하지 않은 actionType 입력으로 인한 DB 에러(CHECK 제약 위반) 예방.",
    "recheck_condition": "openapi_draft.yaml 의 해당 Schema 내 actionType 에 enum 제약이 추가되었는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_openapi_enum_addition",
    "risk_reason": "DB 제약조건의 사양을 API 사양에 동일하게 동기화하고 입력을 제한하는 문서 정합성 강화 작업임.",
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
