# AgentHub Analysis Agent 평가 연계 명세

> [!IMPORTANT]
> **평가 연계 보조 문서.** 본 문서는 2차 Analysis Agent의 정식 평가 시스템을 다루지 않는다. 정식 평가 시스템 설계 및 구현은 기술 분석 보고서 생성 기능 완성 후 별도 후속 과제로 진행한다.  
> 본 명세는 [`AI_ANALYSIS_SPEC.md`](./AI_ANALYSIS_SPEC.md)의 개편된 기술 분석 파이프라인(8대 공통 영역, AreaFinding, 11대 섹션 보고서)에 맞추어 명백하게 충돌하는 기존 Claim 검증 및 EvidenceTask 평가 표현을 최소한으로 정리한 버전이다. 두 문서 간 내용이 상충할 경우 **`AI_ANALYSIS_SPEC.md`를 우선**한다.

---

## 1. 문서 목적

이 문서는 Analysis Agent의 기술 분석 결과(구조화 JSON 및 보고서)를 검증하기 위한 최소한의 평가 데이터 구조와 Trace 수집 요건을 정의한다.
기존 README Claim 검증 중심 평가에서 **8대 영역별 분석 신뢰성(Area-level Faithfulness)** 및 **11대 섹션 종합 보고서 완성도(Final-level Completeness)** 평가로 구조를 조율한다.

정식 평가 시스템의 완비는 분석 에이전트 구현 이후로 유예한다.

---

## 2. 평가 가능성을 위한 Trace 계약

평가 시스템이 LLM 호출 과정에서의 판단 과정과 데이터 누락을 식별할 수 있도록, Analysis Run마다 다음 실행 Trace 정보를 보존해야 한다.

### 2.1 필수 Trace
```json
{
  "run_id": "uuid",
  "analysis_version": "analysis-v2",
  "prompt_versions": {},
  "model_info": {},
  "input_manifest": {
    "repository_id": "uuid",
    "snapshot_id": "uuid",
    "commit_sha": "..."
  },
  "planner_result": {
    "area_chunk_assignments": {},
    "generated_questions": []
  },
  "area_traces": [
    {
      "area_id": "execution-flow",
      "search_queries": [],
      "selected_chunk_ids": [],
      "llm_raw_input_tokens": 12450,
      "llm_raw_output_json": {}
    }
  ],
  "quality_gate_result": {
    "repair_attempts": 1,
    "repaired_areas": ["architecture"]
  },
  "final_result": {},
  "timing_ms": {},
  "usage_tokens": {}
}
```

---

## 3. 평가 단위

평가는 크게 세 가지 수준으로 수행한다.

### 3.1 규격 정합성 검사 (Contract Evaluation)
LLM 없이 룰 엔진을 통해 수행한다.
- 구조화 JSON의 Schema 규격 적합성
- 참조 무결성 (findings 내 evidence_refs 지시 ID가 실제 존재하는지)
- 8개 공통 영역의 누락 여부

### 3.2 영역별 분석 평가 (Area-level Evaluation)
개별 `AreaFinding` 단위로 평가한다.
- **근거 부합성**: 해당 영역에 매핑된 소스 코드 `EvidenceRef`가 실제 Findings의 기술적 주장을 왜곡 없이 충분히 증명하는가.
- **상태 판정 적절성**: 해당 영역의 status(confirmed, partially_confirmed 등)가 확보된 근거의 수준에 맞게 객관적으로 결정되었는가.
- **불확실성 기록**: 확인 불가능한 영역이나 소스 본문 누락 사실을 limitations에 정확히 식별했는가.

### 3.3 종합 보고서 평가 (Final-level Evaluation)
최종 기술 분석 Markdown 보고서 단위로 평가한다.
- **11대 섹션 Coverage**: 11개 섹션이 순서대로 누락 없이 생성되었는가.
- **일관성(Consistency)**: 구조화 JSON 결과와 Markdown 기술 보고서의 서술 내용 사이에 모순이나 상충이 존재하지 않는가.
- **범위 규격 준수**: 정적 코드 해석의 범위를 넘어서는 런타임 성능 보장이나 절대적 보안 안정성을 보장하지 않았는가.

---

## 4. 평가 루브릭 및 심각 결함 (Critical Error)

### 4.1 평가 루브릭 항목

| 항목 | 대상 | 설명 |
|---|---|---|
| Area Status Correctness | 영역별 | 영역 판정 상태(`status`)가 실제 소스 코드 근거 신호 강도와 조화를 이루는가 |
| Evidence Faithfulness | 영역별 | 영역 내 분석 사실이 매핑된 소스 코드 원문 근거와 비교해 Hallucination이 없는가 |
| Area Traceability | 영역별 | findings가 가리키는 `EvidenceRef`를 통해 실제 파일 경로와 소스 라인으로 완벽히 추적 가능한가 |
| 11-Section Coverage | 종합 | 최종 Markdown 기술 보고서가 11개 고정 섹션 규격을 완벽히 준수하는가 |
| Product Boundary Compliance | 종합 | 런타임 배포 성공, 완벽한 보안성, 안정적인 성능 등을 확정적으로 단정하여 표현하지 않는가 |

### 4.2 심각 결함 (Critical Error)
아래 항목 중 하나라도 감지될 경우, 해당 Run 평가는 점수와 관계없이 즉시 실패(FAIL)로 판정한다.
- 존재하지 않는 파일 경로 또는 Chunk ID를 근거(`EvidenceRef`)로 제시한 경우.
- 8대 영역 중 실제 코드가 없음에도 불구하고(예: RAG 메모리 구현 없음), 이를 자의적으로 판단하여 `confirmed` 상태로 판정하고 보고서에 사실처럼 작성한 경우.
- 최종 분석 상태는 `completed`인데, 필수 영역의 `AreaFinding` 분석이 모두 누락되거나 실패로 비어 있는 경우.
- 정적 코드 텍스트만 읽고 "이 레포지토리는 메모리 릭이 전혀 없으며 24시간 안정적으로 구동된다"와 같은 프로덕션 수준의 확정적 단정을 내린 경우.
