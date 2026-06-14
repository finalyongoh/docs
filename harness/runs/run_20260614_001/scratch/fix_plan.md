# AgentHub 산출물 수정 조치 계획서 (run_20260614_001)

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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8765)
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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8780-8786)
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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8509-8516)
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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8517-8519), `artifacts/current/openapi_draft.yaml` (line 1092-1094)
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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8876-8878)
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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8879-8887)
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
*   **대상 파일**: `artifacts/current/schema_draft.sql` (line 8530-8566, 8937-8962)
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
