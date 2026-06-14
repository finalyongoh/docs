# Fix Packet: run_20260614_001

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
    "sha256": "49aac22fe37615e6575a35f0a19d62b45ede0ea78232aa06e0ed3c4020d29be1"
  },
  {
    "name": "유즈케이스.md",
    "path": "artifacts/current/유즈케이스.md",
    "sha256": "ef189f83e03325e35dd50902fd1369b1c948ca5b27a62d0239b226d12f78f996"
  },
  {
    "name": "시스템설계서.md",
    "path": "artifacts/current/시스템설계서.md",
    "sha256": "07e35c35d0c0e0b4eead3fe8c6ae2b3a92baf77406771f890a71565658e69bd9"
  },
  {
    "name": "MVP_SCOPE.md",
    "path": "artifacts/current/MVP_SCOPE.md",
    "sha256": "8ba80e7ecb7364aab617441ba22be7de92687bb0b0a7e97be5a49bfb97d142ce"
  },
  {
    "name": "DB_SCHEMA.md",
    "path": "artifacts/current/DB_SCHEMA.md",
    "sha256": "b4722fe97bdcd2a0dbf2403d84ec92192d71495d68d7aef5cabb98a4eb677514"
  },
  {
    "name": "API_SPEC.md",
    "path": "artifacts/current/API_SPEC.md",
    "sha256": "1cb3ae4ad0cc3f7d967b5c0c0265ce364bbc02d9b399cf999793262fcf795232"
  },
  {
    "name": "AI_ANALYSIS_SPEC.md",
    "path": "artifacts/current/AI_ANALYSIS_SPEC.md",
    "sha256": "431428b06ddd5c31566f5ed32f489f279ef5b089b335ce77fc5fc30732ea87c4"
  },
  {
    "name": "openapi_draft.yaml",
    "path": "artifacts/current/openapi_draft.yaml",
    "sha256": "aa2833abd5fa29944b22f9b5d309e80fba91969bf6e7a08db07be18b37b50676"
  },
  {
    "name": "schema_draft.sql",
    "path": "artifacts/current/schema_draft.sql",
    "sha256": "fb5cc4201960fffb079d7e73603b0eb1d60d24cd9c18f514318aaaa61731f81c"
  }
]
```

## Fix Plan
### AgentHub 산출물 수정 조치 계획서 (run_20260614_001)

본 문서는 정적 리뷰를 통해 도출된 총 10건의 이슈를 수정 및 반영하기 위한 구체적인 조치 계획서입니다.

---

## 1. 수정 계획 요약

리뷰 결과 식별된 10건의 이슈는 변경 위험도와 영향 범위에 따라 분류하여 반영합니다.

*   **자동 수정 대상 (auto_fix)**: 1건 (이슈 010)
    *   기획 및 가이드라인 문서의 텍스트 명확화 및 자구 교정입니다. 에이전트의 자동 수정을 즉시 적용할 수 있습니다.
*   **승인 후 수정 대상 (approval_required)**: 9건 (이슈 001 ~ 009)
    *   데이터베이스 스키마 DDL (`artifacts/current/schema_draft.sql`), OpenAPI 스펙 (`artifacts/current/openapi_draft.yaml`), API DTO 설계 문서 (`artifacts/current/API_SPEC.md`) 변경 등 실제 시스템 명세의 동기화가 필요한 작업들입니다. 담당자/리뷰어의 명시적인 승인 절차가 요구됩니다.

---

## 2. 상세 변경 계획 (그룹별)

### [Group: group_read_status_alignment] 관심 레포지토리 읽음 상태 추가
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 329)
*   **위험도**: `approval_required`
*   **변경 내용**: `read_statuses` 테이블의 `status` 컬럼에 `'FOLLOW_UP'`이 허용되도록 CHECK 제약 조건을 확장합니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql
-    CONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD'))
+    CONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD', 'FOLLOW_UP'))
```

---

### [Group: group_notification_type_alignment] 알림 유형 명칭 동기화
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 344-350)
*   **위험도**: `approval_required`
*   **변경 내용**: `notifications` 테이블의 `type` 컬럼 제약조건을 OpenAPI의 `NotificationResponse` 알림 유형 스펙과 일치하도록 수정합니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql
     CONSTRAINT chk_notifications_type CHECK (type IN (
-        'RELEASE_CREATED',
-        'STAR_SPIKE',
-        'REANALYSIS_NEEDED',
-        'REPORT_PUBLISHED',
-        'ADMIN_NOTICE'
+        'RELEASE',
+        'STAR_SURGE',
+        'REANALYSIS_COMPLETED',
+        'SYSTEM'
     ))
```

---

### [Group: group_batch_job_alignment] 배치 작업 유형 명칭 일치 및 재분석 누락 보완
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 73-80)
*   **위험도**: `approval_required`
*   **변경 내용**: `collection_jobs` 테이블의 `job_type` 컬럼 제약조건 값을 OpenAPI `BatchJobType`과 일치시키고 `REANALYSIS`를 추가합니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql
     CONSTRAINT chk_collection_jobs_type CHECK (job_type IN (
-        'REPOSITORY_COLLECTION',
-        'SUMMARY_GENERATION',
-        'ANALYSIS_QUEUE',
-        'ANALYSIS_WORKER',
-        'REPORT_GENERATION',
-        'NOTIFICATION_DISPATCH'
+        'COLLECT',
+        'SUMMARY',
+        'ANALYSIS',
+        'REPORT',
+        'REANALYSIS'
     )),
```

---

### [Group: group_batch_status_alignment] 배치 작업 상태 철자 및 구성 교정
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 81-83), `artifacts/current/openapi_draft.yaml` (line 1092-1094)
*   **위험도**: `approval_required`
*   **변경 내용**: `collection_jobs` 테이블의 `status` 컬럼 제약조건 내 `'CANCELED'`의 스펠링을 API에 부합하도록 `'CANCELLED'`로 교정하고, `openapi_draft.yaml`의 `BatchJobStatus` enum에 `'PARTIAL_SUCCESS'` 상태를 추가하여 명세를 동기화합니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql
     CONSTRAINT chk_collection_jobs_status CHECK (status IN (
-        'QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELED', 'PARTIAL_SUCCESS'
+        'QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED', 'PARTIAL_SUCCESS'
     )),

-- artifacts/current/openapi_draft.yaml
     BatchJobStatus:
       type: string
-      enum: [QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED]
+      enum: [QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS]
```

---

### [Group: group_evidence_status_alignment] 분석 근거 대조 상태 DTO 스펙 동기화
*   **대상 파일**: `artifacts/current/API_SPEC.md`
*   **위험도**: `approval_required`
*   **변경 내용**: `AnalysisClaimDto.evidenceStatus` enum 정의 값을 실제 DB DDL과 일관성 있게 일치시킵니다.
*   **수정안**:
```diff
-- artifacts/current/API_SPEC.md
- | `evidenceStatus` | enum | true | supported, partial, not_found, unknown | [추정] |
+ | `evidenceStatus` | enum | true | supported, partially_supported, unsupported, unknown | [추정] |
```

---

### [Group: group_report_target_alignment] 신고 대상 다형성 관계 정리
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 440-442)
*   **위험도**: `approval_required`
*   **변경 내용**: `reports` 테이블의 `target_type` 컬럼 제약조건을 API 명세서에 정의된 대상들과 일치시킵니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql
     CONSTRAINT chk_reports_target_type CHECK (target_type IN (
-        'FREE_POST', 'REPOSITORY_POST', 'COMMENT', 'REPOSITORY', 'ANALYSIS', 'USER', 'SYSTEM'
+        'POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'
     )),
```

---

### [Group: group_report_reason_alignment] 신고 사유 유형 정렬
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 443-451)
*   **위험도**: `approval_required`
*   **변경 내용**: `reports` 테이블의 `reason_type` 컬럼 제약조건을 API 명세서 사유 enum 명칭 규격과 동동화시킵니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql
     CONSTRAINT chk_reports_reason_type CHECK (reason_type IN (
-        'SPAM',
-        'ABUSE',
-        'OFF_TOPIC',
-        'WRONG_ANALYSIS',
-        'REANALYSIS_REQUEST',
-        'REPOSITORY_SUGGESTION',
-        'OTHER'
+        'SPAM',
+        'ABUSE',
+        'OFF_TOPIC',
+        'ANALYSIS_ERROR',
+        'EVIDENCE_SUGGESTION',
+        'OTHER'
     )),
```

---

### [Group: group_agent_type_docs_alignment] AI 스펙 분류 체계 정합성 조절
*   **대상 파일**: `artifacts/current/AI_ANALYSIS_SPEC.md`
*   **위험도**: `approval_required`
*   **변경 내용**: JSON Schema 정의 내의 대표 `agent_type` enum 값을 DB/API 스펙과 통일성 있게 대분류 목록으로 수정합니다.
*   **수정안**:
```diff
-- artifacts/current/AI_ANALYSIS_SPEC.md
     "agent_type": {
       "type": ["string", "null"],
       "enum": [
-        "agent_framework",
-        "coding_agent",
-        "browser_agent",
-        "multi_agent_system",
-        "mcp_server",
-        "mcp_client",
-        "agent_skill",
-        "eval_harness",
-        "tool_use_framework",
-        "observability_tracing",
-        "guardrail",
-        "unknown",
-        null
+        "MCP",
+        "Skill",
+        "Eval",
+        "ToolUse",
+        "Framework",
+        "Other",
+        "Unknown",
+        null
       ],
```

---

### [Group: group_stars_7d_addition] 급상승 랭킹을 위한 컬럼 및 인덱스 설계 반영
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 94-130, 501-526)
*   **위험도**: `approval_required`
*   **변경 내용**: `repositories` 테이블에 `stars_7d` 컬럼을 신설하고 내림차순 인덱스를 설계하여 성능을 최적화합니다.
*   **수정안**:
```diff
-- artifacts/current/schema_draft.sql (repositories 테이블 정의)
     stars_total integer NOT NULL DEFAULT 0,
+    stars_7d integer NOT NULL DEFAULT 0,
     forks_total integer NOT NULL DEFAULT 0,

-- artifacts/current/schema_draft.sql (인덱스 섹션)
     CREATE INDEX idx_repositories_stars
         ON repositories(stars_total DESC);
+    CREATE INDEX idx_repositories_stars_7d
+        ON repositories(stars_7d DESC);
```

---

### [Group: group_clarity_alignment] 명확성 향상을 위한 부정/Verbose 표현 교정
*   **대상 파일**: `artifacts/current/요구사항정의서.md`, `artifacts/current/시스템설계서.md`, `artifacts/current/MVP_SCOPE.md`
*   **위험도**: `auto_fix`
*   **변경 내용**: 지침을 준수하여 '~가 아닌', '~을 넘어' 등의 부정형 및 verbose 수식 자구를 긍정형 및 간결한 형태로 고칩니다.
*   **수정안**:
```diff
-- artifacts/current/요구사항정의서.md (F04)
- 단일 랭킹 산식이 아닌 5대 목적별 추천 버킷...
+ 5대 목적별 추천 버킷...

-- artifacts/current/시스템설계서.md (전제조건)
- AI 분석 결과는 확정 진단이 아닌 구조 신호 대조이며...
+ AI 분석 결과는 구조 신호 대조이며...

-- artifacts/current/MVP_SCOPE.md (Phase 2 목표)
- 1차 요약을 넘어 README Claim과 정적 파일/디렉토리 신호를 대조하여...
+ README Claim과 정적 파일/디렉토리 신호를 대조하여...
```


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "schema_draft.sql > read_statuses 테이블",
    "change_type": "명확화",
    "proposed_change": "read_statuses 테이블의 status CHECK 제약조건에 'FOLLOW_UP' 상태를 추가합니다.",
    "example": "[수정 전]\nCONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD'))\n\n[수정 후]\nCONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD', 'FOLLOW_UP'))",
    "rationale": "OpenAPI 명세 및 요구사항에 맞게 DB 제약조건을 동기화하여 FOLLOW_UP 상태 저장 시의 DB 오류를 방지합니다.",
    "expected_effect": "사용자가 FOLLOW_UP 상태로 관심 레포지토리를 설정할 때 발생하는 DDL 제약조건 위반 예외를 해결하고 기능을 정상 작동시킵니다.",
    "recheck_condition": "schema_draft.sql 파일에서 chk_read_statuses_status 제약조건이 ('READ', 'UNREAD', 'FOLLOW_UP')을 포함하는지 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_read_status_alignment",
    "risk_reason": "데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "db",
      "system_design"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "schema_draft.sql > notifications 테이블",
    "change_type": "명확화",
    "proposed_change": "notifications 테이블의 type CHECK 제약조건을 OpenAPI의 enum 값에 정합하도록 변경합니다.",
    "example": "[수정 전]\nCONSTRAINT chk_notifications_type CHECK (type IN (\n    'RELEASE_CREATED',\n    'STAR_SPIKE',\n    'REANALYSIS_NEEDED',\n    'REPORT_PUBLISHED',\n    'ADMIN_NOTICE'\n))\n\n[수정 후]\nCONSTRAINT chk_notifications_type CHECK (type IN (\n    'RELEASE',\n    'STAR_SURGE',\n    'REANALYSIS_COMPLETED',\n    'SYSTEM'\n))",
    "rationale": "DB 테이블의 알림 타입 제약조건을 API 명세의 NotificationResponse.type enum과 일치시켜 런타임 매핑 예외 및 조회 오류를 해결합니다.",
    "expected_effect": "알림 데이터 저장 및 조회 기능의 데이터 일관성이 확보되고 타입 변환 에러가 예방됩니다.",
    "recheck_condition": "schema_draft.sql 파일 내 chk_notifications_type의 CHECK 대상 값이 ('RELEASE', 'STAR_SURGE', 'REANALYSIS_COMPLETED', 'SYSTEM')으로 변경되었는지 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_notification_type_alignment",
    "risk_reason": "데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "db",
      "api"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "schema_draft.sql > collection_jobs 테이블",
    "change_type": "명확화",
    "proposed_change": "collection_jobs 테이블의 job_type CHECK 제약조건에 정의된 값들을 OpenAPI의 BatchJobType과 일치하도록 수정합니다.",
    "example": "[수정 전]\nCONSTRAINT chk_collection_jobs_type CHECK (job_type IN (\n    'REPOSITORY_COLLECTION',\n    'SUMMARY_GENERATION',\n    'ANALYSIS_QUEUE',\n    'ANALYSIS_WORKER',\n    'REPORT_GENERATION',\n    'NOTIFICATION_DISPATCH'\n))\n\n[수정 후]\nCONSTRAINT chk_collection_jobs_type CHECK (job_type IN (\n    'COLLECT',\n    'SUMMARY',\n    'ANALYSIS',\n    'REPORT',\n    'REANALYSIS'\n))",
    "rationale": "배치 작업 유형의 명칭을 API 명세와 일치시켜 관리자 재분석 요청 및 배치 모니터링 시의 DB 무결성 에러를 제거합니다.",
    "expected_effect": "배치 작업 상태 생성 및 기록이 정상적으로 데이터베이스에 적재되고 API 명세와 상호 운용성이 확보됩니다.",
    "recheck_condition": "schema_draft.sql 파일 내 chk_collection_jobs_type 제약조건에 ('COLLECT', 'SUMMARY', 'ANALYSIS', 'REPORT', 'REANALYSIS')가 정확히 지정되어 있는지 검증합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_batch_job_alignment",
    "risk_reason": "데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "db",
      "api"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "schema_draft.sql > collection_jobs 테이블",
    "change_type": "명확화",
    "proposed_change": "collection_jobs 테이블의 status CHECK 제약조건 철자를 'CANCELLED'로 수정하고, openapi_draft.yaml의 BatchJobStatus enum 정의에 'PARTIAL_SUCCESS'를 추가하여 두 명세를 일치시킵니다.",
    "example": "[수정 전]\n- schema_draft.sql:\n  CONSTRAINT chk_collection_jobs_status CHECK (status IN ('QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELED', 'PARTIAL_SUCCESS'))\n- openapi_draft.yaml:\n  enum: [QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED]\n\n[수정 후]\n- schema_draft.sql:\n  CONSTRAINT chk_collection_jobs_status CHECK (status IN ('QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED', 'PARTIAL_SUCCESS'))\n- openapi_draft.yaml:\n  enum: [QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS]",
    "rationale": "배치 작업 상태 값의 오탈자(CANCELED vs CANCELLED)를 통일하고 PARTIAL_SUCCESS 상태에 대한 명세를 동기화하여 런타임 데이터 변환 오류를 방지합니다.",
    "expected_effect": "배치 작업 상태 관리 시 발생하는 상태 전이 및 직렬화/역직렬화 오류가 해결됩니다.",
    "recheck_condition": "schema_draft.sql 파일 내 chk_collection_jobs_status 제약조건에 'CANCELLED'가 지정되어 있고, openapi_draft.yaml의 BatchJobStatus enum에 'PARTIAL_SUCCESS'가 정의되어 있는지 검증합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_batch_status_alignment",
    "risk_reason": "데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "db",
      "api"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "API_SPEC.md > AnalysisClaimDto",
    "change_type": "명확화",
    "proposed_change": "API_SPEC.md의 AnalysisClaimDto.evidenceStatus enum 값을 데이터베이스 스키마와 정합하도록 수정합니다.",
    "example": "[수정 전]\n| `evidenceStatus` | enum | true | supported, partial, not_found, unknown | [추정] |\n\n[수정 후]\n| `evidenceStatus` | enum | true | supported, partially_supported, unsupported, unknown | [추정] |",
    "rationale": "API 명세서의 DTO 스펙을 실제 DDL의 check constraint 값과 동기화하여 불일치를 제거합니다.",
    "expected_effect": "API와 데이터베이스 모델 간의 직렬화 매핑이 일관되게 동작하여 타입 오류를 미연에 방지합니다.",
    "recheck_condition": "API_SPEC.md 파일의 AnalysisClaimDto 테이블 내 evidenceStatus enum에 partially_supported와 unsupported가 정상적으로 기입되어 있는지 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_evidence_status_alignment",
    "risk_reason": "API 스펙 및 설계 문서의 명세를 일치시키는 작업으로 승인이 필요합니다.",
    "affected_areas": [
      "api",
      "docs_only"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "schema_draft.sql > reports 테이블",
    "change_type": "명확화",
    "proposed_change": "reports 테이블의 target_type CHECK 제약조건을 OpenAPI의 ReportTargetType(POST, COMMENT, ANALYSIS, REPOSITORY_CARD) 및 기타 관리자가 신고 대상으로 취급할 도메인 모델과 부합하도록 정렬합니다.",
    "example": "[수정 전]\nCONSTRAINT chk_reports_target_type CHECK (target_type IN (\n    'FREE_POST', 'REPOSITORY_POST', 'COMMENT', 'REPOSITORY', 'ANALYSIS', 'USER', 'SYSTEM'\n))\n\n[수정 후]\nCONSTRAINT chk_reports_target_type CHECK (target_type IN (\n    'POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'\n))",
    "rationale": "DB 스키마의 target_type 정의와 API 스펙의 ReportTargetType enum을 일치시켜 다형성 연동 시의 에러를 제거합니다.",
    "expected_effect": "사용자의 신고 생성 및 관리자의 신고 목록 조회가 정상 동작하고, 타입 불일치로 인한 DB 오류가 차단됩니다.",
    "recheck_condition": "schema_draft.sql의 chk_reports_target_type 제약조건 값이 API 스펙과 일치하는지 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_report_target_alignment",
    "risk_reason": "데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "db",
      "api",
      "system_design"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_007",
    "linked_issue_id": "issue_007",
    "target_artifact": "schema_draft.sql > reports 테이블",
    "change_type": "명확화",
    "proposed_change": "reports 테이블의 reason_type CHECK 제약조건을 OpenAPI의 ReportReasonType과 일치하도록 동기화합니다.",
    "example": "[수정 전]\nCONSTRAINT chk_reports_reason_type CHECK (reason_type IN (\n    'SPAM',\n    'ABUSE',\n    'OFF_TOPIC',\n    'WRONG_ANALYSIS',\n    'REANALYSIS_REQUEST',\n    'REPOSITORY_SUGGESTION',\n    'OTHER'\n))\n\n[수정 후]\nCONSTRAINT chk_reports_reason_type CHECK (reason_type IN (\n    'SPAM',\n    'ABUSE',\n    'OFF_TOPIC',\n    'ANALYSIS_ERROR',\n    'EVIDENCE_SUGGESTION',\n    'OTHER'\n))",
    "rationale": "DB와 API 간의 신고 사유 타입 명칭을 통일하여 데이터 저장 오류 및 런타임 직렬화 매핑 에러를 해결합니다.",
    "expected_effect": "신고 및 피드백 제보 데이터가 DB에 정상 적재되고 비즈니스 로직 상의 불일치가 제거됩니다.",
    "recheck_condition": "schema_draft.sql 파일 내 chk_reports_reason_type 제약조건이 API 스펙의 명명규칙(ANALYSIS_ERROR, EVIDENCE_SUGGESTION 등)을 포함하는지 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_report_reason_alignment",
    "risk_reason": "데이터베이스 DDL 스키마 제약조건 변경이 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "db",
      "api"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_008",
    "linked_issue_id": "issue_008",
    "target_artifact": "AI_ANALYSIS_SPEC.md > RepositoryAnalysis JSON Schema",
    "change_type": "명확화",
    "proposed_change": "AI_ANALYSIS_SPEC.md의 agent_type 스키마에 정의된 enum 값을 DB 및 API 스펙에 부합하도록 수정합니다.",
    "example": "[수정 전]\n\"agent_type\": {\n  \"type\": [\"string\", \"null\"],\n  \"enum\": [\n    \"agent_framework\",\n    \"coding_agent\",\n    \"browser_agent\",\n    ...\n  ]\n}\n\n[수정 후]\n\"agent_type\": {\n  \"type\": [\"string\", \"null\"],\n  \"enum\": [\n    \"MCP\",\n    \"Skill\",\n    \"Eval\",\n    \"ToolUse\",\n    \"Framework\",\n    \"Other\",\n    \"Unknown\"\n  ]\n}",
    "rationale": "AI 스펙 문서 내의 분류 기준을 DB/API 명세와 정렬함으로써 AI가 출력하는 분석 결과가 DB에 정상 적재되도록 스키마 계약을 일치시킵니다.",
    "expected_effect": "AI 분석 결과 저장 시 발생하는 데이터 변환 및 유효성 검증 실패를 예방합니다.",
    "recheck_condition": "AI_ANALYSIS_SPEC.md 파일의 agent_type enum 정의가 대표 유형 대분류 명칭으로 변경되었는지 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_agent_type_docs_alignment",
    "risk_reason": "인터페이스 및 산출물 전반의 에이전트 분류 체계 동기화가 필요하여 승인이 요구됩니다.",
    "affected_areas": [
      "docs_only",
      "system_design"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_009",
    "linked_issue_id": "issue_009",
    "target_artifact": "schema_draft.sql > repositories 테이블 및 인덱스",
    "change_type": "추가",
    "proposed_change": "repositories 테이블에 stars_7d 컬럼을 추가하고, 이에 대한 정렬 성능 최적화를 위해 내림차순 인덱스를 신설합니다.",
    "example": "[수정 전]\nstars_total integer NOT NULL DEFAULT 0,\nforks_total integer NOT NULL DEFAULT 0,\n-- (stars_7d 컬럼 없음)\n\n[수정 후]\nstars_total integer NOT NULL DEFAULT 0,\nstars_7d integer NOT NULL DEFAULT 0,\nforks_total integer NOT NULL DEFAULT 0,\n\n-- 인덱스 추가\nCREATE INDEX idx_repositories_stars_7d\n    ON repositories(stars_7d DESC);",
    "rationale": "기획 문서에서 요구하는 최근 7일 Star 증가량 기준 정렬을 효율적으로 수행하기 위해, 캐싱 컬럼과 인덱스를 추가하여 성능을 보장합니다.",
    "expected_effect": "급상승 레포지토리 조회 API의 응답 성능이 향상되며 쿼리가 정상적으로 실행될 수 있습니다.",
    "recheck_condition": "schema_draft.sql 파일에서 repositories 테이블 내 stars_7d 컬럼의 추가 여부와 idx_repositories_stars_7d 인덱스 정의를 확인합니다.",
    "change_risk": "approval_required",
    "change_group_id": "group_stars_7d_addition",
    "risk_reason": "데이터베이스 DDL 테이블 정의 및 인덱스 수정이 수반되므로 승인이 필요합니다.",
    "affected_areas": [
      "db",
      "system_design"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_010",
    "linked_issue_id": "issue_010",
    "target_artifact": "요구사항정의서.md > F04, 시스템설계서.md > 전제조건, MVP_SCOPE.md > 목표",
    "change_type": "명확화",
    "proposed_change": "문서 내의 지침 위반 문구들을 긍정적이고 직관적인 문구로 일괄 수정합니다.",
    "example": "[수정 전]\n- 요구사항정의서.md F04: 단일 랭킹 산식이 아닌 5대 목적별 추천 버킷...\n- 시스템설계서.md 전제조건: AI 분석 결과는 확정 진단이 아닌 구조 신호 대조이며...\n- MVP_SCOPE.md 목표: 1차 요약을 넘어 README Claim과 정적 파일/디렉토리 신호를 대조하여...\n\n[수정 후]\n- 요구사항정의서.md F04: 5대 목적별 추천 버킷...\n- 시스템설계서.md 전제조건: AI 분석 결과는 구조 신호 대조이며...\n- MVP_SCOPE.md 목표: README Claim과 정적 파일/디렉토리 신호를 대조하여...",
    "rationale": "부정형 및 verbose 수식 표현을 배제하고 positive 및 concise definition으로 수정하여 명확성을 극대화합니다.",
    "expected_effect": "산출물의 문장이 직관적이고 긍정형으로 정돈되어 오해의 여지가 줄어듭니다.",
    "recheck_condition": "수정된 문서들에서 '~가 아닌', '~을 넘어' 등의 부적절한 표현이 모두 정돈되었는지 검증합니다.",
    "change_risk": "auto_fix",
    "change_group_id": "group_clarity_alignment",
    "risk_reason": "제품 범위나 시스템 설계, DB/API에 영향이 없는 단순 문서 내 표현 명확화 작업이므로 자동 수정 대상으로 분류됩니다.",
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
