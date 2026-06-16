# Consolidated Review Results: run_20260616_001

- **Merged Passes**: product, contract, ai
- **Total Issues**: 6
- **Total Suggestions**: 6

## 1. Issues Summary

### Core Issues (Critical / Major)
#### [AI-EXT-003] 1차 요약 필드별 최소 근거 기준이 부족해 대상 사용자, Provider/Tool/MCP 지원 여부를 과잉 추론할 수 있다.
- **Severity**: Major
- **View**: 충분성
- **Detected By**: ai
- **Location**: artifacts/current/AI_ANALYSIS_SPEC.md (L165-165)
- **Reason**: 외부 보고서는 대상 사용자와 지원 범위는 근거가 있을 때만 제공해야 한다고 제안한다. 현재 문서는 README 기준이라는 방향은 있으나 필드별 출력 조건과 미출력 조건이 더 구체적이어야 한다.
- **Impact**: README에 없는 사용자를 추론하거나 명시되지 않은 Provider/MCP 지원을 확정처럼 표시할 수 있다.
- **Recommendation**: `target_users`, Provider/Tool/MCP 지원, 설치 전제, 지원 버전에 대해 최소 근거와 불명확할 때의 기록 위치를 정의한다.
- **Recheck Condition**: 1차 요약 필드 표 또는 별도 기준 표에 필드별 최소 근거와 불명확 시 처리 방식이 있어야 한다.

### Recommended Fixes (Minor / Suggestion)
#### [AI-EXT-001] `possible_agent_relevance`가 내부적으로는 보수적으로 정의되어 있으나 UI/API 표시에서 품질 또는 추천 신호로 오해될 수 있다.
- **Severity**: Minor
- **View**: 명확성
- **Detected By**: ai
- **Location**: artifacts/current/AI_ANALYSIS_SPEC.md (L107-107)
- **Reason**: 외부 보고서는 `Agent 관련성 높음`이 프로젝트 품질 점수가 아니라 검색·분류 적합성 신호라고 지적한다. 현재 문서는 내부 정의는 적절하지만 사용자 표시 제약이 더 명시적이어야 한다.
- **Impact**: 사용자가 Agent 관련성을 프로젝트 품질, 추천 순위, 프로덕션 적합성과 혼동할 수 있다.
- **Recommendation**: AI 분석 스펙과 API 설명에 `품질/추천 점수가 아님`을 명시하고 사용자 표시명을 `Agent 관련 가능성` 또는 `Agent 관련 힌트`로 낮춘다.
- **Recheck Condition**: `possible_agent_relevance` 설명에 품질/추천 점수가 아니라는 제약과 사용자 표시명 원칙이 포함되어야 한다.

#### [AI-EXT-002] `Evidence Signal`, `Risk Signal` 내부 용어가 사용자 화면에서 확정 증거나 확정 위험처럼 보일 수 있다.
- **Severity**: Minor
- **View**: 명확성
- **Detected By**: ai
- **Location**: artifacts/current/AI_ANALYSIS_SPEC.md (L43-43)
- **Reason**: 외부 보고서는 Evidence Signal은 검증된 증거처럼, Risk Signal은 보안·위험 확정 판정처럼 들린다고 지적한다. 내부 DB/API 필드명은 유지할 수 있으나 사용자 표시 용어는 완화해야 한다.
- **Impact**: 정적 신호 기반 후보 진단을 확정 판정처럼 받아들이는 UX 리스크가 생긴다.
- **Recommendation**: 사용자 표시명 매핑을 추가한다. `Evidence Signal`은 `관련 구현 근거` 또는 `구현 흔적`, `Risk Signal`은 `미확인·주의사항`으로 표시한다.
- **Recheck Condition**: AI_ANALYSIS_SPEC.md에 내부 필드명과 사용자 표시명 매핑 표가 있어야 한다.

#### [AI-EXT-004] 복잡한 트렌드 점수 제외는 명시되어 있지만 단일 품질 점수, 프로덕션 준비도 점수, 종합 추천 점수 제외가 직접적으로 드러나지 않는다.
- **Severity**: Minor
- **View**: 적정성
- **Detected By**: ai
- **Location**: artifacts/current/MVP_SCOPE.md (L199-199)
- **Reason**: 외부 보고서는 단일 프로젝트 품질 점수, 프로덕션 준비도 점수, 정적 성능 등급, 외부 점수 합산 추천 점수를 피하라고 제안한다. 현재 제외 항목은 방향은 같지만 범위가 좁게 표현되어 있다.
- **Impact**: 후속 설계에서 정적 신호를 종합 점수로 환산하는 기능이 MVP에 재유입될 수 있다.
- **Recommendation**: MVP 제외 항목에 단일 품질 점수, 단일 프로덕션 준비도 점수, 외부 점수 합산 종합 추천 점수를 명시한다.
- **Recheck Condition**: MVP_SCOPE.md 제외 항목에 단일 점수화 금지 항목이 명시되어야 한다.

#### [AI-EXT-005] 최근 Issues/PR/Discussions 분석은 가치가 있으나 MVP 자동 분석에 바로 넣기에는 오판 위험과 개발 비용이 크다.
- **Severity**: Suggestion
- **View**: 실행 가능성
- **Detected By**: ai
- **Location**: artifacts/current/DB_SCHEMA.md (L268-294)
- **Reason**: 외부 보고서는 최근 이슈 분석을 제안하면서도 오래된 문제와 이미 해결된 문제를 현재 위험처럼 표시할 가능성을 경고한다. 현재 DB는 기본 메타데이터 수준의 필드를 갖고 있다.
- **Impact**: 이슈 본문 분석을 성급히 도입하면 잘못된 위험 표시와 수집/분류 비용 증가가 발생할 수 있다.
- **Recommendation**: MVP에는 release/open issue count 같은 구조화 메타데이터만 사용하고, 이슈 본문 분석은 후속 고급 분석으로 분리한다.
- **Recheck Condition**: MVP_SCOPE.md 또는 AI_ANALYSIS_SPEC.md에 이슈 본문 분석의 후속 단계 분리 원칙이 기록되어야 한다.

#### [AI-EXT-006] 초기 평가 데이터셋과 사람 평가 절차는 유용하지만 DeepEval/LLM Judge 정식 도입은 후속으로 두는 것이 적절하다.
- **Severity**: Suggestion
- **View**: 실행 가능성
- **Detected By**: ai
- **Location**: artifacts/current/AI_ANALYSIS_SPEC.md (L26-26)
- **Reason**: 외부 보고서는 30~50개 저장소 초기 표본과 사람 평가, DeepEval 후보를 제안한다. 현재 단계에서는 평가 기준 안정화와 사람 검토 샘플 축적이 먼저다.
- **Impact**: 자동 평가 도구를 먼저 도입하면 비용과 판정 불일치 처리 기준이 불명확한 상태로 운영될 수 있다.
- **Recommendation**: AI_ANALYSIS_SPEC.md에는 초기 표본 구성과 사람 평가 절차를 권장 기준으로 추가하고, DeepEval/LLM Judge는 후속 후보로 둔다.
- **Recheck Condition**: 평가 기준에 초기 표본/사람 평가 절차가 추가되고 자동 평가 도구는 후속 후보로 표현되어야 한다.

## 2. Recommended Suggestions

### [SUG-AI-EXT-001] for Issue AI-EXT-001
- **Target Artifact**: AI_ANALYSIS_SPEC.md
- **Change Type**: 명확화
- **Change Risk**: auto_fix (Requires Approval: False)
- **Change Group ID**: CG-AI-EXT-TERMS
- **Risk Reason / Rationale**: 문서 표현 명확화이며 제품 범위, DB, API 계약 변경을 요구하지 않는다.
- **Affected Areas**: docs_only
- **Proposed Change**:
```
`possible_agent_relevance` 설명에 품질/추천 점수가 아니라는 제약과 사용자 표시명 원칙을 추가한다.
```
- **Example**:
```
`possible_agent_relevance`는 품질, 추천 순위, 프로덕션 적합성 점수가 아니며 사용자 화면에서는 `Agent 관련 가능성` 또는 `Agent 관련 힌트`로 표시한다.
```
- **Expected Effect**: Agent 관련성 값을 제품 품질 점수로 오해하는 위험을 줄인다.
- **Recheck Condition**: AI_ANALYSIS_SPEC.md와 API 표시 설명에 품질/추천 점수가 아니라는 문구가 존재한다.

### [SUG-AI-EXT-002] for Issue AI-EXT-002
- **Target Artifact**: AI_ANALYSIS_SPEC.md
- **Change Type**: 명확화
- **Change Risk**: auto_fix (Requires Approval: False)
- **Change Group ID**: CG-AI-EXT-TERMS
- **Risk Reason / Rationale**: 사용자 표시 원칙을 문서화하는 변경이며 데이터 구조 변경은 없다.
- **Affected Areas**: docs_only
- **Proposed Change**:
```
내부 필드명과 사용자 표시명 매핑 표를 추가한다.
```
- **Example**:
```
`evidence_signals` → 사용자 표시 `관련 구현 근거`, `risk_signals` → 사용자 표시 `미확인·주의사항`.
```
- **Expected Effect**: 정적 신호 기반 분석의 불확실성을 UI 문구에서 보존한다.
- **Recheck Condition**: AI_ANALYSIS_SPEC.md에 signal 표시명 매핑 표가 있다.

### [SUG-AI-EXT-003] for Issue AI-EXT-003
- **Target Artifact**: AI_ANALYSIS_SPEC.md
- **Change Type**: 추가
- **Change Risk**: auto_fix (Requires Approval: False)
- **Change Group ID**: CG-AI-EXT-EVIDENCE
- **Risk Reason / Rationale**: 기존 스펙의 보수적 해석을 명문화하는 변경이며 범위 확대가 아니다.
- **Affected Areas**: docs_only
- **Proposed Change**:
```
1차 요약 필드별 최소 근거 기준을 추가한다.
```
- **Example**:
```
`target_users`: README 또는 공식 문서에 대상 사용자가 명시된 경우만 출력. 불명확하면 `summary_limitations.missing_inputs` 또는 `notes`에 기록.
```
- **Expected Effect**: 1차 요약 결과의 과잉 추론과 허위 확신을 줄인다.
- **Recheck Condition**: target_users, Provider/Tool/MCP 지원, 설치 전제/지원 버전에 대한 최소 근거 기준이 있다.

### [SUG-AI-EXT-004] for Issue AI-EXT-004
- **Target Artifact**: MVP_SCOPE.md
- **Change Type**: 명확화
- **Change Risk**: auto_fix (Requires Approval: False)
- **Change Group ID**: CG-AI-EXT-SCOPE
- **Risk Reason / Rationale**: 이미 제외 방향인 항목을 구체화하는 문서 변경이다.
- **Affected Areas**: docs_only, mvp
- **Proposed Change**:
```
MVP 제외 항목에 단일 품질 점수, 단일 프로덕션 준비도 점수, 정적 성능 등급, 외부 점수 합산 종합 추천 점수를 명시한다.
```
- **Example**:
```
단일 프로젝트 품질 점수: 정적 신호만으로 종합 품질을 확정할 수 없으므로 제외.
```
- **Expected Effect**: 후속 설계에서 설명 불가능한 종합 점수 기능이 MVP로 유입되는 것을 막는다.
- **Recheck Condition**: MVP_SCOPE.md 제외 표에 단일 점수화 금지 항목들이 포함되어야 한다.

### [SUG-AI-EXT-005] for Issue AI-EXT-005
- **Target Artifact**: MVP_SCOPE.md
- **Change Type**: 분리
- **Change Risk**: approval_required (Requires Approval: True)
- **Change Group ID**: CG-AI-EXT-ISSUE-ANALYSIS
- **Risk Reason / Rationale**: MVP 범위와 후속 기능 정의에 영향을 주므로 사람 승인이 필요하다.
- **Affected Areas**: product_scope, mvp, implementation_cost
- **Proposed Change**:
```
최근 Issues/PR/Discussions 본문 분석은 MVP 자동 분석에서 제외하고 후속 고급 분석으로 분리한다.
```
- **Example**:
```
MVP는 구조화 메타데이터(open issue count, release metadata)만 사용하고 이슈 본문 분석은 `확인할 이슈 후보`로 제공하는 후속 기능으로 둔다.
```
- **Expected Effect**: MVP 범위를 안정화하고 잘못된 현재 위험 표시를 방지한다.
- **Recheck Condition**: 최근 이슈 본문 분석이 후속 고급 분석으로 분리되어 있어야 한다.

### [SUG-AI-EXT-006] for Issue AI-EXT-006
- **Target Artifact**: AI_ANALYSIS_SPEC.md
- **Change Type**: 추가
- **Change Risk**: approval_required (Requires Approval: True)
- **Change Group ID**: CG-AI-EXT-EVAL
- **Risk Reason / Rationale**: 운영 평가 절차와 비용 관리에 영향을 줄 수 있어 승인 후 반영하는 것이 적절하다.
- **Affected Areas**: product_scope, implementation_cost
- **Proposed Change**:
```
초기 평가 표본 30~50개와 사람 평가 절차를 권장 기준으로 추가하고 DeepEval/LLM Judge는 후속 후보로 둔다.
```
- **Example**:
```
초기 표본은 Agent Framework, MCP Server, Skill 모음, Eval/Harness, README 부족 저장소, 오래된 저장소, Provider/MCP 호환성 이슈 저장소를 포함한다.
```
- **Expected Effect**: LLM 출력 품질 평가를 실제 저장소 표본에 기반해 안정화할 수 있다.
- **Recheck Condition**: 평가 기준 섹션에 초기 표본 구성과 사람 평가 절차가 반영되어야 한다.
