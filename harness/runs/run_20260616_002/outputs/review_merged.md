# Consolidated Review Results: run_20260616_002

- **Merged Passes**: product, contract, ai
- **Total Issues**: 2
- **Total Suggestions**: 2

## 1. Issues Summary

### Core Issues (Critical / Major)
#### [AI-RR-001] 1차 Summary의 최소 근거 기준에 Provider/Tool/MCP 지원과 설치 전제/지원 버전이 추가됐지만, 1차 Summary 출력 필드에는 해당 정보를 담을 명시 필드가 없다.
- **Severity**: Major
- **View**: 정합성
- **Detected By**: ai
- **Location**: artifacts/current/AI_ANALYSIS_SPEC.md (L176-180)
- **Reason**: 3.4 출력 데이터는 `target_users`, `possible_agent_relevance`, `followup_hints`, `summary_limitations` 등을 정의하지만 Provider/Tool/MCP 지원이나 설치 전제/지원 버전을 독립 출력으로 정의하지 않는다. 그런데 3.4.1은 이 항목들을 필드/항목 기준으로 다루며 근거 부족 시 `summary_limitations`에 기록하라고 한다.
- **Impact**: 구현자가 해당 정보를 어디에 출력해야 하는지 혼동할 수 있다. API/DB 필드 추가로 해석하면 계약 변경이 되고, 기존 필드의 표시 보조 정보로 해석하면 사용자 화면 요구가 불명확해진다.
- **Recommendation**: MVP에서는 Provider/Tool/MCP 지원과 설치 전제/지원 버전을 독립 1차 Summary 필드로 추가할지, 아니면 `readme_summary`/`followup_hints`/`summary_limitations` 내부의 보조 항목으로만 다룰지 결정해 명시한다.
- **Recheck Condition**: 1차 Summary 출력 필드와 최소 근거 기준이 같은 정보 구조를 가리키도록 정리되어야 한다.

### Recommended Fixes (Minor / Suggestion)
#### [AI-RR-002] AI 분석 MVP 구현에 영향을 주는 결정 필요 항목들이 모두 같은 `[확인 필요]` 상태로 남아 있어 선행 결정과 후행 결정이 구분되지 않는다.
- **Severity**: Minor
- **View**: 실행 가능성
- **Detected By**: ai
- **Location**: artifacts/current/AI_ANALYSIS_SPEC.md (L1093-1104)
- **Reason**: 최종 LLM Provider/모델, 입력 토큰 제한, file tree depth, 설정 파일 수집 범위, Agent 유형 enum, 일일 쿼터, 큐 구현 방식은 구현 순서와 비용에 직접 영향을 준다. 현재 표는 어떤 항목이 MVP 구현 전 필수 결정인지, 어떤 항목이 후속으로 미뤄도 되는지 구분하지 않는다.
- **Impact**: MVP 착수 시 모델/토큰/수집 범위/큐 방식이 동시에 미결정으로 남아 구현 계획과 비용 산정이 흔들릴 수 있다.
- **Recommendation**: 결정 필요 항목 표에 `MVP 전 필수`, `MVP 중 결정 가능`, `후속 가능` 같은 우선순위 또는 결정 시점을 추가한다.
- **Recheck Condition**: 결정 필요 항목에 결정 시점 또는 우선순위가 추가되어야 한다.

## 2. Recommended Suggestions

### [SUG-AI-RR-001] for Issue AI-RR-001
- **Target Artifact**: AI_ANALYSIS_SPEC.md
- **Change Type**: 명확화
- **Change Risk**: approval_required (Requires Approval: True)
- **Change Group ID**: CG-AI-RR-SUMMARY-CONTRACT
- **Risk Reason / Rationale**: 독립 필드 추가로 결정하면 API/DB 계약에 영향이 있으므로 사람 승인이 필요하다.
- **Affected Areas**: docs_only, api, db, implementation_cost
- **Proposed Change**:
```
Provider/Tool/MCP 지원과 설치 전제/지원 버전이 1차 Summary의 독립 출력 필드인지 보조 표시 항목인지 결정하고, 출력 필드 표와 최소 근거 기준을 일치시킨다.
```
- **Example**:
```
보수안: `Provider/Tool/MCP 지원`과 `설치 전제/지원 버전`은 독립 필드가 아니라 `readme_summary`, `followup_hints`, `summary_limitations`에서 근거가 있을 때만 언급하는 보조 항목이라고 명시한다.
```
- **Expected Effect**: 1차 Summary 구현과 API/DB 계약 해석의 혼선을 줄인다.
- **Recheck Condition**: 1차 Summary 출력 필드와 최소 근거 기준이 같은 정보 구조를 가리키도록 정리되어야 한다.

### [SUG-AI-RR-002] for Issue AI-RR-002
- **Target Artifact**: AI_ANALYSIS_SPEC.md
- **Change Type**: 명확화
- **Change Risk**: approval_required (Requires Approval: True)
- **Change Group ID**: CG-AI-RR-DECISION-PRIORITY
- **Risk Reason / Rationale**: MVP 선행 결정 범위를 확정하는 변경이므로 사람 승인이 필요하다.
- **Affected Areas**: product_scope, mvp, implementation_cost
- **Proposed Change**:
```
결정 필요 항목 표에 결정 시점 또는 우선순위 컬럼을 추가한다.
```
- **Example**:
```
`최종 LLM Provider/모델`, `README 입력 토큰 제한`, `shallow file tree depth`, `주요 설정 파일 수집 범위`, `Agent 유형 enum`은 MVP 전 필수 결정 후보로 분류한다.
```
- **Expected Effect**: MVP 구현 계획과 비용 산정의 불확실성을 줄인다.
- **Recheck Condition**: 결정 필요 항목에 결정 시점 또는 우선순위가 추가되어야 한다.
