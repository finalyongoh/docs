# Fix 적용 기록: run_20260614_004

## 자동 적용
- **`group_report_status_sync`**:
  - **적용 내용**: `ReportStatus` enum의 `SUBMITTED`를 `PENDING`으로 명칭 동기화
  - **수정 파일**:
    - `artifacts/current/openapi_draft.yaml` (before: `ad145df7596155d2d666ec73caaebbd4f175e1505f479af1f994f972d2e89918`, after: `3324b5bf5ca482cfe7cc972677d6f8cc7eab0040e9aece9ccd5005bc6222148e`)
  - **근거**: 데이터베이스 reports.status CHECK 제약조건과 API 사양을 일치시켜 런타임 저장 오류를 방지합니다.

- **`group_user_status_sync`**:
  - **적용 내용**: `UserResponse` DTO의 `status` 설명 문구를 실제 표준인 `ACTIVE, WITHDRAWN, SUSPENDED`로 정정
  - **수정 파일**:
    - `artifacts/current/API_SPEC.md` (before: `158eb53d67b49406ab7cfc5efa1a8b716aba679370c5b2810a86d12ab38e63da`, after: `33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2`)
  - **근거**: 설계 명세서 상의 DTO 설명 불일치 오기를 실제 DB 상태 CHECK constraint 및 OpenAPI 규격으로 일치시킵니다.

- **`group_reanalyze_request_sync`**:
  - **적용 내용**: 재분석 API 요청 JSON 예시에 `target` 및 `force` 필드 보완 추가
  - **수정 파일**:
    - `artifacts/current/시스템설계서.md` (before: `a97d4e223448d761a75813238f9fc2e13aa21a52b289761fd3ce8272054fd29f`, after: `a0f30a8656913c1b1c1a65a28ccd3753040d35114e0d05d4d6329fbccb514b54`)
  - **근거**: 재분석 요청 API 백엔드 DTO 규격과 상위 흐름 문서인 시스템설계서 상의 API 요청 가이드를 동기화합니다.

- **`group_spelling_alignment`**:
  - **적용 내용**: job_status 후보 상태값 철자를 `CANCELED`에서 `CANCELLED`로 변경
  - **수정 파일**:
    - `artifacts/current/DB_SCHEMA.md` (before: `5cf703b8994656315b97f2d3cfdc464f479974c9d136602bf94f4fb3cf4e8799`, after: `e61e3f0a595d3bb338cb5867f4b102d92458d5aca9ae497c7ce3e22870deb4c0`)
  - **근거**: DDL SQL 스크립트 및 OpenAPI 명세에 사용된 CANCELLED 철자와 설계서의 철자 오기를 정합화합니다.

## 승인 대기
- **`group_reaction_schema_sync`**:
  - **승인 필요 이유**: API 명세 상의 유효성 검증 규칙을 변경하여 반응 대상과 반응 유형 enum 값을 확장하는 건은 프론트엔드와 백엔드의 반응 요청 처리 기능 구현과 API 스펙 합의를 위해 사람의 승인이 필요합니다.
  - **영향 영역**: `api`, `product_scope`
  - **제안 요약**: CreateReactionRequest 스키마의 targetType enum에 FREE_POST, REPOSITORY_POST를 추가하고 reactionType enum에 HELPFUL, TRIED, INSIGHTFUL을 추가하여 DB 물리 제약조건 값과 동기화
- **`group_comment_polymorphism_support`**:
  - **승인 필요 이유**: API 응답 계약에 새로운 필드가 추가되어 프론트엔드와 백엔드의 데이터 모델 변경 및 추가 매핑이 필요하므로 사람의 승인이 필요합니다.
  - **영향 영역**: `api`, `product_scope`
  - **제안 요약**: CommentResponse DTO 및 스키마에 댓글이 속한 원글의 게시판 카테고리를 식별할 수 있는 postType 필드 추가

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_reaction_schema_sync",
      "suggestion_ids": ["fix_001"],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "CreateReactionRequest 스키마의 targetType 및 reactionType enum 값들을 DB 제약조건과 기획 설계서 스펙에 맞게 FREE_POST, REPOSITORY_POST, COMMENT 및 LIKE, HELPFUL, TRIED, INSIGHTFUL로 확장하는 건은 API 요청 유효성 검증 규칙을 변경하므로, 프론트/백엔드의 반응 요청 처리 기능 구현과 API 스펙 합의를 위해 사람의 승인이 필요합니다."
    },
    {
      "change_group_id": "group_report_status_sync",
      "suggestion_ids": ["fix_002"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/openapi_draft.yaml",
          "before_sha256": "ad145df7596155d2d666ec73caaebbd4f175e1505f479af1f994f972d2e89918",
          "after_sha256": "3324b5bf5ca482cfe7cc972677d6f8cc7eab0040e9aece9ccd5005bc6222148e"
        }
      ],
      "rationale": "openapi_draft.yaml 내 ReportStatus enum 및 DTO 스펙의 SUBMITTED 문자열을 DB 물리 제약조건 값인 PENDING으로 변경하여 데이터베이스와 API 응답 계약 상의 초기 접수 상태 명칭을 동기화합니다."
    },
    {
      "change_group_id": "group_user_status_sync",
      "suggestion_ids": ["fix_003"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/API_SPEC.md",
          "before_sha256": "158eb53d67b49406ab7cfc5efa1a8b716aba679370c5b2810a86d12ab38e63da",
          "after_sha256": "33b9f8ffac16d31659997080b78cc5cf545974f89b2bd69b4586be4cb8d33fc2"
        }
      ],
      "rationale": "UserResponse DTO 정의 표에서 status 필드의 비고/설명 중 ACTIVE, BLOCKED, DELETED를 DB 및 OpenAPI 표준값인 ACTIVE, WITHDRAWN, SUSPENDED로 정정하여 명세를 동기화합니다."
    },
    {
      "change_group_id": "group_reanalyze_request_sync",
      "suggestion_ids": ["fix_004"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/시스템설계서.md",
          "before_sha256": "a97d4e223448d761a75813238f9fc2e13aa21a52b289761fd3ce8272054fd29f",
          "after_sha256": "a0f30a8656913c1b1c1a65a28ccd3753040d35114e0d05d4d6329fbccb514b54"
        }
      ],
      "rationale": "재분석 요청 API의 Request JSON 예시에 필수 속성인 target 필드와 선택 속성인 force 필드를 추가하여 백엔드 DTO(ReanalyzeRequest) 규격과 시스템설계서 상의 API 요청 가이드라인을 일치시킵니다."
    },
    {
      "change_group_id": "group_spelling_alignment",
      "suggestion_ids": ["fix_005"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/DB_SCHEMA.md",
          "before_sha256": "5cf703b8994656315b97f2d3cfdc464f479974c9d136602bf94f4fb3cf4e8799",
          "after_sha256": "e61e3f0a595d3bb338cb5867f4b102d92458d5aca9ae497c7ce3e22870deb4c0"
        }
      ],
      "rationale": "DB_SCHEMA.md 문서 내 job_status 표에 기재된 CANCELED 영문 스펠링을 DDL 스크립트 및 OpenAPI 명세의 CANCELLED로 정정하여 철자를 일치시킵니다."
    },
    {
      "change_group_id": "group_comment_polymorphism_support",
      "suggestion_ids": ["fix_006"],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "CommentResponse DTO 및 스키마에 댓글이 속한 원글의 게시판 카테고리를 식별하기 위한 postType 필드를 보완하는 건은 API 응답 계약에 새로운 필드가 추가되므로, 프론트엔드와 백엔드의 데이터 모델 변경 및 추가 매핑을 위해 사람의 승인이 필요합니다."
    }
  ]
}
```
