# Fix 적용 기록: run_20260614_001

## 자동 적용
- **`group_clarity_alignment`**:
  - **적용 내용**: 부정적 서술형 표현 배제 및 간결한 긍정문 작성 지침에 따라 어긋난 문구들을 긍정적이고 명확한 문구로 일괄 수정
  - **수정 파일**:
    - `artifacts/current/요구사항정의서.md` (before: `49aac2...`, after: `2d7038...`)
    - `artifacts/current/시스템설계서.md` (before: `07e35c...`, after: `a97d4e...`)
    - `artifacts/current/MVP_SCOPE.md` (before: `8ba80e...`, after: `1ca921...`)
  - **근거**: 부정형 표현 제거 및 concise wording을 통한 기획/개발 가독성 및 명확성 극대화

## 승인 대기
- **`group_read_status_alignment`**:
  - **승인 필요 이유**: 관심 레포지토리의 `FOLLOW_UP` 읽음 상태 컬럼 추가 관련 데이터베이스 DDL 스키마 제약조건 변경 승인
  - **영향 영역**: `db`, `system_design`
  - **제안 요약**: `read_statuses` 테이블의 `status` CHECK 제약조건에 `'FOLLOW_UP'` 추가
- **`group_notification_type_alignment`**:
  - **승인 필요 이유**: 알림 유형의 DDL 제약조건과 OpenAPI `NotificationResponse.type` 간의 매핑 명칭 동기화 승인
  - **영향 영역**: `db`, `api`
  - **제안 요약**: DDL `notifications.type` CHECK 제약조건을 OpenAPI 스펙(`RELEASE`, `STAR_SURGE` 등)에 일치시킴
- **`group_batch_job_alignment`**:
  - **승인 필요 이유**: 배치 작업 유형 컬럼 제약조건 값을 OpenAPI의 `BatchJobType`과 일치시키고 재분석(`REANALYSIS`) 작업을 추가 반영하기 위한 DDL 변경 승인
  - **영향 영역**: `db`, `api`
  - **제안 요약**: `collection_jobs.job_type` CHECK 제약조건 명칭을 `COLLECT`, `SUMMARY` 등으로 일원화하고 `REANALYSIS` 추가
- **`group_batch_status_alignment`**:
  - **승인 필요 이유**: 배치 작업 상태 철자('CANCELLED') 및 `PARTIAL_SUCCESS` 상태 통일을 위한 DDL/OpenAPI 동시 스펙 수정 승인
  - **영향 영역**: `db`, `api`
  - **제안 요약**: DDL status check에 `'CANCELLED'` 철자 반영 및 `openapi_draft.yaml`의 `BatchJobStatus` enum에 `'PARTIAL_SUCCESS'` 추가
- **`group_evidence_status_alignment`**:
  - **승인 필요 이유**: DTO의 분석 근거 대조 상태 enum 값들과 DDL CHECK constraint 명칭을 정합시키기 위한 API 명세서 변경 승인
  - **영향 영역**: `api`, `docs_only`
  - **제안 요약**: `API_SPEC.md`의 `AnalysisClaimDto.evidenceStatus` enum 값을 `supported`, `partially_supported`, `unsupported`, `unknown`으로 교정
- **`group_report_target_alignment`**:
  - **승인 필요 이유**: 신고 대상의 DDL CHECK 제약조건과 OpenAPI 스펙(`ReportTargetType`)을 다형성 관계에 따라 일치시키기 위한 DDL 변경 승인
  - **영향 영역**: `db`, `api`, `system_design`
  - **제안 요약**: DDL `reports.target_type` 제약조건을 `'POST'`, `'COMMENT'`, `'ANALYSIS'`, `'REPOSITORY_CARD'`, `'USER'`, `'SYSTEM'`으로 수정
- **`group_report_reason_alignment`**:
  - **승인 필요 이유**: 신고 사유 enum 값의 명칭과 범위를 동기화하기 위한 DDL 제약조건 수정 승인
  - **영향 영역**: `db`, `api`
  - **제안 요약**: `reports.reason_type` 제약조건 값을 `'SPAM'`, `'ABUSE'`, `'OFF_TOPIC'`, `'ANALYSIS_ERROR'`, `'EVIDENCE_SUGGESTION'`, `'OTHER'`로 교정
- **`group_agent_type_docs_alignment`**:
  - **승인 필요 이유**: AI가 출력하는 분석 결과 저장 및 검증 스키마를 DB/API 스펙과 통일성 있게 일치시키는 AI 명세 스키마 수정 승인
  - **영향 영역**: `docs_only`, `system_design`
  - **제안 요약**: `AI_ANALYSIS_SPEC.md`의 `agent_type` enum 값을 `MCP`, `Skill`, `Eval`, `ToolUse` 등의 대분류로 수정
- **`group_stars_7d_addition`**:
  - **승인 필요 이유**: 최근 7일 Star 증가량 기준의 급상승 랭킹 성능 보장을 위한 인프라/설계(컬럼 추가 및 인덱스 신설) 변경 승인
  - **영향 영역**: `db`, `system_design`
  - **제안 요약**: `repositories` 테이블에 `stars_7d` 컬럼을 신설하고 내림차순 정렬을 위한 `idx_repositories_stars_7d` 인덱스 추가

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_clarity_alignment",
      "suggestion_ids": [
        "fix_010"
      ],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/요구사항정의서.md",
          "before_sha256": "49aac22fe37615e6575a35f0a19d62b45ede0ea78232aa06e0ed3c4020d29be1",
          "after_sha256": "2d7038567bb3823108e9457bf0e1d186080563e721150ab4255864169464a77d"
        },
        {
          "path": "artifacts/current/시스템설계서.md",
          "before_sha256": "07e35c35d0c0e0b4eead3fe8c6ae2b3a92baf77406771f890a71565658e69bd9",
          "after_sha256": "a97d4e223448d761a75813238f9fc2e13aa21a52b289761fd3ce8272054fd29f"
        },
        {
          "path": "artifacts/current/MVP_SCOPE.md",
          "before_sha256": "8ba80e7ecb7364aab617441ba22be7de92687bb0b0a7e97be5a49bfb97d142ce",
          "after_sha256": "1ca921b2257f681ee7145f88901bc4e8baa3e195819127c6df213919ecdcd148"
        }
      ],
      "rationale": "부정형 및 장황한 표현을 배제하고 positive 및 concise definition으로 수정하여 명확성을 극대화합니다."
    },
    {
      "change_group_id": "group_read_status_alignment",
      "suggestion_ids": [
        "fix_001"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "read_statuses 테이블의 status CHECK 제약조건에 'FOLLOW_UP' 상태를 추가하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_notification_type_alignment",
      "suggestion_ids": [
        "fix_002"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "notifications 테이블의 type CHECK 제약조건을 OpenAPI의 enum 값에 정합하도록 변경하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_batch_job_alignment",
      "suggestion_ids": [
        "fix_003"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "collection_jobs 테이블의 job_type CHECK 제약조건에 정의된 값들을 OpenAPI의 BatchJobType과 일치하도록 수정하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_batch_status_alignment",
      "suggestion_ids": [
        "fix_004"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "collection_jobs 테이블의 status CHECK 제약조건 철자를 'CANCELLED'로 수정하고, openapi_draft.yaml의 BatchJobStatus enum 정의에 'PARTIAL_SUCCESS'를 추가하여 두 명세를 일치시키는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_evidence_status_alignment",
      "suggestion_ids": [
        "fix_005"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "API_SPEC.md의 AnalysisClaimDto.evidenceStatus enum 값을 데이터베이스 스키마와 정합하도록 수정하는 건은 API 스펙 및 설계 문서의 명세를 일치시키는 작업으로 승인이 필요합니다."
    },
    {
      "change_group_id": "group_report_target_alignment",
      "suggestion_ids": [
        "fix_006"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "reports 테이블의 target_type CHECK 제약조건을 OpenAPI의 ReportTargetType 및 기타 관리자가 신고 대상으로 취급할 도메인 모델과 부합하도록 정렬하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_report_reason_alignment",
      "suggestion_ids": [
        "fix_007"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "reports 테이블의 reason_type CHECK 제약조건을 OpenAPI의 ReportReasonType과 일치하도록 동기화하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_agent_type_docs_alignment",
      "suggestion_ids": [
        "fix_008"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "AI_ANALYSIS_SPEC.md의 agent_type 스키마에 정의된 enum 값을 DB 및 API 스펙에 부합하도록 수정하는 건은 인터페이스 및 산출물 전반의 에이전트 분류 체계 동기화가 필요하여 승인이 요구됩니다."
    },
    {
      "change_group_id": "group_stars_7d_addition",
      "suggestion_ids": [
        "fix_009"
      ],
      "change_risk": "approval_required",
      "status": "approval_pending",
      "affected_files": [],
      "rationale": "repositories 테이블에 stars_7d 컬럼을 추가하고, 이에 대한 정렬 성능 최적화를 위해 내림차순 인덱스를 신설하는 건은 데이터베이스 DDL 테이블 정의 및 인덱스 수정이 수반되므로 승인이 필요합니다."
    }
  ]
}
```
