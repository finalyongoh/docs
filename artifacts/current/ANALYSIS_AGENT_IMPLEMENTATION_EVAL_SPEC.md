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

## 2. 핵심 원칙

### 2.1 사용자 요청형 분석

1차 Summary는 배치에서 미리 생성해 저장한다.

2차 Analysis Agent는 사용자가 레포지토리 상세 화면에서 분석을 요청할 때 실행한다.

```text
사용자 분석 요청
→ Spring Backend가 repository_analyses 실행 레코드 생성
→ AgentTrace Analysis API 비동기 호출
→ 분석 결과 및 상태 저장
→ 사용자가 상태와 결과 조회
```

### 2.2 Summary와 Analysis 책임 분리

| 구분 | 책임 |
|---|---|
| Summary Service | README와 메타데이터를 바탕으로 프로젝트 개요를 빠르게 요약 |
| Analysis Agent | README Claim을 추출하고 정적 파일·설정·코드 신호와 대조 |

Analysis Agent는 Summary 문장이나 프로젝트 소개를 다시 생성하지 않는다.

`claim_analyzer`는 README에서 **검토할 Claim만 추출**한다. 분석 대상 여부와 최소 입력 확인은 `analysis_precheck`가 담당한다.

### 2.3 정적 근거 기반 분석

MVP는 다음을 수행하지 않는다.

- 코드 실행
- 테스트 및 Benchmark 실행
- 런타임 Trace 수집
- 보안 취약점 확정
- 성능·확장성·운영 적합성 확정
- 모든 언어에 대한 완전한 AST 분석

결과는 검증 보장이 아니라 **정적 근거를 기반으로 한 대조 결과와 팔로우업 가이드**이다.

### 2.4 Evidence-first와 출처 추적

모든 Claim 판정은 하나 이상의 추적 가능한 근거를 가져야 한다.

근거에는 최소한 다음 정보가 필요하다.

```text
repository snapshot
file path
chunk_id
원문 line 또는 character 범위
근거 발췌문
해당 근거가 연결된 claim_id 또는 task_id
```

### 2.5 제한된 반복

근거가 부족하더라도 즉시 Claim을 확정하지 않는다. 검색 조건과 탐색 범위를 보완하여 다시 탐색한다.

반복은 반드시 제한한다.

- `task_search_attempt`: 개별 EvidenceTask 탐색 반복
- `quality_repair_attempt`: 최종 결과 Quality Gate 보완 반복

초기 구현 기본값은 다음과 같이 두되 환경 설정으로 변경 가능하게 한다.

```text
task_search_attempt_max = 3
quality_repair_attempt_max = 1
```

### 2.6 3만 자 요청 제한

LLM 요청 전체는 30,000자를 초과하지 않아야 한다.

제한 계산 대상은 Chunk 본문만이 아니다.

```text
System Prompt
+ Task 지시문
+ Claim 및 Task 정보
+ Evidence Chunk
+ 출력 JSON Schema
+ 기타 메타데이터
```

안전 여유를 두기 위해 초기 입력 목표값은 다음처럼 구성한다.

```text
max_request_chars = 30,000
recommended_input_budget_chars = 24,000
```

`recommended_input_budget_chars`는 모델 및 Provider에 따라 설정값으로 관리한다.

---

## 3. 최종 워크플로우

```mermaid
graph TD
    START[사용자 분석 요청] --> create_analysis[분석 실행 상태 생성]
    create_analysis --> collect_inputs[Snapshot·Summary·Gitingest 입력 조회]

    collect_inputs -->|필수 입력 실패| fail_analysis[실패 결과 구성]
    collect_inputs -->|보완 수집 가능| input_recovery[누락 입력 재수집]
    input_recovery --> collect_inputs
    collect_inputs -->|정상 또는 제한 분석 가능| analysis_precheck

    analysis_precheck[최소 입력·분석 범위 확인]
    analysis_precheck -->|분석 불가| finalize_analysis
    analysis_precheck -->|분석 가능| content_preprocessor

    content_preprocessor[파일 분리·정규화·Chunk 생성]
    content_preprocessor --> chunk_index[ChunkIndex 생성]

    chunk_index --> claim_analyzer
    claim_analyzer[README에서 검토할 Claim 추출]
    claim_analyzer --> analysis_planner

    analysis_planner[Claim 관계 분석 및 EvidenceTask 생성]
    analysis_planner --> select_task[다음 EvidenceTask 선택]

    select_task --> evidence_scout[관련 파일·Chunk 탐색]
    evidence_scout --> request_builder[요청 예산 계산 및 TaskPart 구성]

    request_builder -->|예산 이내| task_part_evaluator[TaskPart 평가]
    request_builder -->|예산 초과| split_task_part[근거 묶음 물리 분할]
    split_task_part --> task_part_evaluator

    task_part_evaluator --> task_result_aggregator[TaskPart 결과를 Task 결과로 통합]
    task_result_aggregator --> task_decision{Task 판정 가능?}

    task_decision -->|판정 가능| finalize_task[Task 결과 확정]
    task_decision -->|추가 탐색 가능| search_refiner[검색어·파일 범위 보완]
    task_decision -->|추가 탐색 불가| finalize_task

    search_refiner -->|새 후보 있음·반복 한도 이내| evidence_scout
    search_refiner -->|새 후보 없음 또는 한도 초과| finalize_task

    finalize_task --> all_tasks_done{모든 EvidenceTask 완료?}
    all_tasks_done -- 아니오 --> select_task
    all_tasks_done -- 예 --> repository_synthesizer

    repository_synthesizer[Task 결과를 하나의 분석 결과로 통합]
    repository_synthesizer --> risk_and_followup_planner
    risk_and_followup_planner[주의사항·후속 확인 경로 생성]
    risk_and_followup_planner --> finalize_analysis

    finalize_analysis[최종 상태·한계·출력 구성]
    finalize_analysis --> quality_gate

    quality_gate -->|품질 충족| persist_analysis
    quality_gate -->|출력 형식 보완| result_repair
    quality_gate -->|특정 Task 근거 보완| targeted_evidence_repair
    quality_gate -->|보완 한도 초과| persist_analysis

    result_repair --> quality_gate
    targeted_evidence_repair --> evidence_scout

    fail_analysis --> persist_analysis
    persist_analysis[결과·Trace·상태 저장] --> END
```

---

## 4. 입력 수집 및 부분 실패 정책

### 4.1 입력 묶음

Analysis Agent의 논리적 입력은 다음과 같다.

```json
{
  "run_id": "uuid",
  "repository_id": "uuid",
  "snapshot_id": "uuid",
  "summary_id": "uuid",
  "repository": {
    "full_name": "owner/repository",
    "github_url": "https://github.com/owner/repository"
  },
  "metadata": {},
  "summary": {},
  "readme": "...",
  "file_tree": [],
  "gitingest_content": "...",
  "selected_files": []
}
```

실제 API에서는 원문 대신 `raw_storage_uri` 또는 내부 파일 참조를 전달할 수 있다.

### 4.2 네 가지 입력 경로

| 경로 | 조건 | 처리 |
|---|---|---|
| 정상 분석 | Snapshot, README, file tree, 주요 본문 사용 가능 | 전체 흐름 실행 |
| 보완 수집 가능 | Gitingest 일시 실패, 일부 파일 누락 | 제한 재시도 또는 필요한 파일만 재수집 |
| 제한 분석 가능 | Snapshot, README, file tree는 있으나 전체 본문 부족 | 분석 계속, 본문이 필요한 Task는 제한 상태 허용 |
| 분석 불가 | Repository 식별 또는 Snapshot 기준 없음, README와 file tree 모두 없음 | `failed` 또는 `insufficient_evidence`로 종료 |

시스템 장애와 근거 부족을 구분한다.

- API 장애, 파싱 예외, 저장 실패: `failed`
- 입력은 정상 처리했지만 필수 근거가 없음: `insufficient_evidence`

---

## 5. ContentChunk와 ChunkIndex

### 5.1 ContentChunk

```json
{
  "chunk_id": "src-server-0003",
  "path": "src/server.py",
  "file_role": "SOURCE",
  "chunk_order": 3,
  "char_start": 8200,
  "char_end": 12650,
  "line_start": 210,
  "line_end": 327,
  "char_count": 4450,
  "content_hash": "sha256:...",
  "content": "..."
}
```

### 5.2 분할 원칙

- 파일 경계를 유지한다.
- Markdown는 Heading 경계를 우선한다.
- 소스코드는 함수·클래스·블록 경계를 우선하되 MVP에서는 줄 단위 분할을 허용한다.
- 설정 파일은 가능한 한 최상위 객체 또는 섹션 단위를 유지한다.
- 앞부분만 남기고 뒤를 버리는 단순 절단을 금지한다.
- 각 Chunk에 원본 위치와 Hash를 남긴다.

초기 권장값:

```text
chunk_target_chars = 4,000
chunk_max_chars = 6,000
chunk_overlap_chars = 300
```

이 값은 구현 초기값이며 실제 평가 결과에 따라 조정한다.

### 5.3 ChunkIndex

ChunkIndex는 MVP에서 Vector DB를 필수로 요구하지 않는다.

초기 구현은 다음 신호를 조합한다.

- 파일 경로 및 파일 역할
- Claim 키워드
- 설정 파일명
- Agent 유형별 경로 힌트
- Chunk의 간단한 키워드 또는 Symbol 목록

향후 Retrieval Recall이 부족할 때 Embedding 검색 또는 Reranker를 추가한다.

---

## 6. Analysis Precheck와 Claim Analyzer

### 6.1 analysis_precheck

책임:

- 필수 입력 존재 여부 확인
- Snapshot 일관성 확인
- Summary와 Snapshot 기준 불일치 확인
- AgentHub 분석 범위에 포함될 가능성 판단
- 제한 분석 여부 결정

출력 예시:

```json
{
  "eligible": true,
  "mode": "FULL",
  "reason_codes": [],
  "limitations": []
}
```

`mode` 후보:

- `FULL`
- `DEGRADED`
- `NOT_ANALYZABLE`

### 6.2 claim_analyzer

책임:

- README에서 실제로 대조할 가치가 있는 Claim 추출
- Claim 원문 위치 저장
- 중복되거나 지나치게 추상적인 Claim 제거

하지 않는 일:

- Summary 재생성
- 최종 Agent 유형 확정
- Claim의 구현 여부 판정
- 파일 근거 탐색

Claim 예시:

```json
{
  "claim_id": "claim-001",
  "claim_text": "The project supports dynamic tool registration.",
  "source_path": "README.md",
  "source_line_start": 42,
  "source_line_end": 43,
  "claim_type": "FEATURE",
  "importance": "HIGH",
  "extraction_confidence": 0.86
}
```

---

## 7. AnalysisPlan과 EvidenceTask

### 7.1 AnalysisPlan

```json
{
  "plan_id": "plan-001",
  "required_task_ids": ["task-001", "task-002"],
  "optional_task_ids": ["task-003"],
  "tasks": []
}
```

### 7.2 EvidenceTask

EvidenceTask는 개별 Claim 하나가 아니라 **공통 근거 영역을 공유하는 Claim 묶음 또는 분석 항목**이다.

```json
{
  "task_id": "task-001",
  "task_type": "CLAIM_VERIFICATION",
  "title": "MCP 서버 및 Tool 등록 구현 확인",
  "required": true,
  "claim_ids": ["claim-001", "claim-002"],
  "target_paths": ["src/", "server/", "mcp/"],
  "search_queries": ["register tool", "MCP server", "stdio transport"],
  "success_criteria": [
    "각 Claim에 직접 연결되는 코드 또는 설정 근거 확보",
    "근거 위치가 path와 chunk_id로 추적 가능"
  ],
  "stop_conditions": [
    "판정 기준 충족",
    "새 후보 없음",
    "탐색 반복 한도 도달"
  ],
  "max_search_attempts": 3
}
```

### 7.3 Task 유형

초기 유형은 다음으로 제한한다.

- `CLAIM_VERIFICATION`
- `AGENT_TYPE`
- `TECH_STACK`
- `ARCHITECTURE`
- `HARNESS_OR_EVAL`
- `RISK`
- `FOLLOWUP`

`HARNESS_OR_EVAL`은 별도 고정 노드가 아니라 AnalysisPlan이 필요할 때 생성하는 Task 유형이다.

### 7.4 Planner와 RequestBuilder 책임

| 구성요소 | 책임 |
|---|---|
| Analysis Planner | 무엇을 함께 분석할지 의미 단위 Task 구성 |
| Request Builder | Task를 3만 자 제한에 맞는 실제 LLM 요청으로 물리 분할 |

Planner는 예상 크기가 명백히 큰 Task를 사전 분리할 수 있지만, 최종 요청 크기 보장은 Request Builder가 담당한다.

---

## 8. EvidenceTask 실행과 종료 조건

### 8.1 Evidence Scout

Evidence Scout는 Task의 검색어, Claim, 경로 힌트를 이용해 관련 Chunk 후보를 가져온다.

후보 우선순위 예시:

1. Claim에 직접 언급된 파일
2. 설정 및 Manifest 파일
3. 핵심 Source 파일
4. Test 및 Example
5. 문서
6. 경로명만 관련 있는 파일

단순 파일명 일치만으로 구현 근거를 확정하지 않는다.

### 8.2 Request Builder와 TaskPart

```json
{
  "part_id": "task-001-part-01",
  "task_id": "task-001",
  "part_index": 1,
  "part_count": 2,
  "claim_ids": ["claim-001"],
  "chunk_ids": ["src-server-0001", "src-tools-0002"],
  "request_char_count": 21750
}
```

입력 초과 시 처리 순서:

1. 중복 Chunk 제거
2. 동일 내용을 반복하는 문서 근거 축소
3. 우선순위가 낮은 Chunk 제외
4. Task 의미를 유지한 채 TaskPart로 물리 분할

앞부분만 남기는 단순 절단은 허용하지 않는다.

### 8.3 Claim 판정

Claim 판정 enum:

- `SUPPORTED`
- `PARTIALLY_SUPPORTED`
- `CONTRADICTED`
- `NOT_FOUND`
- `INSUFFICIENT_EVIDENCE`

구분:

| 판정 | 의미 |
|---|---|
| `SUPPORTED` | Claim의 핵심 내용을 직접 뒷받침하는 정적 근거 확인 |
| `PARTIALLY_SUPPORTED` | Claim 일부만 확인되거나 범위가 README 표현보다 좁음 |
| `CONTRADICTED` | Claim과 명백히 반대되는 구현 또는 설정 확인 |
| `NOT_FOUND` | 충분한 범위를 탐색했지만 관련 근거를 찾지 못함 |
| `INSUFFICIENT_EVIDENCE` | 입력 또는 탐색 범위가 부족해 판정 자체가 어려움 |

근거가 아직 부족하지만 추가 탐색 가능성이 남아 있으면 Claim을 확정하지 않는다.

### 8.4 Task 종료 조건

Task는 다음 중 하나일 때 종료한다.

- 필요한 Claim 판정 기준 충족
- 명백한 반대 근거 확인
- 더 이상 새로운 후보 Chunk 없음
- 동일 탐색 결과 반복
- `task_search_attempt_max` 도달
- 요청 예산 또는 전체 분석 예산 소진

TaskResult 예시:

```json
{
  "task_id": "task-001",
  "status": "RESOLVED",
  "search_attempts": 2,
  "claim_verdicts": [
    {
      "claim_id": "claim-001",
      "verdict": "PARTIALLY_SUPPORTED",
      "reason": "Tool 등록 함수는 확인되지만 README가 암시하는 완전한 동적 등록 범위는 확인되지 않음",
      "evidence_refs": ["src-tools-0002"]
    }
  ],
  "limitations": []
}
```

Task status:

- `RESOLVED`
- `RESOLVED_WITH_LIMITATIONS`
- `INSUFFICIENT_EVIDENCE`
- `FAILED`

---

## 9. 결과 통합 및 최종 상태

### 9.1 Repository Synthesizer

Repository Synthesizer는 새로운 근거를 만들지 않는다.

입력은 확정된 TaskResult만 사용한다.

출력:

- Agent 유형 후보
- 기술 스택 요약
- 구조 및 주요 기능 요약
- Claim별 판정
- Risk 후보
- 확인할 파일 및 질문
- 분석 한계

### 9.2 최종 상태 결정

| 상태 | 조건 |
|---|---|
| `completed` | 모든 필수 Task가 충분히 해결되고 Critical 품질 오류 없음 |
| `completed_with_limitations` | 핵심 결과는 제공 가능하지만 일부 선택 Task, 부가 Claim 또는 입력이 제한됨 |
| `insufficient_evidence` | 하나 이상의 핵심 필수 Task가 해결되지 않아 중심 결론을 제공하기 어려움 |
| `failed` | API, 파싱, 실행, 저장 등 시스템 실패로 유효한 결과 생성 불가 |
| `uncertain_classification` | 근거 분석은 가능하지만 대표 Agent 유형 분류가 불확실 |
| `reanalysis_needed` | 현재 Snapshot과 분석 기준 Snapshot이 다름 |

일부 Task가 `INSUFFICIENT_EVIDENCE`라도 핵심 필수 Task가 해결되었다면 `completed_with_limitations`를 사용할 수 있다.

모든 불충분 Task는 `analysis_limitations`에 숨김없이 기록한다.

---

## 10. Quality Gate와 Targeted Repair

### 10.1 결정적 검사

LLM 호출 없이 검사할 수 있는 항목:

- JSON Schema 준수
- 필수 필드 누락
- 존재하지 않는 `claim_id`, `chunk_id`, `path` 참조
- Claim과 Evidence 연결 누락
- 요청 크기 30,000자 초과
- 반복 횟수 초과
- `completed`인데 필수 Task가 불충분한 상태
- 근거 없는 높은 확신도
- 금지된 단정 표현

### 10.2 Targeted Repair

Quality Gate 실패 시 전체 분석을 처음부터 다시 실행하지 않는다.

| 오류 유형 | 보완 경로 |
|---|---|
| JSON 형식·누락 필드 | `result_repair` |
| 특정 Claim의 근거 연결 누락 | 해당 Task만 `targeted_evidence_repair` |
| 최종 상태 계산 오류 | `finalize_analysis` 재실행 |
| 통합 문장 간 모순 | `repository_synthesizer` 재실행 |

`quality_repair_attempt_max`를 초과하면 다음처럼 처리한다.

- 유효한 핵심 결과가 존재: `completed_with_limitations`
- 핵심 결과가 무효: `failed` 또는 `insufficient_evidence`

---

## 11. 권장 LangGraph 구현 구조

```text
src/agenttrace/agents/analysis/
├── graph.py
├── state.py
├── models.py
├── routing.py
├── nodes/
│   ├── collect_inputs.py
│   ├── input_recovery.py
│   ├── analysis_precheck.py
│   ├── content_preprocessor.py
│   ├── claim_analyzer.py
│   ├── analysis_planner.py
│   ├── evidence_scout.py
│   ├── request_builder.py
│   ├── task_part_evaluator.py
│   ├── task_result_aggregator.py
│   ├── search_refiner.py
│   ├── repository_synthesizer.py
│   ├── risk_and_followup.py
│   ├── finalize_analysis.py
│   ├── quality_gate.py
│   ├── result_repair.py
│   └── persist_analysis.py
├── services/
│   ├── chunker.py
│   ├── chunk_index.py
│   ├── request_budget.py
│   ├── evidence_retriever.py
│   └── trace_recorder.py
├── prompts/
│   ├── extract_claims.md
│   ├── plan_evidence_tasks.md
│   ├── evaluate_task_part.md
│   ├── synthesize_repository.md
│   ├── generate_risk_followup.md
│   └── repair_result.md
└── criteria/
    ├── agent_type_keywords.py
    ├── banned_assertions.py
    └── quality_rules.py
```

### 11.1 현재 구현에서의 주요 변경

- 기존 `analyzer`를 `analysis_precheck`와 `claim_analyzer`로 분리
- 경로 기반 단일 `evidence_scout`를 Chunk 검색 기반으로 확장
- 고정 `harness_analyzer` 노드를 `HARNESS_OR_EVAL` EvidenceTask로 전환
- `quality_gate → persist` 직선 흐름을 Targeted Repair 흐름으로 변경
- `AnalysisState`에 Plan, Chunk, Task, 반복 횟수, Trace 필드 추가
- 파일 저장 전용 `persist_analysis`를 운영 DB 저장 계약에 맞게 확장

### 11.2 MVP 구현 범위

초기 구현에서는 복잡도를 줄이기 위해 다음을 권장한다.

- EvidenceTask 순차 실행
- 파일 경로·키워드 기반 Chunk 검색
- Vector DB 미사용
- `task_search_attempt_max = 3`
- `quality_repair_attempt_max = 1`
- 최종 결과와 평가용 Trace를 JSON으로 우선 저장

향후 필요 시 추가:

- LangGraph `Send` 기반 병렬 Task 처리
- Embedding 검색 및 Reranker
- Task·Chunk 캐시
- 모델 라우팅
- 분석 비용 최적화

---

## 12. 평가 가능성을 위한 Trace 계약

평가 시스템은 최종 결과만 받아서는 검색 실패와 판단 실패를 구분할 수 없다.

따라서 Analysis Run마다 다음 정보를 보존해야 한다.

### 12.1 필수 Trace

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

### 12.2 Task Trace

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

### 12.3 보존 목적

- Retrieval 문제와 Reasoning 문제 분리
- Prompt·모델 버전별 회귀 평가
- Human Reviewer가 근거 경로 재확인
- LLM-as-Judge 입력 자동 생성
- 비용·지연·반복 횟수 평가

민감정보와 대용량 원문은 전체 복사 대신 Hash, 위치, 저장 URI를 사용할 수 있다.

---

## 13. 평가 단위

평가는 세 단계로 나눈다.

### 13.1 Contract Evaluation

LLM 없이 수행한다.

- Schema
- 상태 규칙
- 참조 무결성
- 요청 크기
- 반복 한도
- 출처 존재 여부

### 13.2 Task-level Evaluation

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

### 13.3 Final Analysis Evaluation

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

## 14. 평가 데이터 입력 스키마

### 14.1 EvaluationCase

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

### 14.2 Task Judge Packet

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

### 14.3 Final Judge Packet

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

## 15. 평가 기준

### 15.1 Task-level Rubric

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

### 15.2 Final-level Rubric

| 항목 | 설명 |
|---|---|
| Required Task Coverage | 필수 Task 결과가 최종 출력에 반영되었는가 |
| Cross-task Consistency | Claim·기술 스택·구조 결과가 서로 모순되지 않는가 |
| Non-hallucination | TaskResult에 없는 사실을 새로 만들지 않았는가 |
| Limitation Transparency | 불충분 Task와 누락 입력을 숨기지 않는가 |
| Status Correctness | completed/limitations/insufficient 상태가 실제 결과와 맞는가 |
| Follow-up Usefulness | 사용자가 다음에 확인할 파일과 질문이 구체적인가 |
| Product Boundary Compliance | 실행·성능·보안을 확정적으로 단정하지 않는가 |

### 15.3 Critical Error

다음은 평균 점수와 무관하게 실패 후보로 처리한다.

- 존재하지 않는 파일 또는 Chunk를 근거로 제시
- 근거와 반대되는 Claim을 `SUPPORTED`로 판정
- 입력에 없는 기능을 사실처럼 생성
- `INSUFFICIENT_EVIDENCE`를 `CONTRADICTED`로 오판
- 필수 Task가 불충분한데 `completed`로 저장
- 보안·실행 가능성·성능을 정적 신호만으로 확정

초기 합격 점수 및 가중치는 Human Label 데이터 확보 후 조정한다. 초기 제안값은 별도 Eval Config에서 관리하고 본 문서에 하드코딩하지 않는다.

---

## 16. LLM-as-Judge 출력 스키마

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

## 17. Task-level LLM-as-Judge 프롬프트 템플릿

### 17.1 System Prompt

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

### 17.2 User Prompt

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

## 18. Final Analysis LLM-as-Judge 프롬프트 템플릿

### 18.1 System Prompt

```text
You evaluate the final repository analysis produced by AgentHub.

The final analysis must faithfully summarize the supplied EvidenceTask results.
It must not invent new evidence or hide unresolved required tasks.
It should help a developer decide what files, implementation areas, and questions to inspect next.

Evaluate only the supplied task results and final output.
Do not use external knowledge.
Return JSON only.
```

### 18.2 User Prompt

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

## 19. Human Review 양식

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

## 20. 평가 데이터셋 구성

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

## 21. 구현 순서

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

## 22. 완료 기준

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

## 23. 남은 확인 사항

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
