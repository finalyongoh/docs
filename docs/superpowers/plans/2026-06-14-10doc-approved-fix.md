# 10-Document Approved Fix Application run_20260614_001 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Record human approval decisions for the 9 pending change groups, generate the approved fix packet, apply the approved changes to the design files, draft a new fix log conforming to `fix_log.schema.json`, and record the final fixes.

**Architecture:** Loop through the 9 change groups running `approve-change`, run `prepare-approved-fix`, apply DDL/API/document changes, create `fix_log.json` indicating `"approved_applied"`, and run `record-fix`.

**Tech Stack:** Python 3.12, JSON Schema, Git

---

### Task 1: Record Approvals and Prepare Approved Fix Packet

**Files:**
- Modify: `harness/runs/run_20260614_001/human_decision.json` (via command)
- Create: `harness/runs/run_20260614_001/work/approved_fix_packet_01.md` (via command)

- [ ] **Step 1: Run approve-change for all 9 change groups**

  Run:
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_read_status_alignment --text "관심 레포지토리 읽음 상태 추가 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_notification_type_alignment --text "알림 유형 명칭 동기화 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_batch_job_alignment --text "배치 작업 유형 명칭 일치 및 재분석 누락 보완 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_batch_status_alignment --text "배치 작업 상태 철자 및 구성 교정 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_evidence_status_alignment --text "분석 근거 대조 상태 DTO 스펙 동기화 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_report_target_alignment --text "신고 대상 다형성 관계 정리 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_report_reason_alignment --text "신고 사유 유형 정렬 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_agent_type_docs_alignment --text "AI 스펙 분류 체계 정합성 조절 승인"`
  `python3 harness.py approve-change --run-id run_20260614_001 --change-group-id group_stars_7d_addition --text "급상승 랭킹을 위한 컬럼 및 인덱스 설계 반영 승인"`

- [ ] **Step 2: Generate approved fix packet**

  Run: `python3 harness.py prepare-approved-fix --run-id run_20260614_001`
  Expected: Outputs the approved fix packet at `harness/runs/run_20260614_001/work/approved_fix_packet_01.md`.


### Task 2: Apply the 9 Approved Fixes to Target Files

**Files:**
- Modify:
  - `artifacts/current/schema_draft.sql`
  - `artifacts/current/openapi_draft.yaml`
  - `artifacts/current/API_SPEC.md`
  - `artifacts/current/AI_ANALYSIS_SPEC.md`

- [ ] **Step 1: Apply read_status alignment to schema_draft.sql**

  Update constraint `chk_read_statuses_status` (around line 329):
  `CONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD', 'FOLLOW_UP'))`

- [ ] **Step 2: Apply notification_type alignment to schema_draft.sql**

  Update constraint `chk_notifications_type` (around line 344-350) to use OpenAPI notification types.

- [ ] **Step 3: Apply batch_job alignment to schema_draft.sql**

  Update constraint `chk_collection_jobs_type` (around line 73-80) to match OpenAPI and add `REANALYSIS`.

- [ ] **Step 4: Apply batch_status alignment to schema_draft.sql and openapi_draft.yaml**

  - Update constraint `chk_collection_jobs_status` (around line 81-83) in SQL to correct `CANCELED` spelling to `CANCELLED`.
  - Add `PARTIAL_SUCCESS` to `BatchJobStatus` enum list in `openapi_draft.yaml`.

- [ ] **Step 5: Apply evidence_status alignment to API_SPEC.md**

  Update `AnalysisClaimDto.evidenceStatus` enum list to: `supported, partially_supported, unsupported, unknown`.

- [ ] **Step 6: Apply report_target alignment to schema_draft.sql**

  Update constraint `chk_reports_target_type` (around line 440-442) to: `POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM`.

- [ ] **Step 7: Apply report_reason alignment to schema_draft.sql**

  Update constraint `chk_reports_reason_type` (around line 443-451) to align with reason types.

- [ ] **Step 8: Apply agent_type docs alignment to AI_ANALYSIS_SPEC.md**

  Update `agent_type` enum list in `AI_ANALYSIS_SPEC.md` json schema block.

- [ ] **Step 9: Apply stars_7d addition to schema_draft.sql**

  - Add column `stars_7d integer NOT NULL DEFAULT 0` to `repositories` definition (around line 94-130).
  - Add `CREATE INDEX idx_repositories_stars_7d ON repositories(stars_7d DESC)` to index section (around line 501-526).

- [ ] **Step 10: Verify the changes with git diff**


### Task 3: Draft and Record Final Fix Log

**Files:**
- Create:
  - `harness/runs/run_20260614_001/scratch/fix_log_02.json`
  - `harness/runs/run_20260614_001/scratch/fix_log_02.md`
- Modify: `harness/runs/run_20260614_001/manifest.json` (via command)
- Create: `harness/runs/run_20260614_001/outputs/fix_log_02.json`, `outputs/fix_log_02.md` (via command)

- [ ] **Step 1: Write fix_log_02.json**

  Write JSON output conforming strictly to `/Users/wolyong/workspace/AgentHub/docs/harness/schemas/fix_log.schema.json`.
  Mark the 9 applied groups as `"approved_applied"` with updated file hashes. Mark `group_clarity_alignment` as `"auto_applied"`.

- [ ] **Step 2: Write fix_log_02.md**

  Summarize the final applied changes in Korean.

- [ ] **Step 3: Execute record-fix command**

  Run: `python3 harness.py record-fix --run-id run_20260614_001 --fix-log-json harness/runs/run_20260614_001/scratch/fix_log_02.json --fix-log-md harness/runs/run_20260614_001/scratch/fix_log_02.md`

- [ ] **Step 4: Commit changes**

  Run: `git add artifacts/current/ harness/runs/run_20260614_001/ docs/superpowers/plans/2026-06-14-10doc-approved-fix.md`
       `git commit -m "docs: run_20260614_001 승인된 9개 조치 그룹 변경 적용 및 fix log 기록"`
