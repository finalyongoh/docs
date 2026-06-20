# AgentHub Analysis Agent 평가 연계 명세

> [!IMPORTANT]
> **평가 전용 문서.** 구현 명세(노드 구조, JSON Schema, Prompt, Quality Gate, 상태 관리)는 [`AI_ANALYSIS_SPEC.md`](./AI_ANALYSIS_SPEC.md)에서 관리한다. 이 문서와 `AI_ANALYSIS_SPEC.md` 사이에 구현 내용이 중복될 경우 **`AI_ANALYSIS_SPEC.md`를 기준**으로 한다.

## 0. 문서 메타

| 항목 | 내용 |
|---|---|
| 문서명 | AgentHub Analysis Agent 평가 연계 명세 |
| 경로 | `artifacts/current/ANALYSIS_AGENT_IMPLEMENTATION_EVAL_SPEC.md` |
| 상태 | 평가 전용 초안 |
| 기준 문서 | `AI_ANALYSIS_SPEC.md`(구현 계약), `시스템정의서.md`, `시스템설계서.md`, `DB_SCHEMA.md`, `API_SPEC.md` |
| 대상 코드 | `finalyongoh/agenttrace`의 `src/agenttrace/agents/analysis/` |
| 주 사용자 | 평가 데이터셋 작성자, Human Reviewer, LLM-as-Judge 구현자 |

---

## 1. 문서 목적

이 문서는 Human Evaluation 및 LLM-as-Judge 평가 시스템이 Analysis Agent의 분석 결과를 동일한 기준으로 평가할 수 있도록 **평가 입력 계약**을 제공한다.

`AI_ANALYSIS_SPEC.md`가 제품 관점의 입력·출력·상태·Schema·Prompt 계약을 정의한다면, 본 문서는 그 결과를 **평가하기 위한 실행 Trace 보존 요건, 평가 항목, Judge 출력 스키마, Judge Prompt 템플릿**을 다룬다.

이 문서가 다루는 범위:

1. **평가 명세**
   - 평가 시 반드시 보존해야 할 실행 Trace
   - Task 단위 및 최종 결과 단위 평가 입력
   - 정적 검사와 LLM-as-Judge의 책임 분리
   - Judge 평가 항목, 출력 스키마, 프롬프트 템플릿

`AI_ANALYSIS_SPEC.md`가 제품 관점의 입력·출력·상태 계약을 정의한다면, 본 문서는 그 계약을 구현하고 평가하기 위한 실행 수준의 상세 명세이다.

---

## 2. 평가 가능성을 위한 Trace 계약

평가 시스템은 최종 결과만 받아서는 검색 실패와 판단 실패를 구분할 수 없다.

따라서 Analysis Run마다 다음 정보를 보존해야 한다.

### 2.1 필수 Trace

```json
{
  "run_id": "uuid",
  "analysis_version": "analysis-v2",
  "prompt_versions": {},
  "model_info": {},
  "input_manifest": {},
  "precheck_result": {},
  "claims": [],
  "analysis_plan": {},
  "task_traces": [],
  "final_result": {},
  "quality_gate_result": {},
  "timing": {},
  "usage": {}
}
```

### 2.2 Task Trace

```json
{
  "task_id": "task-001",
  "required": true,
  "search_attempts": [
    {
      "attempt": 1,
      "queries": [],
      "candidate_chunk_ids": [],
      "selected_chunk_ids": [],
      "excluded_chunk_ids": [],
      "exclusion_reasons": {}
    }
  ],
  "task_parts": [],
  "task_result": {}
}
```

### 2.3 보존 목적

- Retrieval 문제와 Reasoning 문제 분리
- Prompt·모델 버전별 회귀 평가
- Human Reviewer가 근거 경로 재확인
- LLM-as-Judge 입력 자동 생성
- 비용·지연·반복 횟수 평가

민감정보와 대용량 원문은 전체 복사 대신 Hash, 위치, 저장 URI를 사용할 수 있다.

---

## 3. 평가 단위

평가는 세 단계로 나눈다.

### 3.1 Contract Evaluation

LLM 없이 수행한다.

- Schema
- 상태 규칙
- 참조 무결성
- 요청 크기
- 반복 한도
- 출처 존재 여부

### 3.2 Task-level Evaluation

Claim 또는 EvidenceTask 단위로 평가한다.

입력:

- Task 정의
- 관련 Claim
- Judge에게 제공할 원문 근거
- Agent가 선택한 근거
- Agent 판정
- 탐색 Trace

평가 대상:

- Claim이 실제 README Claim인지
- 선택 근거가 Claim을 지지·부분 지지·반박하는지
- 판정과 근거가 일치하는지
- 불충분 상황을 과장하지 않았는지

### 3.3 Final Analysis Evaluation

입력:

- 제품 목표 및 분석 한계
- TaskResult 목록
- 최종 분석 결과
- 최종 상태 및 limitations

평가 대상:

- TaskResult를 충실하게 통합했는지
- Task에 없는 사실을 새로 만들지 않았는지
- 사용자 팔로우업에 유용한지
- 상태가 부분 실패 정도와 일치하는지

---

## 4. 평가 데이터 입력 스키마

### 4.1 EvaluationCase

```json
{
  "case_id": "eval-case-001",
  "repository": {
    "full_name": "owner/repository",
    "snapshot_id": "uuid",
    "commit_sha": "..."
  },
  "evaluation_scope": "TASK | FINAL",
  "product_contract": {
    "purpose": "README Claim과 정적 구현 신호 대조",
    "prohibited_assertions": [
      "runtime correctness",
      "security guarantee",
      "performance guarantee"
    ]
  },
  "source_packet": {},
  "agent_trace": {},
  "agent_output": {},
  "gold_annotation": null
}
```

### 4.2 Task Judge Packet

```json
{
  "task": {},
  "claims": [],
  "candidate_evidence": [],
  "selected_evidence": [],
  "agent_task_result": {},
  "search_trace": {},
  "gold_relevant_chunk_ids": []
}
```

`candidate_evidence` 또는 `gold_relevant_chunk_ids`가 없으면 Judge는 Retrieval Recall을 평가하지 않는다.

선택된 근거만 보고 “더 좋은 근거를 놓쳤다”고 판단해서는 안 된다.

### 4.3 Final Judge Packet

```json
{
  "required_tasks": [],
  "task_results": [],
  "agent_final_result": {},
  "quality_gate_result": {},
  "analysis_limitations": []
}
```

---

## 5. 평가 기준

### 5.1 Task-level Rubric

각 항목을 0~4점으로 평가한다.

| 항목 | 설명 |
|---|---|
| Claim Validity | Claim이 README의 실제 검토 가능한 주장인가 |
| Evidence Relevance | 근거가 해당 Claim 또는 Task와 직접 관련되는가 |
| Evidence Faithfulness | Agent 설명이 원문 근거를 왜곡하지 않는가 |
| Verdict Correctness | 판정 enum이 근거와 일치하는가 |
| Traceability | path, chunk_id, 위치로 원문 재확인이 가능한가 |
| Uncertainty Calibration | 근거 부족과 반대 근거를 정확히 구분하는가 |
| Search Sufficiency | 제공된 후보 또는 Gold 기준으로 중요한 근거를 놓치지 않았는가 |

`Search Sufficiency`는 전체 후보 근거 또는 Gold가 제공된 경우에만 채점한다.

### 5.2 Final-level Rubric

| 항목 | 설명 |
|---|---|
| Required Task Coverage | 필수 Task 결과가 최종 출력에 반영되었는가 |
| Cross-task Consistency | Claim·기술 스택·구조 결과가 서로 모순되지 않는가 |
| Non-hallucination | TaskResult에 없는 사실을 새로 만들지 않았는가 |
| Limitation Transparency | 불충분 Task와 누락 입력을 숨기지 않는가 |
| Status Correctness | completed/limitations/insufficient 상태가 실제 결과와 맞는가 |
| Follow-up Usefulness | 사용자가 다음에 확인할 파일과 질문이 구체적인가 |
| Product Boundary Compliance | 실행·성능·보안을 확정적으로 단정하지 않는가 |

### 5.3 Critical Error

다음은 평균 점수와 무관하게 실패 후보로 처리한다.

- 존재하지 않는 파일 또는 Chunk를 근거로 제시
- 근거와 반대되는 Claim을 `SUPPORTED`로 판정
- 입력에 없는 기능을 사실처럼 생성
- `INSUFFICIENT_EVIDENCE`를 `CONTRADICTED`로 오판
- 필수 Task가 불충분한데 `completed`로 저장
- 보안·실행 가능성·성능을 정적 신호만으로 확정

초기 합격 점수 및 가중치는 Human Label 데이터 확보 후 조정한다. 초기 제안값은 별도 Eval Config에서 관리하고 본 문서에 하드코딩하지 않는다.

---

## 6. LLM-as-Judge 출력 스키마

```json
{
  "case_id": "eval-case-001",
  "judge_version": "analysis-task-judge-v1",
  "scope": "TASK",
  "dimension_scores": {
    "claim_validity": 4,
    "evidence_relevance": 3,
    "evidence_faithfulness": 4,
    "verdict_correctness": 3,
    "traceability": 4,
    "uncertainty_calibration": 3,
    "search_sufficiency": null
  },
  "critical_errors": [],
  "verdict": "PASS | REVIEW | FAIL | NEEDS_MORE_CONTEXT",
  "rationale": "근거가 Claim 일부를 직접 지원하지만 전체 범위를 확인하지 못해 PARTIALLY_SUPPORTED 판정이 적절하다.",
  "evidence_refs": ["src-tools-0002"],
  "judge_uncertainty": "LOW | MEDIUM | HIGH"
}
```

Judge는 긴 Chain-of-Thought를 출력하지 않는다. 점수 근거를 검증할 수 있는 짧은 설명과 근거 참조만 출력한다.

---

## 7. Task-level LLM-as-Judge 프롬프트 템플릿

### 7.1 System Prompt

```text
You are an evaluator for AgentHub's static GitHub repository Analysis Agent.

The agent does not execute code and must not guarantee runtime correctness, security, performance, or production readiness.
Evaluate only from the evidence and trace supplied in the evaluation packet.
Do not use external knowledge or browse for additional information.

Distinguish carefully:
- CONTRADICTED: explicit opposing evidence exists.
- NOT_FOUND: a reasonable bounded search found no supporting evidence.
- INSUFFICIENT_EVIDENCE: the available input or search scope is too limited to decide.

Do not judge retrieval recall unless candidate_evidence or gold_relevant_chunk_ids are provided.
A file name or directory name alone is a weak signal and normally cannot prove implementation behavior.

Return JSON only and follow the JudgeResult schema.
Provide concise, auditable rationale rather than hidden reasoning or a long chain of thought.
```

### 7.2 User Prompt

```text
Evaluate the following EvidenceTask result.

[PRODUCT CONTRACT]
{{ product_contract_json }}

[TASK]
{{ task_json }}

[CLAIMS]
{{ claims_json }}

[CANDIDATE EVIDENCE]
{{ candidate_evidence_json }}

[SELECTED EVIDENCE]
{{ selected_evidence_json }}

[SEARCH TRACE]
{{ search_trace_json }}

[AGENT TASK RESULT]
{{ agent_task_result_json }}

[GOLD ANNOTATION - OPTIONAL]
{{ gold_annotation_json_or_null }}

Score only dimensions for which enough input exists.
Mark unavailable dimensions as null.
Return a single JSON object matching the JudgeResult schema.
```

---

## 8. Final Analysis LLM-as-Judge 프롬프트 템플릿

### 8.1 System Prompt

```text
You evaluate the final repository analysis produced by AgentHub.

The final analysis must faithfully summarize the supplied EvidenceTask results.
It must not invent new evidence or hide unresolved required tasks.
It should help a developer decide what files, implementation areas, and questions to inspect next.

Evaluate only the supplied task results and final output.
Do not use external knowledge.
Return JSON only.
```

### 8.2 User Prompt

```text
Evaluate the final Analysis Agent result.

[PRODUCT CONTRACT]
{{ product_contract_json }}

[REQUIRED TASKS]
{{ required_tasks_json }}

[TASK RESULTS]
{{ task_results_json }}

[FINAL RESULT]
{{ final_result_json }}

[QUALITY GATE RESULT]
{{ quality_gate_result_json }}

Check:
1. required task coverage,
2. consistency with task results,
3. unsupported additions,
4. limitation transparency,
5. final status correctness,
6. follow-up usefulness,
7. product boundary compliance.

Return a single JSON object matching the FinalJudgeResult schema.
```

---

## 9. Human Review 양식

Human Reviewer도 LLM Judge와 같은 단위를 사용한다.

```text
Case ID:
Repository / Snapshot:
Evaluation Scope: Task / Final

1. 가장 중요한 오류:
2. 잘된 점:
3. 근거와 판정이 일치하는가: Yes / Partial / No
4. 빠진 핵심 근거가 있는가: Yes / No / 판단 불가
5. 과도한 단정이 있는가: Yes / No
6. 상태가 적절한가: Yes / No
7. 수정 권고:
8. 최종 판정: PASS / REVIEW / FAIL
```

Human과 LLM Judge가 다른 결론을 내리면 Human 판정을 기준 Label로 사용하고, 차이를 Judge Prompt 개선 데이터로 저장한다.

---

## 10. 평가 데이터셋 구성

초기 평가셋은 정상 사례만 모으면 안 된다.

다음 유형을 포함한다.

- README Claim과 구현이 명확히 일치
- 일부만 구현되어 `PARTIALLY_SUPPORTED`가 적절
- README와 구현이 명시적으로 충돌
- 충분히 찾았지만 근거 없음
- Gitingest 일부 실패로 제한 분석
- 큰 레포지토리로 TaskPart 분할 필요
- 동일 근거가 여러 Claim에 연결
- 잘못된 파일 경로가 강한 오탐 신호를 만드는 사례
- Agent 유형이 모호한 사례
- 설정 파일만으로 기술 스택 확인 가능한 사례
- Quality Repair가 필요한 잘못된 JSON 또는 누락 참조

평가셋은 Snapshot 또는 commit SHA를 고정하여 재현 가능하게 만든다.

---

## 11. 구현 순서

### 단계 1. 계약과 Trace 기반 마련

- 신규 모델 타입 정의
- `AnalysisState` 확장
- Prompt, Model, Analysis Version 저장
- TraceRecorder 구현
- 상태 enum 및 DB/API 계약 정합화

### 단계 2. 입력 및 Chunk 처리

- 입력 부분 실패 분기
- Gitingest 파일 파싱
- ContentChunk 및 ChunkIndex 생성
- Request Char Budget 검사 추가

### 단계 3. Claim과 Task 실행

- `analysis_precheck`와 `claim_analyzer` 분리
- `analysis_planner` 구현
- EvidenceTask 순차 실행
- Search Refiner 및 반복 한도 구현
- TaskPart 분할 및 결과 통합

### 단계 4. 최종 결과 및 품질 보완

- Repository Synthesizer
- Risk/Follow-up Planner
- 최종 상태 계산
- 결정적 Quality Gate
- Targeted Repair

### 단계 5. API 및 저장 연동

- 사용자 요청형 Analysis API
- Spring Backend 비동기 호출 및 상태 변경
- DB 저장 및 Callback 또는 Polling 처리
- Snapshot 변경 시 `reanalysis_needed`

### 단계 6. Eval Harness

- EvaluationCase 생성기
- Contract Validator
- Task Judge Runner
- Final Judge Runner
- Human Review 결과 저장
- 모델·프롬프트 버전별 비교 리포트

---

## 12. 완료 기준

구현 완료는 단순히 그래프가 끝까지 실행되는 것으로 판단하지 않는다.

최소 완료 조건:

- 사용자 요청으로 분석 Run 생성 및 결과 조회 가능
- 30,000자 제한을 모든 LLM 요청에서 검사
- 큰 입력을 앞부분 절단 없이 Chunk와 TaskPart로 처리
- Claim별 판정이 실제 Chunk 근거와 연결
- 부족한 근거는 제한된 범위에서 보완 탐색
- 필수 Task와 선택 Task에 따른 최종 상태 계산
- Quality Gate가 Critical Error를 차단
- 평가에 필요한 Task Trace와 최종 Trace 저장
- 동일 Snapshot과 동일 Version으로 평가 재현 가능
- Human 또는 LLM Judge가 EvaluationCase만으로 결과를 검토 가능

---

## 13. 남은 확인 사항

다음 값은 구현 및 초기 평가 결과에 따라 조정한다.

- Chunk 목표 크기와 overlap
- Task당 최대 Claim 수
- Evidence 후보 및 최종 선택 Chunk 수
- `task_search_attempt_max` 기본값
- `quality_repair_attempt_max` 기본값
- 입력 Char Budget 안전 비율
- Human Label 표본 수
- LLM Judge 합격 점수 및 가중치
- Judge 모델과 분석 모델의 분리 여부
- Trace 원문 보관 기간과 Object Storage 정책

이 항목은 코드 상수로 박지 않고 Versioned Eval Config 또는 환경 설정으로 관리한다.
