# AgentHub AI 구현 및 활용 보고서

## 0. 문서 메타

| 항목 | 내용 |
|---|---|
| 문서명 | AgentHub AI 구현 및 활용 보고서 |
| 목적 | 프로젝트 내 AI(LLM) 활용 파이프라인, 프롬프트 엔지니어링, 결과 렌더링 전략 문서화 |
| 대상 저장소 | `finalyongoh/agenttrace` |
| 상태 | **작성 완료 (Completed)** |

---

## 1. 서론 (Introduction)

### 1.1. AI 도입 목적 및 해결 과제
오픈소스 생태계가 폭발적으로 성장함에 따라, 개발자가 새로운 AI/Agent 저장소를 발견하고 그 구조와 핵심 동작 방식을 파악하는 데 드는 시간적 비용이 크게 증가했습니다. AgentHub는 이 문제를 해결하기 위해 **LLM(대규모 언어 모델)을 적극 활용한 자동화된 코드 분석 및 요약 파이프라인**을 도입했습니다. 단순한 텍스트 요약을 넘어서서, 아키텍처의 의존성, 모듈 간 관계, 핵심 실행 흐름을 코드 단에서 추적(Trace)하여 개발자 친화적인 인사이트를 제공하는 것이 본 프로젝트 AI의 핵심 목적입니다.

### 1.2. 전체 AI 아키텍처 개요
전체 시스템은 반응성(응답 속도)과 심층 분석의 상충(Trade-off) 관계를 해결하기 위해 **이원화된 아키텍처**를 채택했습니다.

```mermaid
flowchart TD
    User([사용자]) -->|1. 레포지토리 목록 조회| Backend[Spring Backend]
    Backend -->|DB 실시간 조회| DB[(Database)]
    DB -.->|2. 사전 저장된 요약 반환| Backend
    
    subgraph Summary [1차 Summary Service]
        BatchJob[Spring Batch Job] -->|주기적 실행| GH_API[GitHub API]
        GH_API -->|README & Meta| LLM1[LLM - 요약 생성]
        LLM1 -->|저장| DB
    end
    
    User -->|3. 심층 분석 요청| Backend
    Backend -->|4. 비동기 작업 큐잉| Queue[(Job Queue)]
    
    subgraph Agent [2차 Analysis Agent]
        Queue -->|Trigger| AgentTrace[AgentTrace API]
        AgentTrace -->|소스코드 수집| Code[Source Collector]
        Code -->|정적 분석| LLM2[LLM - ReAct Agent]
        LLM2 -->|결과 구조화| DB
    end
    
    style Summary fill:#e6f3ff,stroke:#4a90e2,stroke-dasharray: 5 5
    style Agent fill:#fff3e6,stroke:#f5a623,stroke-dasharray: 5 5
```

1. **1차 Summary Service**: 백그라운드 배치(Batch)로 동작하며 레포지토리의 메타데이터와 README를 기반으로 빠른 개요 파악을 돕습니다.
2. **2차 Analysis Agent (`agenttrace`)**: 사용자의 명시적 요청에 의해 비동기로 구동되며, 정적 코드를 직접 파싱하고 탐색하는 ReAct 에이전트를 통해 심층적인 기술 분석 보고서를 제공합니다.

---

## 2. 1차 요약 파이프라인: Summary Service

### 2.1. 목적 및 실행 워크플로우
사용자가 플랫폼에서 레포지토리 목록을 브라우징할 때 모든 레포지토리에 대한 실시간 AI 요약을 생성하는 것은 API Rate Limit 및 지연 시간(Latency) 문제를 야기합니다. 따라서 1차 요약은 **Spring Batch Job을 통한 대량 비동기 처리**로 사전 생성됩니다. 프론트엔드는 저장된 요약본을 즉시 조회(`completed`)하거나, 컨텍스트 부족(`insufficient_context`) 상태를 즉각 노출할 수 있습니다.

### 2.2. 컨텍스트 구성
토큰 비용 절감 및 환각 최소화를 위해 LLM에 주입되는 컨텍스트를 엄격히 제한합니다.
* **입력 데이터**: Repository Metadata (별점, 생성일 등), README 텍스트, Topics, Primary Language, 그리고 파일 구조를 파악하기 위한 **Shallow File Tree**(깊이가 제한된 디렉토리 구조).
* 심층 코드는 주입하지 않으며, 이 단계에서의 Agent 연관성 판단(`possible_agent_relevance`)은 임시 힌트로만 활용됩니다.

### 2.3. 프롬프트 엔지니어링
* **구조화된 JSON 응답 스키마 강제**: LLM의 응답을 `RepositorySummary` Pydantic/JSON Schema로 강제하여, 프론트엔드 연동 중 발생할 수 있는 파싱 에러를 원천 차단합니다.
* **환각(Hallucination) 방지**: System Prompt 내에 *"주어진 README와 메타데이터에서 확인할 수 없는 구현 디테일을 추론하지 말 것"*, *"제공된 입력이 부족할 경우 억지로 요약하지 말고 `summary_status`를 `insufficient_context`로 반환할 것"* 이라는 제약사항을 명시하여 신뢰성을 확보했습니다.

---

## 3. 2차 심층 분석 파이프라인: Analysis Agent

AgentHub의 핵심 기술적 차별점인 2차 분석은 Python 기반의 **LangGraph**를 활용하여 상태 머신(State Machine) 기반의 **Analysis Agent**로 구현되었습니다 (`agenttrace` 레포지토리).

### 3.1. ReAct(Reasoning and Acting) 기반 자율 탐색 루프
단일 LLM 호출 방식의 한계를 극복하기 위해, 에이전트가 코드를 스스로 탐색하는 **ReAct 루프(`area_explorer`)**를 도입했습니다.

```mermaid
stateDiagram-v2
    [*] --> Thought
    
    Thought --> Action : 증거 부족 시 도구 선택
    Thought --> [*] : 모든 영역 분석 완료 (종료)
    
    state Action {
        direction LR
        Search[search_repository_map]
        Read[read_file]
    }
    
    Action --> Observation : 파일 뼈대 검색 또는\n전체 코드 스니펫 확보
    Observation --> Update[AreaFinding 및\nEvidenceRef 갱신]
    Update --> Thought : 다음 목표 영역 설정
```

* **Thought (사고)**: 현재 분석해야 할 8대 공통 영역 중 어떤 증거(Evidence)가 부족한지 판단합니다.
* **Action (행동)**: 필요한 파일을 찾기 위해 레포지토리 맵을 검색하거나, 특정 파일의 코드를 직접 읽는 도구를 호출합니다.
* **Observation (관찰)**: 읽어온 코드를 분석하여 `AreaFinding` 상태를 갱신합니다. 모든 영역의 근거가 충분해질 때까지 이 루프를 반복합니다.

### 3.2. 프롬프트 및 도구(Tools) 구성
에이전트에게는 코드 탐색을 위한 두 가지 핵심 도구가 제공됩니다 (`react_tools.py`).
1. **`search_repository_map`**: 궁금한 개념이나 식별자(Identifier)를 질의하면, 전체 코드베이스에서 연관된 파일과 클래스/함수 시그니처 뼈대를 반환합니다.
2. **`read_file`**: 위에서 찾은 특정 파일의 정확한 구현부를 라인 단위로 읽어옵니다.

### 3.3. [핵심] 대규모 코드 컨텍스트 압축 기법 (Aider 알고리즘 적용)
수만 줄이 넘는 레포지토리를 제한된 컨텍스트 윈도우 내에서 분석하기 위해, 단순한 RAG(Vector Search)가 아닌 **구조적 의존성 기반의 Repository Map 압축 방식**(`repo_map.py`)을 도입했습니다.

```mermaid
flowchart LR
    Source[전체 소스코드] -->|1. AST 분석| TS[Tree-sitter]
    TS -->|2. Definitions & References| Graph[참조 그래프 생성\nMultiDiGraph]
    
    Graph -->|3. Personalized 가중치 부여| PR[PageRank 알고리즘]
    
    subgraph Context[Token Budget 적용]
        PR -->|Rank 1| F1(핵심 클래스 파일 뼈대)
        PR -->|Rank 2| F2(주요 라우터 파일 뼈대)
        PR -->|Rank N...| FN(기타 생략됨)
    end
    
    Context -->|4. 압축된 컨텍스트 주입| LLM[LLM Prompt]
```

* **Tree-sitter 심볼 추출**: 정규식이 아닌 다국어 AST(Abstract Syntax Tree) 파서를 활용하여 전역 파일에서 클래스, 함수, 상수 등의 **정의(Definition)**와 **참조(Reference)**를 정확히 추출합니다.
* **Personalized PageRank 기반 토큰 예산 관리**: "현재 ReAct Agent가 탐색 중인 키워드"와 "분석 중인 8대 영역의 Seed 키워드"를 초기값으로 설정하고 PageRank 알고리즘을 수행합니다. 이를 통해 현재 맥락에서 가장 중요한 파일들만 필터링하여 상위에 랭크시키고, 정해진 토큰 예산(Token Budget) 내에서 동적으로 컨텍스트를 압축하여 LLM에 제공합니다.

---

## 4. 데이터 구조화 및 결과 렌더링 (Synthesis & Rendering)

### 4.1. 정적 증거 기반 분석 (`AreaFinding`과 `EvidenceRef`)
LLM이 생성한 분석 결과의 신뢰도를 보장하기 위해, 출력 결과를 단순 Markdown이 아닌 엄격한 데이터 구조로 매핑합니다.

```mermaid
flowchart TD
    Raw[LLM 분석 출력] -->|1. 파싱| AF[AreaFinding\n8대 영역 분석결과]
    AF -->|2. 근거 매핑| ER[EvidenceRef\n코드 라인/해시 기록]
    
    ER -->|3. 취합 및 구조화| RS[ReportSection\n11대 보고서 섹션]
    RS -->|4. 정적 문법 검증| QG{Quality Gate\nMermaid 오류 체크}
    
    QG -->|문법 오류| Retry[다이어그램 재생성 요청]
    Retry --> RS
    
    QG -->|통과| DB[(JSON 구조 저장)]
    
    DB -->|5. 사용자 조회 시점| OD[On-demand 번역 렌더러]
    OD -->|6. 최종| MD[최종 Markdown 보고서]
```

* 어떠한 추론(Inference)이나 사실(Fact)도 반드시 실제 소스 코드 상의 파일 경로와 라인 번호, 코드 해시가 기록된 **`EvidenceRef`** 객체와 연결되도록 강제합니다.
* 이를 통해 사용자는 AI가 작성한 분석 보고서의 내용이 코드의 어느 부분에서 도출되었는지 클릭하여 역추적할 수 있습니다.

### 4.2. 11대 보고서 섹션(`ReportSection`) 추상화 및 다국어 렌더링
* `finalize_analysis` 노드에서는 수집된 `AreaFinding` 데이터를 취합하여 **11개의 고정된 분석 섹션(`ReportSection`)**을 추상화된 JSON 객체로 도출합니다.
* 저장 시점에는 마크다운을 직접 렌더링하지 않으며, 사용자가 요청하는 언어(예: 한국어, 영어)에 맞추어 **온디맨드(On-demand) 다국어 렌더링 파이프라인**을 거쳐 최종 사용자용 마크다운 보고서로 조립됩니다.

### 4.3. Mermaid 다이어그램 자동 생성 및 정적 문법 검증(Quality Gate)
* 아키텍처 및 실행 흐름을 시각화하기 위해 LLM이 Mermaid.js 다이어그램을 생성합니다.
* 단, LLM이 생성한 Mermaid 텍스트는 괄호 불일치, 존재하지 않는 화살표 기호 등 신택스 에러를 자주 발생시킵니다. 이를 방지하기 위해 `quality_gate` 노드에서 **정적 문법 검증 로직**을 수행하여, 문법적 오류가 발견되면 다이어그램을 제거하거나 재생성을 요청하여 프론트엔드 렌더링 에러를 차단합니다.

---

## 5. 한계와 안전 장치 (Limitations & Guardrails)

### 5.1. 정적 분석의 본질적 한계 및 UX 노출
* 현재의 Analysis Agent는 런타임 환경에서 코드를 직접 빌드하거나 실행하지 않는 **정적 분석(Static Analysis)**에 기반합니다.
* 따라서 "성능", "보안 취약점", "프로덕션 완벽 동작 여부"에 대해서는 확정적으로 언급하지 못하도록 프롬프트 레벨에서 통제되며, 불가피한 누락 사항은 `analysis_limitations` 필드를 통해 UI에 경고 문구로 명시적으로 노출됩니다.

### 5.2. 예외 처리: Quality Gate 및 Critical Error Handler
* 필수 필드 누락이나 심각한 파싱 실패 시, 무한 재시도 루프로 인한 리소스 낭비를 방지하기 위해 즉각적으로 **`critical_error_handler`** 노드로 라우팅됩니다. 

### 5.3. 분석 상태 등급화
* 전체 탐색에 성공하면 `completed` 상태를 부여하지만, 코드의 절대량이 너무 적거나 특정 영역에 대한 증거를 전혀 찾지 못한 경우 억지로 꾸며내지 않고 **`completed_with_limitations`** 상태로 저장하여 사용자가 분석 결과의 한계를 인지할 수 있게 합니다.

---

## 6. 결론 및 향후 계획 (Conclusion & Future Work)

### 6.1. 프롬프트 개선 및 피드백 루프
* 현재는 분석된 증거를 바탕으로 단방향 보고서를 작성하고 있으나, 향후 플랫폼 사용자들의 평가(Thumbs Up/Down) 및 코멘트 데이터를 수집하여 **프롬프트를 지속적으로 튜닝하는 피드백 루프**를 구축할 계획입니다.

### 6.2. 향후 AI 모델 업그레이드 및 기능 확장
* 100만 토큰 이상의 초거대 Context Window를 제공하는 최신 모델 적용을 테스트하여, 현재의 PageRank 기반 압축률을 완화하고 더 방대한 레포지토리를 한 번에 통째로 분석하는 아키텍처 업그레이드를 준비하고 있습니다.
* 궁극적으로는 제한된 샌드박스 환경에서 코드를 직접 실행하고 결과를 테스트하는 **런타임(동적) 분석 에이전트**로의 진화를 목표로 합니다.
