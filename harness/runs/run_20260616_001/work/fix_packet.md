# Fix Packet: run_20260616_001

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
    "source_path": "artifacts/current/시스템정의서.md",
    "sha256": "622bd4ee690afefd91079e0b77fb0900840c95d9cbf49dd58af96fe9c6666725"
  },
  {
    "name": "요구사항정의서.md",
    "path": "artifacts/current/요구사항정의서.md",
    "source_path": "artifacts/current/요구사항정의서.md",
    "sha256": "2d7038567bb3823108e9457bf0e1d186080563e721150ab4255864169464a77d"
  },
  {
    "name": "유즈케이스.md",
    "path": "artifacts/current/유즈케이스.md",
    "source_path": "artifacts/current/유즈케이스.md",
    "sha256": "ef189f83e03325e35dd50902fd1369b1c948ca5b27a62d0239b226d12f78f996"
  },
  {
    "name": "시스템설계서.md",
    "path": "artifacts/current/시스템설계서.md",
    "source_path": "artifacts/current/시스템설계서.md",
    "sha256": "a0f30a8656913c1b1c1a65a28ccd3753040d35114e0d05d4d6329fbccb514b54"
  },
  {
    "name": "MVP_SCOPE.md",
    "path": "artifacts/current/MVP_SCOPE.md",
    "source_path": "artifacts/current/MVP_SCOPE.md",
    "sha256": "c005038321954c20ec955a0e1ccd42ed98ce57c41b9100d26d4bab1dbb9b8842"
  },
  {
    "name": "DB_SCHEMA.md",
    "path": "artifacts/current/DB_SCHEMA.md",
    "source_path": "artifacts/current/DB_SCHEMA.md",
    "sha256": "66a47e5d681ffb9853f35d6bbd814d92ce6b13f790d8d0bdcf4eb62e1da6c61a"
  },
  {
    "name": "API_SPEC.md",
    "path": "artifacts/current/API_SPEC.md",
    "source_path": "artifacts/current/API_SPEC.md",
    "sha256": "d2d5cca98177939c96351571a0035b7833a262c4afc5463d17c74dc33ece9e6a"
  },
  {
    "name": "AI_ANALYSIS_SPEC.md",
    "path": "artifacts/current/AI_ANALYSIS_SPEC.md",
    "source_path": "artifacts/current/AI_ANALYSIS_SPEC.md",
    "sha256": "831245e57ca2563068fe6389cf258ebd62586cb8e137b3bde1fca9e8b8393268"
  },
  {
    "name": "openapi_draft.yaml",
    "path": "artifacts/current/openapi_draft.yaml",
    "source_path": "artifacts/current/openapi_draft.yaml",
    "sha256": "47828db18126d0a61fce602546d7696ae2f087b92d26f81b216a62ed3afda71b"
  },
  {
    "name": "schema_draft.sql",
    "path": "artifacts/current/schema_draft.sql",
    "source_path": "artifacts/current/schema_draft.sql",
    "sha256": "b4128291b29250e1b4a9067dd89b0aaca3783d3c6254759737690594a2a49a68"
  }
]
```

## Fix Plan
## Fix Plan for product Pass

# 수정 제안서: run_20260616_001 product pass

- **평가 기준 버전**: current harness criteria
- **수행 일시**: 2026-06-16

## 수정 가이드라인 목록

없음.


## Fix Plan for contract Pass

# 수정 제안서: run_20260616_001 contract pass

- **평가 기준 버전**: current harness criteria
- **수행 일시**: 2026-06-16

## 수정 가이드라인 목록

없음.


## Fix Plan for ai Pass

# 수정 제안서: run_20260616_001 AI 외부 보고서 수용성 검토

- **평가 기준 버전**: current harness criteria
- **수행 일시**: 2026-06-16

## 수정 가이드라인 목록

### SUG-AI-EXT-001 Agent 관련성 표시 제약 추가

- **연결된 이슈 ID**: AI-EXT-001
- **변경 그룹 ID**: CG-AI-EXT-TERMS
- **대상 산출물**: `AI_ANALYSIS_SPEC.md` > `possible_agent_relevance`
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 제품 범위나 데이터 구조를 바꾸지 않고 기존 정의를 더 명확히 한다.
- **제안하는 변경 방향**: `possible_agent_relevance`가 품질/추천 점수가 아니며 사용자 화면에서는 `Agent 관련 가능성` 또는 `Agent 관련 힌트`로 표시한다고 명시한다.
- **수정 예시 (Diff)**:

```diff
- `possible_agent_relevance`는 최종 Agent 유형 분류가 아니라, README와 metadata만을 기준으로 한 **임시 연관성 힌트**이다.
+ `possible_agent_relevance`는 최종 Agent 유형 분류가 아니라, README와 metadata만을 기준으로 한 **임시 연관성 힌트**이다. 품질 점수, 추천 순위, 프로덕션 적합성 점수로 사용하지 않으며 사용자 화면에서는 `Agent 관련 가능성` 또는 `Agent 관련 힌트`로 표시한다.
```

- **근거**: 외부 보고서가 Agent 관련성의 오해를 지적했고 현재 문서 정의와도 일치한다.
- **기대 효과**: 사용자가 Agent 관련성을 품질 점수로 오해하지 않는다.
- **재검토 조건**: 품질/추천 점수가 아니라는 문구가 포함되어야 한다.

### SUG-AI-EXT-002 사용자 표시 용어 매핑 추가

- **연결된 이슈 ID**: AI-EXT-002
- **변경 그룹 ID**: CG-AI-EXT-TERMS
- **대상 산출물**: `AI_ANALYSIS_SPEC.md` > Analysis output terminology
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 내부 필드명은 유지하고 표시명만 문서화한다.
- **제안하는 변경 방향**: 내부 필드명과 사용자 표시명 매핑 표를 추가한다.
- **수정 예시 (Diff)**:

```diff
+ 사용자 화면에서는 내부 필드명을 그대로 노출하지 않는다.
+ | 내부 필드 | 사용자 표시명 | 표시 원칙 |
+ |---|---|---|
+ | `evidence_signals` | 관련 구현 근거 또는 구현 흔적 | 검증 완료 증거가 아니라 정적 입력에서 확인한 근거 후보로 표시한다. |
+ | `risk_signals` | 미확인·주의사항 | 확정 위험 판정이 아니라 추가 확인이 필요한 항목으로 표시한다. |
```

- **근거**: Evidence/Risk 용어가 확정 판정처럼 보일 수 있다.
- **기대 효과**: 정적 분석의 불확실성을 사용자 표현에서 보존한다.
- **재검토 조건**: 매핑 표가 `AI_ANALYSIS_SPEC.md`에 있어야 한다.

### SUG-AI-EXT-003 1차 요약 필드별 최소 근거 기준 추가

- **연결된 이슈 ID**: AI-EXT-003
- **변경 그룹 ID**: CG-AI-EXT-EVIDENCE
- **대상 산출물**: `AI_ANALYSIS_SPEC.md` > Summary field definitions
- **수정 유형**: 추가
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 기존 README 기반 요약 원칙을 구체화한다.
- **제안하는 변경 방향**: `target_users`, Provider/Tool/MCP 지원, 설치 전제, 지원 버전의 최소 근거와 불명확 시 처리 방식을 추가한다.
- **수정 예시 (Diff)**:

```diff
+ 1차 요약 필드별 최소 근거 기준:
+ | 필드 | 최소 근거 | 근거 부족 시 처리 |
+ |---|---|---|
+ | `target_users` | README 또는 공식 문서에 대상 사용자가 명시됨 | 추론하지 않고 `summary_limitations.notes`에 기록 |
+ | Provider/Tool/MCP 지원 | README 명시, 설정 파일, adapter 경로 중 하나 이상 확인 | 지원 확정 표현 금지 |
+ | 설치 전제/지원 버전 | README, release note, package metadata에 명시 | 버전 미확인으로 표시 |
```

- **근거**: 근거 없는 대상 사용자와 지원 범위 추론을 줄여야 한다.
- **기대 효과**: 1차 요약의 정확성과 불확실성 보정이 개선된다.
- **재검토 조건**: 필드별 최소 근거 표가 포함되어야 한다.

### SUG-AI-EXT-004 MVP 제외 항목에 단일 점수화 금지 명시

- **연결된 이슈 ID**: AI-EXT-004
- **변경 그룹 ID**: CG-AI-EXT-SCOPE
- **대상 산출물**: `MVP_SCOPE.md` > 우선순위 판단 기준
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only, mvp
- **사람 승인 필요**: false
- **위험도 판단 근거**: 이미 제외된 복잡한 점수화 방향을 구체화한다.
- **제안하는 변경 방향**: 단일 품질 점수, 단일 프로덕션 준비도 점수, 정적 성능 등급, 외부 점수 합산 종합 추천 점수를 제외 항목에 추가한다.
- **수정 예시 (Diff)**:

```diff
+ | 단일 프로젝트 품질 점수 | 정적 신호만으로 종합 품질을 확정할 수 없고 설명 가능성이 낮음 → 제외 |
+ | 단일 프로덕션 준비도 점수 | 런타임 검증, 운영 환경, 보안 검토 없이 판정할 수 없음 → 제외 |
+ | 외부 점수 합산 종합 추천 점수 | OpenSSF 등 외부 지표를 합산하면 근거와 의미가 흐려짐 → 제외 |
```

- **근거**: 외부 보고서는 단일 점수화를 피하라고 권고한다.
- **기대 효과**: MVP 범위가 더 안정적으로 제한된다.
- **재검토 조건**: 제외 항목 표에 단일 점수화 금지 항목이 있어야 한다.

### SUG-AI-EXT-005 최근 이슈 본문 분석 후속 분리

- **연결된 이슈 ID**: AI-EXT-005
- **변경 그룹 ID**: CG-AI-EXT-ISSUE-ANALYSIS
- **대상 산출물**: `MVP_SCOPE.md`, `AI_ANALYSIS_SPEC.md`, `DB_SCHEMA.md`
- **수정 유형**: 분리
- **변경 위험도**: approval_required
- **영향 영역**: product_scope, mvp, implementation_cost
- **사람 승인 필요**: true
- **위험도 판단 근거**: MVP 범위와 수집/분류 비용에 영향을 준다.
- **제안하는 변경 방향**: MVP에서는 구조화 메타데이터만 사용하고 최근 이슈 본문 분석은 후속 고급 분석으로 둔다.
- **수정 예시 (Diff)**:

```diff
+ 최근 Issues/PR/Discussions 본문 분석은 MVP 자동 분석에 포함하지 않는다.
+ MVP는 open issue count, latest release, pushed_at 등 구조화 메타데이터만 사용한다.
+ 이슈 본문 분석은 오래된 문제와 해결된 문제를 현재 위험처럼 표시할 수 있으므로 후속 고급 분석에서 `확인할 이슈 후보`로 제공한다.
```

- **근거**: 이슈 본문 분석은 가치가 크지만 오판 위험과 구현 비용이 크다.
- **기대 효과**: MVP 범위와 분석 신뢰도를 안정화한다.
- **재검토 조건**: 사람 승인 후 후속 고급 분석으로 분리되어야 한다.

### SUG-AI-EXT-006 초기 평가 표본과 사람 평가 절차 추가

- **연결된 이슈 ID**: AI-EXT-006
- **변경 그룹 ID**: CG-AI-EXT-EVAL
- **대상 산출물**: `AI_ANALYSIS_SPEC.md` > 평가 기준
- **수정 유형**: 추가
- **변경 위험도**: approval_required
- **영향 영역**: product_scope, implementation_cost
- **사람 승인 필요**: true
- **위험도 판단 근거**: 운영 평가 절차와 비용 관리에 영향을 줄 수 있다.
- **제안하는 변경 방향**: 30~50개 초기 표본과 사람 평가 절차를 권장 기준으로 추가하고 DeepEval/LLM Judge는 후속 후보로 둔다.
- **수정 예시 (Diff)**:

```diff
+ 초기 평가는 30~50개 저장소 표본으로 시작한다.
+ 표본은 Agent Framework, MCP Server, Skill 모음, Eval/Harness, README 부족 저장소, 오래된 저장소, Provider/MCP 호환성 이슈 저장소를 포함한다.
+ 사람 평가는 사실 검토와 사용자 가치 검토를 분리한다.
+ DeepEval/LLM Judge는 기준 데이터셋과 사람 평가 결과가 쌓인 뒤 도입 여부를 결정한다.
```

- **근거**: 평가 기준 안정화 전 자동 평가 도입은 판정 불일치와 비용 리스크가 있다.
- **기대 효과**: AI 출력 품질 평가를 실제 저장소 표본 기반으로 운영할 수 있다.
- **재검토 조건**: 승인 후 평가 기준 섹션에 반영되어야 한다.


## Structured Suggestions
```json
[
  {
    "id": "SUG-AI-EXT-001",
    "linked_issue_id": "AI-EXT-001",
    "target_artifact": "AI_ANALYSIS_SPEC.md",
    "allowed_files": [
      "artifacts/current/AI_ANALYSIS_SPEC.md",
      "artifacts/current/API_SPEC.md"
    ],
    "change_type": "명확화",
    "proposed_change": "`possible_agent_relevance` 설명에 품질/추천 점수가 아니라는 제약과 사용자 표시명 원칙을 추가한다.",
    "example": "`possible_agent_relevance`는 품질, 추천 순위, 프로덕션 적합성 점수가 아니며 사용자 화면에서는 `Agent 관련 가능성` 또는 `Agent 관련 힌트`로 표시한다.",
    "rationale": "현재 내부 정의는 적절하지만 사용자 해석 방지를 위한 표시 제약이 부족하다.",
    "expected_effect": "Agent 관련성 값을 제품 품질 점수로 오해하는 위험을 줄인다.",
    "recheck_condition": "AI_ANALYSIS_SPEC.md와 API 표시 설명에 품질/추천 점수가 아니라는 문구가 존재한다.",
    "change_risk": "auto_fix",
    "change_group_id": "CG-AI-EXT-TERMS",
    "risk_reason": "문서 표현 명확화이며 제품 범위, DB, API 계약 변경을 요구하지 않는다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "SUG-AI-EXT-002",
    "linked_issue_id": "AI-EXT-002",
    "target_artifact": "AI_ANALYSIS_SPEC.md",
    "allowed_files": [
      "artifacts/current/AI_ANALYSIS_SPEC.md"
    ],
    "change_type": "명확화",
    "proposed_change": "내부 필드명과 사용자 표시명 매핑 표를 추가한다.",
    "example": "`evidence_signals` → 사용자 표시 `관련 구현 근거`, `risk_signals` → 사용자 표시 `미확인·주의사항`.",
    "rationale": "내부 용어를 유지하면서 사용자에게 확정 판정처럼 보이지 않게 할 수 있다.",
    "expected_effect": "정적 신호 기반 분석의 불확실성을 UI 문구에서 보존한다.",
    "recheck_condition": "AI_ANALYSIS_SPEC.md에 signal 표시명 매핑 표가 있다.",
    "change_risk": "auto_fix",
    "change_group_id": "CG-AI-EXT-TERMS",
    "risk_reason": "사용자 표시 원칙을 문서화하는 변경이며 데이터 구조 변경은 없다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "SUG-AI-EXT-003",
    "linked_issue_id": "AI-EXT-003",
    "target_artifact": "AI_ANALYSIS_SPEC.md",
    "allowed_files": [
      "artifacts/current/AI_ANALYSIS_SPEC.md"
    ],
    "change_type": "추가",
    "proposed_change": "1차 요약 필드별 최소 근거 기준을 추가한다.",
    "example": "`target_users`: README 또는 공식 문서에 대상 사용자가 명시된 경우만 출력. 불명확하면 `summary_limitations.missing_inputs` 또는 `notes`에 기록.",
    "rationale": "근거 없는 대상 사용자나 지원 범위 추론을 줄인다.",
    "expected_effect": "1차 요약 결과의 과잉 추론과 허위 확신을 줄인다.",
    "recheck_condition": "target_users, Provider/Tool/MCP 지원, 설치 전제/지원 버전에 대한 최소 근거 기준이 있다.",
    "change_risk": "auto_fix",
    "change_group_id": "CG-AI-EXT-EVIDENCE",
    "risk_reason": "기존 스펙의 보수적 해석을 명문화하는 변경이며 범위 확대가 아니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "SUG-AI-EXT-004",
    "linked_issue_id": "AI-EXT-004",
    "target_artifact": "MVP_SCOPE.md",
    "allowed_files": [
      "artifacts/current/MVP_SCOPE.md",
      "artifacts/current/AI_ANALYSIS_SPEC.md"
    ],
    "change_type": "명확화",
    "proposed_change": "MVP 제외 항목에 단일 품질 점수, 단일 프로덕션 준비도 점수, 정적 성능 등급, 외부 점수 합산 종합 추천 점수를 명시한다.",
    "example": "단일 프로젝트 품질 점수: 정적 신호만으로 종합 품질을 확정할 수 없으므로 제외.",
    "rationale": "현재 복잡한 트렌드 점수 제외만으로는 점수화 금지 범위가 충분히 명확하지 않다.",
    "expected_effect": "후속 설계에서 설명 불가능한 종합 점수 기능이 MVP로 유입되는 것을 막는다.",
    "recheck_condition": "MVP_SCOPE.md 제외 표에 단일 점수화 금지 항목들이 포함되어야 한다.",
    "change_risk": "auto_fix",
    "change_group_id": "CG-AI-EXT-SCOPE",
    "risk_reason": "이미 제외 방향인 항목을 구체화하는 문서 변경이다.",
    "affected_areas": [
      "docs_only",
      "mvp"
    ],
    "requires_human_approval": false
  },
  {
    "id": "SUG-AI-EXT-005",
    "linked_issue_id": "AI-EXT-005",
    "target_artifact": "MVP_SCOPE.md",
    "allowed_files": [
      "artifacts/current/MVP_SCOPE.md",
      "artifacts/current/AI_ANALYSIS_SPEC.md",
      "artifacts/current/DB_SCHEMA.md"
    ],
    "change_type": "분리",
    "proposed_change": "최근 Issues/PR/Discussions 본문 분석은 MVP 자동 분석에서 제외하고 후속 고급 분석으로 분리한다.",
    "example": "MVP는 구조화 메타데이터(open issue count, release metadata)만 사용하고 이슈 본문 분석은 `확인할 이슈 후보`로 제공하는 후속 기능으로 둔다.",
    "rationale": "이슈 본문 분석은 가치가 크지만 오판 위험과 수집/분류 비용이 크다.",
    "expected_effect": "MVP 범위를 안정화하고 잘못된 현재 위험 표시를 방지한다.",
    "recheck_condition": "최근 이슈 본문 분석이 후속 고급 분석으로 분리되어 있어야 한다.",
    "change_risk": "approval_required",
    "change_group_id": "CG-AI-EXT-ISSUE-ANALYSIS",
    "risk_reason": "MVP 범위와 후속 기능 정의에 영향을 주므로 사람 승인이 필요하다.",
    "affected_areas": [
      "product_scope",
      "mvp",
      "implementation_cost"
    ],
    "requires_human_approval": true
  },
  {
    "id": "SUG-AI-EXT-006",
    "linked_issue_id": "AI-EXT-006",
    "target_artifact": "AI_ANALYSIS_SPEC.md",
    "allowed_files": [
      "artifacts/current/AI_ANALYSIS_SPEC.md"
    ],
    "change_type": "추가",
    "proposed_change": "초기 평가 표본 30~50개와 사람 평가 절차를 권장 기준으로 추가하고 DeepEval/LLM Judge는 후속 후보로 둔다.",
    "example": "초기 표본은 Agent Framework, MCP Server, Skill 모음, Eval/Harness, README 부족 저장소, 오래된 저장소, Provider/MCP 호환성 이슈 저장소를 포함한다.",
    "rationale": "자동 평가 도구보다 평가 기준과 사람 검토 샘플 축적이 먼저다.",
    "expected_effect": "LLM 출력 품질 평가를 실제 저장소 표본에 기반해 안정화할 수 있다.",
    "recheck_condition": "평가 기준 섹션에 초기 표본 구성과 사람 평가 절차가 반영되어야 한다.",
    "change_risk": "approval_required",
    "change_group_id": "CG-AI-EXT-EVAL",
    "risk_reason": "운영 평가 절차와 비용 관리에 영향을 줄 수 있어 승인 후 반영하는 것이 적절하다.",
    "affected_areas": [
      "product_scope",
      "implementation_cost"
    ],
    "requires_human_approval": true
  }
]
```

## Fix Log JSON Contract
```json
{
  "baseline_id": "string",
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
