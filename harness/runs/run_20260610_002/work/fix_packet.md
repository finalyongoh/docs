# Fix Packet: run_20260610_002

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
    "sha256": "0f270e95d48e04611188dac2297203cef9c5c3fe2b9787831697654d786bef28"
  },
  {
    "name": "요구사항정의서.md",
    "path": "artifacts/current/요구사항정의서.md",
    "sha256": "6305b65b863d3baa3a5e9b2c8ea746a6180735c0a2463ab3aff3127f8101745b"
  },
  {
    "name": "유즈케이스.md",
    "path": "artifacts/current/유즈케이스.md",
    "sha256": "a856f6e0ff36f7c3aa93a54bf52574ab0770680bc2512a85498535f8769acd1d"
  },
  {
    "name": "시스템설계서.md",
    "path": "artifacts/current/시스템설계서.md",
    "sha256": "d4a73f76f4a31dc75132e3733f178dcd820b95cde90a45998a311bd9b48a42f5"
  }
]
```

## Fix Plan
# 수정 제안서: run_20260610_002

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-10T01:30:00+09:00

이 문서는 리뷰 이슈를 해결하기 위한 수정 제안과 변경 위험도를 기록합니다. 자동수정 가능한 항목과 사람 승인이 필요한 항목을 분리합니다.

## 수정 가이드라인 목록

### [fix_005] 레포지토리 상세조회 Response JSON 스키마를 1차 요약(summary) 및 2차 분석(analysis) 객체로 명확히 분해 및 정렬
- **연결된 이슈 ID**: issue_005
- **변경 그룹 ID**: group_api_schema
- **대상 산출물**: 시스템설계서 > 6.2.4 레포지토리 상세조회 API 명세
- **수정 유형**: 재구성
- **변경 위험도**: approval_required
- **영향 영역**: system_design | api
- **사람 승인 필요**: true
- **위험도 판단 근거**: API 응답 JSON 스키마의 구조적인 변화가 포함되므로 프론트엔드와 백엔드 간의 인터페이스 합의 및 승인이 필요합니다.
- **제안하는 변경 방향**: 1차 요약 및 2차 분석 파이프라인의 분리 사양에 맞춰 레포지토리 상세조회 API Response 스키마를 `summary`와 `analysis` 객체로 분할합니다.
- **수정 예시 (Diff)**:
```diff
-       "analysis": {
-         "status": "COMPLETED|INSUFFICIENT_EVIDENCE|UNCERTAIN|FAILED|NEEDS_REANALYSIS",
-         "readmeSummary": "string",
-         "claims": ["string"],
-         "evidenceSignals": ["string"],
-         "riskSignals": ["string"],
-         "followUpGuide": ["string"]
-       },
+       "summary": {
+         "status": "completed | insufficient_context | failed",
+         "oneLineSummary": "string",
+         "readmeSummary": "string",
+         "projectPurpose": "string",
+         "targetUsers": ["string"],
+         "possibleAgentRelevance": {
+           "level": "high | medium | low | unknown",
+           "reason": "string"
+         },
+         "followupHints": ["string"],
+         "summaryLimitations": ["string"],
+         "generatedAt": "string"
+       },
+       "analysis": {
+         "status": "completed | insufficient_evidence | uncertain_classification | failed | reanalysis_needed",
+         "agentType": "string",
+         "techStackSummary": "string",
+         "claims": ["string"],
+         "evidenceSignals": ["string"],
+         "riskSignals": ["string"],
+         "followUpGuide": ["string"],
+         "analysisStartedAt": "string",
+         "analysisCompletedAt": "string"
+       },
```
- **근거**: 1차 요약 및 2차 분석 테이블의 스키마와 물리 구조를 API 응답 데이터에 일대일 매핑 가능하도록 정렬하여 데이터 정합성을 제공합니다.
- **기대 효과**: 설계 일관성 확보 및 API 사용처에서의 논리 혼선 예방.
- **재검토 조건**: GET /repositories/{id} Response 스키마에 summary와 analysis 객체가 분리 정의되어 있고 예시 상태값이 소문자로 정렬되었는지 확인.

---

### [fix_006] repository_summaries 및 repository_analyses 테이블 정의 비고란에 status ENUM 스펙 명시
- **연결된 이슈 ID**: issue_006
- **변경 그룹 ID**: group_db_schema
- **대상 산출물**: 시스템설계서 > 7.3 테이블 정의
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 단순히 DB 테이블 정의서의 비고란에 허용 ENUM 상태 값을 텍스트로 명기하여 오해를 방지하는 것이며 로직이나 설계 자체를 변경하지 않으므로 에이전트가 자동 수정할 수 있습니다.
- **제안하는 변경 방향**: repository_summaries와 repository_analyses 테이블 status 컬럼 비고란에 허용되는 ENUM 스펙 값을 텍스트로 명기합니다.
- **수정 예시 (Diff)**:
```diff
- |repository_summaries|1차 요약 결과|summary_id, repository_id, snapshot_id, status, one_line_summary, readme_summary, project_purpose, target_users(JSON), possible_agent_relevance(JSON), followup_hints(JSON), summary_limitations(JSON), generated_at, error_message|summary_id|repository_id, snapshot_id|1차 요약 서비스가 수집 즉시 동기/준실시간 생성. possible_agent_relevance는 level/reason을 포함한 고정 JSON 포맷 적용|
+ |repository_summaries|1차 요약 결과|summary_id, repository_id, snapshot_id, status, one_line_summary, readme_summary, project_purpose, target_users(JSON), possible_agent_relevance(JSON), followup_hints(JSON), summary_limitations(JSON), generated_at, error_message|summary_id|repository_id, snapshot_id|1차 요약 서비스가 수집 즉시 동기/준실시간 생성. status는 completed, insufficient_context, failed 중 하나의 값을 가짐. possible_agent_relevance는 level/reason을 포함한 고정 JSON 포맷 적용|
- |repository_analyses|AI 분석 결과|analysis_id, repository_id, snapshot_id, status, agent_type, tech_stack_summary, follow_up_guide, analysis_started_at, analysis_completed_at, error_message|analysis_id|repository_id, snapshot_id|2차 분석 에이전트가 백그라운드 비동기 실행. agent_type은 MVP 단일 대표 유형이며 향후 agent_types JSON 확장성을 고려함 (확장 시 agent_type 컬럼은 하위 호환용으로 유지하거나 마이그레이션). analysis_started_at 및 analysis_completed_at으로 시각 추적 상세화.|
+ |repository_analyses|AI 분석 결과|analysis_id, repository_id, snapshot_id, status, agent_type, tech_stack_summary, follow_up_guide, analysis_started_at, analysis_completed_at, error_message|analysis_id|repository_id, snapshot_id|2차 분석 에이전트가 백그라운드 비동기 실행. status는 not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed 중 하나의 값을 가짐. agent_type은 MVP 단일 대표 유형이며 향후 agent_types JSON 확장성을 고려함. analysis_started_at 및 analysis_completed_at으로 시각 추적 상세화.|
```
- **근거**: 요구사항 및 유즈케이스 상의 구체적 상태 모델을 DB 명세서에 기록하여 런타임 설계 및 구현을 일치시킵니다.
- **기대 효과**: 데이터베이스 설계 신뢰도 확보 및 백엔드 개발 생산성 향상.
- **재검토 조건**: 시스템설계서 테이블 정의의 각 비고란에 허용 ENUM 값들의 전체 목록이 정상적으로 기재되어 있는지 확인.


## Structured Suggestions
```json
[
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "시스템설계서 > 6.2.4 레포지토리 상세조회 API 명세",
    "change_type": "재구성",
    "proposed_change": "레포지토리 상세조회 Response JSON 스키마를 1차 요약(summary) 및 2차 분석(analysis) 객체로 명확히 분해 및 정렬",
    "example": "[수정 전]\n```json\n\"analysis\": {\n  \"status\": \"COMPLETED|INSUFFICIENT_EVIDENCE|UNCERTAIN|FAILED|NEEDS_REANALYSIS\",\n  \"readmeSummary\": \"string\",\n  \"claims\": [\"string\"],\n  \"evidenceSignals\": [\"string\"],\n  \"riskSignals\": [\"string\"],\n  \"followUpGuide\": [\"string\"]\n}\n```\n\n[수정 후]\n```json\n\"summary\": {\n  \"status\": \"completed | insufficient_context | failed\",\n  \"oneLineSummary\": \"string\",\n  \"readmeSummary\": \"string\",\n  \"projectPurpose\": \"string\",\n  \"targetUsers\": [\"string\"],\n  \"possibleAgentRelevance\": {\n    \"level\": \"high | medium | low | unknown\",\n    \"reason\": \"string\"\n  },\n  \"followupHints\": [\"string\"],\n  \"summaryLimitations\": [\"string\"],\n  \"generatedAt\": \"string\"\n},\n\"analysis\": {\n  \"status\": \"completed | insufficient_evidence | uncertain_classification | failed | reanalysis_needed\",\n  \"agentType\": \"string\",\n  \"techStackSummary\": \"string\",\n  \"claims\": [\"string\"],\n  \"evidenceSignals\": [\"string\"],\n  \"riskSignals\": [\"string\"],\n  \"followUpGuide\": [\"string\"],\n  \"analysisStartedAt\": \"string\",\n  \"analysisCompletedAt\": \"string\"\n}\n```",
    "rationale": "1차 요약 및 2차 분석 파이프라인의 물리적/논리적 분리 사양에 맞추어 API 레벨에서도 데이터 구조를 정렬하고 상태 코드를 소문자로 일치시킴.",
    "expected_effect": "API 명세와 DB 설계 간의 정합성이 확보되고 클라이언트 측에서 요약과 분석 정보를 명확히 구별하여 렌더링 가능함.",
    "recheck_condition": "GET /repositories/{id} Response 스키마에 summary와 analysis 객체가 분리 정의되어 있고 예시 상태값이 소문자로 정렬되었는지 확인.",
    "change_risk": "approval_required",
    "change_group_id": "group_api_schema",
    "risk_reason": "API 응답 JSON 스키마의 구조적인 변화가 포함되므로 프론트엔드와 백엔드 간의 인터페이스 합의 및 승인이 필요함.",
    "affected_areas": [
      "system_design",
      "api"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "시스템설계서 > 7.3 테이블 정의",
    "change_type": "명확화",
    "proposed_change": "repository_summaries 및 repository_analyses 테이블 정의 비고란에 status ENUM 스펙 명시",
    "example": "[수정 전]\n|repository_summaries|1차 요약 결과|summary_id, repository_id, snapshot_id, status, one_line_summary, readme_summary, project_purpose, target_users(JSON), possible_agent_relevance(JSON), followup_hints(JSON), summary_limitations(JSON), generated_at, error_message|summary_id|repository_id, snapshot_id|1차 요약 서비스가 수집 즉시 동기/준실시간 생성. possible_agent_relevance는 level/reason을 포함한 고정 JSON 포맷 적용|\n|repository_analyses|AI 분석 결과|analysis_id, repository_id, snapshot_id, status, agent_type, tech_stack_summary, follow_up_guide, analysis_started_at, analysis_completed_at, error_message|analysis_id|repository_id, snapshot_id|2차 분석 에이전트가 백그라운드 비동기 실행. agent_type은 MVP 단일 대표 유형이며 향후 agent_types JSON 확장성을 고려함 (확장 시 agent_type 컬럼은 하위 호환용으로 유지하거나 마이그레이션). analysis_started_at 및 analysis_completed_at으로 시각 추적 상세화.|\n\n[수정 후]\n|repository_summaries|1차 요약 결과|summary_id, repository_id, snapshot_id, status, one_line_summary, readme_summary, project_purpose, target_users(JSON), possible_agent_relevance(JSON), followup_hints(JSON), summary_limitations(JSON), generated_at, error_message|summary_id|repository_id, snapshot_id|1차 요약 서비스가 수집 즉시 동기/준실시간 생성. status는 completed, insufficient_context, failed 중 하나의 값을 가짐. possible_agent_relevance는 level/reason을 포함한 고정 JSON 포맷 적용|\n|repository_analyses|AI 분석 결과|analysis_id, repository_id, snapshot_id, status, agent_type, tech_stack_summary, follow_up_guide, analysis_started_at, analysis_completed_at, error_message|analysis_id|repository_id, snapshot_id|2차 분석 에이전트가 백그라운드 비동기 실행. status는 not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed 중 하나의 값을 가짐. agent_type은 MVP 단일 대표 유형이며 향후 agent_types JSON 확장성을 고려함. analysis_started_at 및 analysis_completed_at으로 시각 추적 상세화.|\n",
    "rationale": "상태값 ENUM 후보군을 DB 설계서 상에 텍스트로 명세하여 백엔드 구현의 모호성을 제거함.",
    "expected_effect": "DB 스키마 마이그레이션 파일 작성 시 명확한 ENUM 타입을 지정 가능함.",
    "recheck_condition": "시스템설계서 테이블 정의의 각 비고란에 허용 ENUM 값들의 전체 목록이 정상적으로 기재되어 있는지 확인.",
    "change_risk": "auto_fix",
    "change_group_id": "group_db_schema",
    "risk_reason": "단순히 DB 테이블 정의서의 비고란에 허용 ENUM 상태 값을 텍스트로 명기하여 오해를 방지하는 것이며 로직이나 설계 자체를 변경하지 않음.",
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
