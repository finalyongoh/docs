# Fix 적용 기록: run_20260614_001 (최종 적용 완료)

## 자동 적용
- **`group_clarity_alignment`**:
  - **적용 내용**: 부정적 서술형 표현 배제 및 간결한 긍정문 작성 지침에 따라 어긋난 문구들을 긍정적이고 명확한 문구로 일괄 수정
  - **수정 파일**:
    - `artifacts/current/요구사항정의서.md` (before: `49aac2...`, after: `2d7038...`)
    - `artifacts/current/시스템설계서.md` (before: `07e35c...`, after: `a97d4e...`)
    - `artifacts/current/MVP_SCOPE.md` (before: `8ba80e...`, after: `1ca921...`)
  - **근거**: 부정형 표현 제거 및 concise wording을 통한 기획/개발 가독성 및 명확성 극대화

## 승인 적용 (Approved & Applied)
- **`group_read_status_alignment`**:
  - **적용 내용**: 관심 레포지토리의 `FOLLOW_UP` 읽음 상태 컬럼 추가 관련 데이터베이스 DDL 스키마 제약조건 변경 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
  - **승인 사유**: 관심 레포지토리 읽음 상태 추가 승인

- **`group_notification_type_alignment`**:
  - **적용 내용**: 알림 유형의 DDL 제약조건과 OpenAPI `NotificationResponse.type` 간의 매핑 명칭 동기화 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
  - **승인 사유**: 알림 유형 명칭 동기화 승인

- **`group_batch_job_alignment`**:
  - **적용 내용**: 배치 작업 유형 컬럼 제약조건 값을 OpenAPI의 `BatchJobType`과 일치시키고 재분석(`REANALYSIS`) 작업을 추가 반영하기 위한 DDL 변경 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
  - **승인 사유**: 배치 작업 유형 명칭 일치 및 재분석 누락 보완 승인

- **`group_batch_status_alignment`**:
  - **적용 내용**: 배치 작업 상태 철자('CANCELLED') 및 `PARTIAL_SUCCESS` 상태 통일을 위한 DDL/OpenAPI 동시 스펙 수정 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
    - `artifacts/current/openapi_draft.yaml` (before: `aa2833...`, after: `5f3cf9...`)
  - **승인 사유**: 배치 작업 상태 철자 및 구성 교정 승인

- **`group_evidence_status_alignment`**:
  - **적용 내용**: DTO의 분석 근거 대조 상태 enum 값들과 DDL CHECK constraint 명칭을 정합시키기 위한 API 명세서 변경 반영
  - **수정 파일**:
    - `artifacts/current/API_SPEC.md` (before: `1cb3ae...`, after: `158eb5...`)
  - **승인 사유**: 분석 근거 대조 상태 DTO 스펙 동기화 승인

- **`group_report_target_alignment`**:
  - **적용 내용**: 신고 대상의 DDL CHECK 제약조건과 OpenAPI 스펙(`ReportTargetType`)을 다형성 관계에 따라 일치시키기 위한 DDL 변경 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
  - **승인 사유**: 신고 대상 다형성 관계 정리 승인

- **`group_report_reason_alignment`**:
  - **적용 내용**: 신고 사유 enum 값의 명칭과 범위를 동기화하기 위한 DDL 제약조건 수정 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
  - **승인 사유**: 신고 사유 유형 정렬 승인

- **`group_agent_type_docs_alignment`**:
  - **적용 내용**: AI가 출력하는 분석 결과 저장 및 검증 스키마를 DB/API 스펙과 통일성 있게 일치시키는 AI 명세 스키마 수정 반영
  - **수정 파일**:
    - `artifacts/current/AI_ANALYSIS_SPEC.md` (before: `431428...`, after: `831245...`)
  - **승인 사유**: AI 스펙 분류 체계 정합성 조절 승인

- **`group_stars_7d_addition`**:
  - **적용 내용**: 최근 7일 Star 증가량 기준의 급상승 랭킹 성능 보장을 위한 컬럼 추가 및 인덱스 신설 반영
  - **수정 파일**:
    - `artifacts/current/schema_draft.sql` (before: `fb5cc4...`, after: `394d23...`)
  - **승인 사유**: 급상승 랭킹을 위한 컬럼 및 인덱스 설계 반영 승인

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_clarity_alignment",
      "suggestion_ids": ["fix_010"],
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
      "suggestion_ids": ["fix_001"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        }
      ],
      "rationale": "read_statuses 테이블의 status CHECK 제약조건에 'FOLLOW_UP' 상태를 추가하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
      "approval_summary": "관심 레포지토리 읽음 상태 추가 승인"
    },
    {
      "change_group_id": "group_notification_type_alignment",
      "suggestion_ids": ["fix_002"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        }
      ],
      "rationale": "notifications 테이블의 type CHECK 제약조건을 OpenAPI의 enum 값에 정합하도록 변경하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
      "approval_summary": "알림 유형 명칭 동기화 승인"
    },
    {
      "change_group_id": "group_batch_job_alignment",
      "suggestion_ids": ["fix_003"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        }
      ],
      "rationale": "collection_jobs 테이블의 job_type CHECK 제약조건에 정의된 값들을 OpenAPI의 BatchJobType과 일치하도록 수정하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
      "approval_summary": "배치 작업 유형 명칭 일치 및 재분석 누락 보완 승인"
    },
    {
      "change_group_id": "group_batch_status_alignment",
      "suggestion_ids": ["fix_004"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        },
        {
          "path": "artifacts/current/openapi_draft.yaml",
          "before_sha256": "aa2833abd5fa29944b22f9b5d309e80fba91969bf6e7a08db07be18b37b50676",
          "after_sha256": "5f3cf9bd9c6e8f09b132b84d45a198a5e9cd48b5d2fdb41e19dc9d1994617d3d"
        }
      ],
      "rationale": "collection_jobs 테이블의 status CHECK 제약조건 철자를 'CANCELLED'로 수정하고, openapi_draft.yaml의 BatchJobStatus enum 정의에 'PARTIAL_SUCCESS'를 추가하여 두 명세를 일치시키는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
      "approval_summary": "배치 작업 상태 철자 및 구성 교정 승인"
    },
    {
      "change_group_id": "group_evidence_status_alignment",
      "suggestion_ids": ["fix_005"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/API_SPEC.md",
          "before_sha256": "1cb3ae4ad0cc3f7d967b5c0c0265ce364bbc02d9b399cf999793262fcf795232",
          "after_sha256": "158eb53d67b49406ab7cfc5efa1a8b716aba679370c5b2810a86d12ab38e63da"
        }
      ],
      "rationale": "API_SPEC.md의 AnalysisClaimDto.evidenceStatus enum 값을 데이터베이스 스키마와 정합하도록 수정하는 건은 API 스펙 및 설계 문서의 명세를 일치시키는 작업으로 승인이 필요합니다.",
      "approval_summary": "분석 근거 대조 상태 DTO 스펙 동기화 승인"
    },
    {
      "change_group_id": "group_report_target_alignment",
      "suggestion_ids": ["fix_006"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        }
      ],
      "rationale": "reports 테이블의 target_type CHECK 제약조건을 OpenAPI의 ReportTargetType 및 기타 관리자가 신고 대상으로 취급할 도메인 모델과 부합하도록 정렬하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
      "approval_summary": "신고 대상 다형성 관계 정리 승인"
    },
    {
      "change_group_id": "group_report_reason_alignment",
      "suggestion_ids": ["fix_007"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        }
      ],
      "rationale": "reports 테이블의 reason_type CHECK 제약조건을 OpenAPI의 ReportReasonType과 일치하도록 동기화하는 건은 데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
      "approval_summary": "신고 사유 유형 정렬 승인"
    },
    {
      "change_group_id": "group_agent_type_docs_alignment",
      "suggestion_ids": ["fix_008"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/AI_ANALYSIS_SPEC.md",
          "before_sha256": "431428b06ddd5c31566f5ed32f489f279ef5b089b335ce77fc5fc30732ea87c4",
          "after_sha256": "831245e57ca2563068fe6389cf258ebd62586cb8e137b3bde1fca9e8b8393268"
        }
      ],
      "rationale": "AI_ANALYSIS_SPEC.md의 agent_type 스키마에 정의된 enum 값을 DB 및 API 스펙에 부합하도록 수정하는 건은 인터페이스 및 산출물 전반의 에이전트 분류 체계 동기화가 필요하여 승인이 요구됩니다.",
      "approval_summary": "AI 스펙 분류 체계 정합성 조절 승인"
    },
    {
      "change_group_id": "group_stars_7d_addition",
      "suggestion_ids": ["fix_009"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/schema_draft.sql",
          "before_sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c",
          "after_sha256": "394d23b5aa3b4ce7076e016bd0f79755ebc2f45060feb4bf00ebd297393392aa"
        }
      ],
      "rationale": "repositories 테이블에 stars_7d 컬럼을 추가하고, 이에 대한 정렬 성능 최적화를 위해 내림차순 인덱스를 신설하는 건은 데이터베이스 DDL 테이블 정의 및 인덱스 수정이 수반되므로 승인이 필요합니다.",
      "approval_summary": "급상승 랭킹을 위한 컬럼 및 인덱스 설계 반영 승인"
    }
  ]
}
```
