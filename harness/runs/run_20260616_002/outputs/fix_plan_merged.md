## Fix Plan for product Pass

# 수정 제안서: run_20260616_002 product pass

- **평가 기준 버전**: current harness criteria
- **수행 일시**: 2026-06-16

## 수정 가이드라인 목록

없음.


## Fix Plan for contract Pass

# 수정 제안서: run_20260616_002 contract pass

- **평가 기준 버전**: current harness criteria
- **수행 일시**: 2026-06-16

## 수정 가이드라인 목록

없음.


## Fix Plan for ai Pass

# 수정 제안서: run_20260616_002 AI pass

- **평가 기준 버전**: current harness criteria
- **수행 일시**: 2026-06-16

## 수정 가이드라인 목록

### SUG-AI-RR-001 Summary 출력 필드와 최소 근거 기준 정합성 정리

- **연결된 이슈 ID**: AI-RR-001
- **변경 그룹 ID**: CG-AI-RR-SUMMARY-CONTRACT
- **대상 산출물**: `AI_ANALYSIS_SPEC.md` > 3.4 출력 데이터, 3.4.1 필드별 최소 근거 기준
- **수정 유형**: 명확화
- **변경 위험도**: approval_required
- **영향 영역**: docs_only, api, db, implementation_cost
- **사람 승인 필요**: true
- **위험도 판단 근거**: 독립 필드 추가로 결정하면 API/DB 계약에 영향이 있다.
- **제안하는 변경 방향**: Provider/Tool/MCP 지원과 설치 전제/지원 버전이 1차 Summary의 독립 출력 필드인지 보조 표시 항목인지 결정한다.
- **수정 예시 (Diff)**:

```diff
+ Provider/Tool/MCP 지원과 설치 전제/지원 버전은 MVP 1차 Summary의 독립 저장 필드가 아니다.
+ 근거가 있을 때 `readme_summary`, `followup_hints`, `summary_limitations.notes`에서 보조 정보로만 언급한다.
```

- **근거**: 출력 필드 표와 최소 근거 기준이 같은 정보 구조를 가리켜야 한다.
- **기대 효과**: 구현자가 필드 추가 여부를 오해하지 않는다.
- **재검토 조건**: 1차 Summary 출력 필드와 최소 근거 기준이 같은 정보 구조를 가리키도록 정리되어야 한다.

### SUG-AI-RR-002 결정 필요 항목 우선순위 추가

- **연결된 이슈 ID**: AI-RR-002
- **변경 그룹 ID**: CG-AI-RR-DECISION-PRIORITY
- **대상 산출물**: `AI_ANALYSIS_SPEC.md` > 11. 결정 필요 항목
- **수정 유형**: 명확화
- **변경 위험도**: approval_required
- **영향 영역**: product_scope, mvp, implementation_cost
- **사람 승인 필요**: true
- **위험도 판단 근거**: MVP 선행 결정 범위를 확정하는 변경이다.
- **제안하는 변경 방향**: 결정 필요 항목 표에 `결정 시점` 또는 `우선순위` 컬럼을 추가한다.
- **수정 예시 (Diff)**:

```diff
- | 항목 | 현재 상태 | 결정 필요 내용 |
+ | 항목 | 현재 상태 | 결정 시점 | 결정 필요 내용 |
+ | 최종 LLM Provider/모델 | `[확인 필요]` | MVP 전 필수 | Summary/Analysis별 기본 모델, fallback 모델, structured output 지원 방식 |
+ | README 입력 토큰 제한 | `[확인 필요]` | MVP 전 필수 | 최대 입력 길이, 잘림 기준, 우선 포함 섹션 |
+ | 큐 구현 방식 | `[확인 필요]` | MVP 중 결정 가능 | DB polling, Redis, MQ 등 구체 구현 |
```

- **근거**: 모든 미결정 항목을 같은 수준으로 두면 구현 선행 조건이 불명확하다.
- **기대 효과**: MVP 구현 계획과 비용 산정이 쉬워진다.
- **재검토 조건**: 결정 필요 항목에 결정 시점 또는 우선순위가 추가되어야 한다.
