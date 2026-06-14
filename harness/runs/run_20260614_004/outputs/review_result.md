# 리뷰 결과: run_20260614_004

- **평가 기준 버전**: 1.0
- **수행 일시**: 2026-06-14T23:36:08+09:00

## 1. 요약
본 리뷰는 AgentHub의 최신 설계 문서(시스템정의서, 요구사항정의서, 유즈케이스, 시스템설계서, MVP_SCOPE, DB_SCHEMA, API_SPEC, openapi_draft.yaml, schema_draft.sql 등)를 대상으로 진행되었습니다.
전반적으로 문서 간 계층 구조와 MVP의 책임 경계(Summary와 Analysis 분리 등)가 일관되게 정의되어 있으나, 구체적인 API 스펙(`openapi_draft.yaml`), 백엔드 DTO 명세(`API_SPEC.md`, `시스템설계서.md`), 그리고 데이터베이스 물리 스키마(`schema_draft.sql`, `DB_SCHEMA.md`) 간에 상태값(enum), 요청 파라미터 구조, 다형성 연동 필드 등에서 일부 정합성 불일치가 식별되었습니다.
특히 커뮤니티 반응(Reactions)과 신고(Reports) 기능의 경우, API 스펙의 유효성 제약조건이 DB의 물리적 CHECK 제약조건보다 과도하게 축소되어 있어 런타임 저장 에러를 유발할 위험이 있어 우선 수정을 권장합니다.

## 2. 입력 산출물 상태
검토된 산출물 목록과 각 문서의 무결성/상태를 기술합니다.
- **시스템정의서**: 정상 (배치 주기, 역할 정의, AI 분석 비용 통제 정책 일관성 확인)
- **요구사항정의서**: 정상 (F01~F25 기능적 요구사항과 NF01~NF10 비기능적 요구사항 일관성 확인)
- **유즈케이스**: 정상 (UC-01~UC-12 액터 및 흐름 정의 일관성 확인)
- **시스템설계서**: 보완 필요 (6.2.9절 재분석 API 요청 바디 포맷이 하위 규격과 상이함)
- **DB_SCHEMA 및 schema_draft.sql**: 보완 필요 (스펠링 오기 및 polymorphic target 처리 보완 제안)
- **API_SPEC 및 openapi_draft.yaml**: 보완 필요 (DTO 및 API contract 스키마 상의 enum 제약값 불일치)

## 3. 핵심 이슈
다음 단계 진행에 실질적인 지장을 주는 Critical/Major 등급의 이슈를 나열합니다.

### [issue_001] 반응 생성 요청 스키마와 DB reactions 테이블 제약조건 간의 정합성 불일치
- **심각도**: Major
- **관점**: 정합성
- **위치**: DB_SCHEMA.md > 6.2 상태값 후보 / openapi_draft.yaml > components/schemas/CreateReactionRequest
- **이유**: `schema_draft.sql` L8853 및 `DB_SCHEMA.md` 6.2절에 따르면 반응 대상(`target_type`)은 `('FREE_POST', 'REPOSITORY_POST', 'COMMENT')`이며, 반응 유형(`reaction_type`)은 `('LIKE', 'HELPFUL', 'TRIED', 'INSIGHTFUL')`로 정의되어 있습니다. 반면 `openapi_draft.yaml`의 `CreateReactionRequest` (L8354)에서는 `targetType`을 `[POST, COMMENT]`, `reactionType`을 `[LIKE]`로만 제약하고 있어, DB 제약조건과 API 사양이 일치하지 않습니다.
- **영향**: 기획상 설계된 다양한 반응(유용함, 사용해봄, 통찰력 등)을 생성할 수 없으며, API를 통해 유효하지 않은 targetType이나 reactionType 요청이 백엔드로 전달되어 DB 저장 과정에서 CHECK 제약조건 위반으로 트랜잭션 실패 에러가 발생합니다.
- **재검토 조건**: `openapi_draft.yaml` 내 `CreateReactionRequest` 스키마 정의에서 `targetType` enum 값에 `FREE_POST`와 `REPOSITORY_POST`가 포함되고, `reactionType` enum 값에 `LIKE, HELPFUL, TRIED, INSIGHTFUL`이 정상 추가되었는지 확인.

### [issue_002] 신고 상태(ReportStatus)의 초기 상태 정의 불일치 (PENDING vs SUBMITTED)
- **심각도**: Major
- **관점**: 정합성
- **위치**: DB_SCHEMA.md > 6.2 상태값 후보 / openapi_draft.yaml > components/schemas/ReportStatus
- **이유**: `schema_draft.sql` L8886 및 `DB_SCHEMA.md`의 `reports.status` 제약조건에는 `'PENDING', 'REVIEWING', 'RESOLVED', 'REJECTED'`가 정의되어 있고 기본값은 `PENDING`입니다. 그러나 `openapi_draft.yaml` L7613의 `ReportStatus` 및 DTO 정의(L8076)에서는 `SUBMITTED, REVIEWING, RESOLVED, REJECTED`를 사용하여 초기 상태값을 `SUBMITTED`로 다르게 표기하고 있습니다.
- **영향**: 사용자 신고 등록 API 호출의 결과로 접수된 신고의 상태(`SUBMITTED`)를 DB에 그대로 저장하려고 시도할 때, DB reports 테이블의 CHECK 제약조건(chk_reports_status)에 걸려 저장 에러가 발생하고 신고 기능이 마비됩니다.
- **재검토 조건**: `openapi_draft.yaml` 내 `ReportStatus` enum 정의에 `SUBMITTED` 대신 `PENDING`이 적용되었는지 확인.

## 4. 확인 질문
*정보가 불충분하여 판단을 보류했거나 사용자의 의도 확인이 필요한 질문들입니다.*
- **해당 없음** (식별된 이슈들은 문서 내부의 물리적/논리적 불일치 근거가 명확하여 즉시 해결 제안이 가능함)

## 5. 수정 권장 항목
품질 개선을 위해 수정을 적극 권장하는 Minor/Suggestion 등급의 이슈들입니다.

### [issue_003] API_SPEC.md 문서 내 UserResponse DTO의 회원 상태(status) 값 정의 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > UserResponse
- **이유**: `API_SPEC.md` L5108에서 `UserResponse.status`는 `ACTIVE, BLOCKED, DELETED`로 정의되어 있으나, `DB_SCHEMA.md` 6.2절, `schema_draft.sql` L8465, `openapi_draft.yaml` L7662 등 다른 산출물 표준 정의에서는 모두 `ACTIVE, WITHDRAWN, SUSPENDED`를 사용하고 있습니다.
- **영향**: 개발자가 DTO 스펙 명세만 보고 로직을 작성할 경우, DB 저장값 매핑에서 불일치 버그를 유발합니다.
- **재검토 조건**: `API_SPEC.md`의 `UserResponse` DTO 테이블의 status 설명에 `ACTIVE, WITHDRAWN, SUSPENDED`가 반영되었는지 확인.

### [issue_004] 시스템설계서.md 내 관리자 재분석 요청 API의 Request Body 포맷 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: 시스템설계서.md > 6.2.9 관리자 재분석 요청 API
- **이유**: `시스템설계서.md` L2253의 Request JSON 예시는 `{ "reason": "string" }` 형태인 반면, `openapi_draft.yaml` L8396 및 `API_SPEC.md` L5043에서는 필수 필드 `target`과 `reason`, 선택 필드 `force`가 정의된 DTO를 정의하고 있습니다.
- **영향**: 상위 설계서의 단일 파라미터 예시를 보고 API를 호출할 경우, 필수 매개변수 누락으로 400 에러를 유발합니다.
- **재검토 조건**: `시스템설계서.md` 6.2.9절의 JSON 구조 예시에 `target` 및 `force`가 반영되었는지 확인.

### [issue_006] CommentResponse DTO 내 댓글의 상위 게시글 유형(postType) 필드 누락
- **심각도**: Minor
- **관점**: 충분성
- **위치**: API_SPEC.md > 7. 주요 DTO 정의 > CommentResponse / openapi_draft.yaml > components/schemas/CommentResponse
- **이유**: `comments` 테이블은 `free_posts`와 `repository_posts`에 다형성 연계되는 다형성 테이블(`post_type + post_id`)이지만, API 응답 모델인 `CommentResponse`에는 `postId`만 제공되고 `postType`에 대한 분류 정보가 누락되어 있습니다.
- **영향**: 사용자 댓글 이력 화면 등에서 특정 댓글을 클릭했을 때, 원본 글이 자유게시판의 글인지 레포지토리 토론의 글인지 알 수 없어 상세 화면으로 정상 연결할 수 없습니다.
- **재검토 조건**: `CommentResponse` DTO 및 OpenAPI 스펙에 `postType` (enum: `[FREE, REPOSITORY]`) 필드가 추가되었는지 확인.

## 6. 과잉 / 삭제 권장 항목
불필요하거나 현 단계에서 과도한 요구사항 및 명세의 삭제 권장 사항입니다.

### [issue_005] 배치 작업 상태 중 'CANCELLED'에 대한 철자 표기 불일치 (CANCELED vs CANCELLED)
- **심각도**: Suggestion
- **관점**: 정합성
- **위치**: DB_SCHEMA.md > 6.2 상태값 후보 / schema_draft.sql > collection_jobs
- **이유**: `DB_SCHEMA.md` L4235에서는 'CANCELED'로, `schema_draft.sql` L8517 및 `openapi_draft.yaml` L7619에서는 'CANCELLED'로 오기가 발생하였습니다.
- **영향**: 상태값 비교 및 코드 매핑 구현 시 철자 다름으로 인한 단순 버그 위험이 있습니다. DB_SCHEMA.md 측의 영문 철자를 CANCELLED로 정정하기를 권장합니다.

## 7. 재검토 조건 요약
이후 재검토 시 각 이슈별로 확인해야 할 체크리스트 요약입니다.
1. `issue_001`: `openapi_draft.yaml`의 `CreateReactionRequest` 내 `targetType` enum에 `FREE_POST`와 `REPOSITORY_POST`가 추가되고, `reactionType` enum에 `HELPFUL`, `TRIED`, `INSIGHTFUL`이 정상 추가되었는지 검증.
2. `issue_002`: `openapi_draft.yaml` 내 `ReportStatus` enum 정의에 `SUBMITTED` 대신 `PENDING`이 적용되었는지 검증.
3. `issue_003`: `API_SPEC.md`의 `UserResponse` DTO 명세 테이블 내 `status` 필드의 설명이 `ACTIVE, WITHDRAWN, SUSPENDED`로 수정되었는지 검증.
4. `issue_004`: `시스템설계서.md` 6.2.9절의 Request JSON 구조 예시에 `target` 및 `force` 필드가 명시되었는지 검증.
5. `issue_005`: `DB_SCHEMA.md`의 `job_status` 표에서 철자가 `CANCELLED`로 변경되었는지 검증.
6. `issue_006`: `CommentResponse` DTO 및 OpenAPI 스키마 내에 `postType` (또는 `boardType`) 필드가 추가되어 직렬화되는지 검증.

## 8. 기준 개선 후보
리뷰를 진행하면서 향후 평가 기준 자체에 추가하거나 보완해야 할 규칙 후보군입니다.
- **API-DB 정합성 자동화 검증 규칙**: API DTO 스펙 문서, OpenAPI YAML 계약서, 그리고 DB 물리 DDL/제약조건 간에 동일 의미를 갖는 상태 코드(enum) 및 요청/응답 형식을 상호 검증하는 다차원 정합성 규칙을 기준에 명문화할 것을 제안합니다.
