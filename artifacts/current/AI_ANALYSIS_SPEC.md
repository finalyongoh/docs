# AgentHub AI 요약 및 분석 스펙

## 0. 문서 메타

| 항목 | 내용 |
|---|---|
| 문서명 | AgentHub AI 요약 및 분석 스펙 |
| 경로 | `artifacts/current/AI_ANALYSIS_SPEC.md` |
| 상태 | 목표 설계 |
| 기준 문서 | `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `시스템설계서.md` |
| 작성 원칙 | 기존 요약(Summary)과 분석(Analysis)의 책임 경계를 정립하고, 폐기된 Claim 검증 중심 설계를 탈피하여 개발자용 Repository 기술 분석에 적합한 목표 설계를 작성한다. |

---

## 1. 문서 목적

본 문서는 AgentHub의 **1차 Summary Service**와 **2차 Analysis Agent**가 어떤 입력을 받아 어떤 구조화 결과를 생성하고, 어떤 상태와 한계를 명시해야 하는지 정의하기 위한 AI 분석 스펙 문서이다.

본 개편 문서의 핵심 목적은 다음과 같다.
1. **Repository 기술 분석 중심 설계**: 기존 README Claim 검증 중심 파이프라인에서 탈피하여, 개발자가 Agent 관련 GitHub Repository의 실제 코드 구조, 동작 방식, 설계 패턴을 이해하고 학습 및 재사용할 수 있도록 돕는 기술 분석 보고서 생성 구조로 재정의한다.
2. **Summary와 Analysis의 책임 분리**:
   - **1차 Summary Service**: README와 메타데이터 중심의 개요 요약 및 임시 연관성 힌트 제공. 배치/Job/Worker에 의해 비동기로 사전 생성 및 갱신된다.
   - **2차 Analysis Agent**: 정적 소스 코드 분석을 통한 8개 공통 영역 분석 및 11개 섹션 사용자 보고서 생성. 사용자 요청에 의해 비동기로 실행된다.
3. **구조화 결과와 Markdown 렌더러 분리**: 분석 핵심 데이터를 구조화된 JSON(`AreaFinding`, `EvidenceRef`, `ReportSection` 등)으로 관리하고, Markdown 보고서는 이 구조화 결과를 기반으로 Renderer를 통해 번역 및 생성한다.

---

## 2. 전체 AI 분석 구조

### 2.1 전체 실행 흐름

Analysis Agent는 사용자가 상세 화면에서 분석을 요청할 때 비동기로 실행된다. Spring Backend는 분석 요청을 접수하고 데이터베이스에 실행 상태(Analysis Job)를 생성한 뒤, AgentTrace 분석 API를 비동기로 호출한다.

분석 흐름은 다음 단계로 구성된다:

```text
사용자 Analysis 요청
→ 기존 완료 결과 또는 실행 중 작업 확인 (재사용 / 중복 작업 연결)
→ Analysis 작업 접수 및 Job 생성 (초기 상태: queued)
→ Snapshot 및 commit_sha 확인
→ Repository 콘텐츠 수집 (collect_inputs)
→ 사용자 입력/언급 식별자 추출 (extract_mentions)
→ 파일 카탈로그 생성 (build_file_catalog)
→ Tree-sitter 기반 Repository Map 및 PageRank 인덱스 구축 (build_repo_map)
→ 분석 가능 여부 사전 확인 (analysis_precheck)
→ 단일 ReAct Agent 기반 8개 영역 능동 탐색 및 AreaFinding 생성 (area_explorer)
→ 위험 신호 탐지 및 후속 질문 생성 (risk_and_followup)
→ 11대 섹션 구조화 ReportSection 리스트 생성 및 종합 (finalize_analysis)
→ Quality Gate 검증 (quality_gate)
→ DB 저장 및 Spring Backend에 작업 완료 알림 (persist_analysis)
```

```mermaid
flowchart TD
    User[사용자 분석 요청] --> Backend[Spring Backend]
    Backend --> |기존 결과 확인 및 재사용 분기| CheckCache{완료 결과 존재?}
    CheckCache --> |예| ReturnResult[기존 결과 즉시 반환]
    CheckCache --> |아니오| CheckRunning{동일 작업 실행 중?}
    
    CheckRunning --> |예| ConnectJob[기존 실행 작업에 연결 및 Job ID 반환]
    ConnectJob --> Polling[Spring Backend가 상태 Polling 조회]
    
    CheckRunning --> |아니오| CreateJob[Analysis Job 생성 status=queued]
    CreateJob --> TriggerAPI[AgentTrace Analysis API 호출]
    
    TriggerAPI --> CollectInputs[Repository 콘텐츠 수집: collect_inputs]
    CollectInputs --> ExtractMentions[멘션 식별자 추출: extract_mentions]
    ExtractMentions --> BuildCatalog[파일 카탈로그 생성: build_file_catalog]
    BuildCatalog --> BuildRepoMap[Tree-sitter Repo Map 구축: build_repo_map]
    BuildRepoMap --> Precheck[사전 확인: analysis_precheck]
    
    Precheck --> AreaExplorer[단일 ReAct Agent 8개 영역 탐색: area_explorer]
    AreaExplorer --> RiskFollowup[위험/후속 탐지: risk_and_followup]
    RiskFollowup --> Finalize[최종 결과/ReportSection 종합: finalize_analysis]
    Finalize --> QualityGate{Quality Gate 검증}
    
    QualityGate --> |Critical Error| ErrorHandler[에러 처리: critical_error_handler]
    QualityGate --> |검증 통과| Persist[저장 및 알림: persist_analysis]
    
    Persist --> Complete[Job 상태 완료 completed/completed_with_limitations]
    ErrorHandler --> Fail[Job 상태 실패 failed]
    
    Polling --> |상태 조회| DB[(Database)]
    Persist --> DB
    Complete --> DB
    Fail --> DB
```

### 2.2 책임 경계

| 구분 | 1차 Summary Service | 2차 Analysis Agent |
|---|---|---|
| **목적** | 레포지토리 개요와 목적을 빠르게 이해할 수 있는 요약 생성 | 정적 파일/디렉토리/설정 신호 분석을 통한 기술 분석 보고서 생성 및 설계 재사용 가이드 제공 |
| **실행 방식** | `RepositoryBatchJob`에 의해 비동기(배치)로 사전 생성 및 저장. 사용자 조회 API는 즉시 반환 | 사용자 분석 요청 시 `AgentTrace Analysis API`를 통해 비동기로 실행 및 Polling 조회 |
| **주요 입력** | metadata, README, topics, primary language, shallow file tree | Snapshot(commit_sha 고정), Source Collector에 의해 수집된 파일 콘텐츠, 설정 파일(package.json, pyproject.toml 등), 1차 요약 결과(배경 참고용) |
| **주요 출력** | `repository_summaries` | 공통 분석 결과(구조화 JSON `AreaFinding`, `EvidenceRef`, `ReportSection`), `analysis_reports`(언어별 Markdown 보고서) |
| **사용자 가치** | “이 레포가 대략 어떤 프로젝트인가” 신속 파악 | “이 레포의 아키텍처와 코드가 실제로 어떻게 동작하고, 내 프로젝트에 어떻게 적용할 수 있는가” 상세 이해 |
| **분석 한계** | 코드 본문을 정밀 분석하지 않음 | 정적 분석 기반의 추론과 보고서 생성으로 제한 (런타임 동작 보장 안 함) |

---

## 3. 1차 Summary Service 책임

### 3.1 목적

Summary Service의 목적은 사용자가 레포지토리 상세 화면에 진입했을 때 **README와 메타데이터 중심 요약**을 생성하는 것이다.
`possible_agent_relevance`는 최종 Agent 유형 분류가 아니라, README와 metadata만을 기준으로 한 **임시 연관성 힌트**이다.

### 3.2 실행 시점 및 생성 방식

- **실행 위치**: `RepositoryBatchJob - Summary Step` (배치/Job/Worker)
- **실행 방식**: 비동기 배치 생성. 사용자 조회 API는 저장된 최신 Summary를 반환하며 요청 시 실시간 생성하지 않는다.
- **갱신 기준**: 최신 snapshot 기준으로 요약 생성

### 3.3 입력 데이터

- repository metadata (필수)
- README text (조건부 필수)
- topics (선택)
- primary language (선택)
- shallow file tree (선택)

### 3.4 출력 데이터

- `summary_status` (`completed`, `insufficient_context`, `failed`)
- `one_line_summary` (한국어 단일 문자열)
- `readme_summary` (한국어 단일 문자열)
- `project_purpose` (한국어 단일 문자열)
- `target_users` (문자열 배열)
- `possible_agent_relevance` (`level`, `reason` 객체)
- `followup_hints` (확인할 파일, 디렉토리, 질문 등)
- `summary_limitations` (요약 한계 구조화 객체)
- `generated_at` (생성 시각)
- `error_message` (실패 원인)

---

## 4. 1차 Summary JSON Schema 초안

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/repository-summary.schema.json",
  "title": "RepositorySummary",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "summary_status",
    "one_line_summary",
    "readme_summary",
    "project_purpose",
    "target_users",
    "possible_agent_relevance",
    "followup_hints",
    "summary_limitations",
    "generated_at",
    "error_message"
  ],
  "properties": {
    "summary_status": {
      "type": "string",
      "enum": ["completed", "insufficient_context", "failed"]
    },
    "one_line_summary": {
      "type": ["string", "null"]
    },
    "readme_summary": {
      "type": ["string", "null"]
    },
    "project_purpose": {
      "type": ["string", "null"]
    },
    "target_users": {
      "anyOf": [
        { "type": "array", "items": { "type": "string" }, "maxItems": 8 },
        { "type": "null" }
      ]
    },
    "possible_agent_relevance": {
      "type": "object",
      "required": ["level", "reason"],
      "properties": {
        "level": { "type": "string", "enum": ["high", "medium", "low", "unknown"] },
        "reason": { "type": "string" }
      }
    },
    "followup_hints": {
      "anyOf": [
        {
          "type": "object",
          "required": ["files", "directories", "questions", "keywords"],
          "properties": {
            "files": { "type": "array", "items": { "type": "string" }, "maxItems": 10 },
            "directories": { "type": "array", "items": { "type": "string" }, "maxItems": 10 },
            "questions": { "type": "array", "items": { "type": "string" }, "maxItems": 10 },
            "keywords": { "type": "array", "items": { "type": "string" }, "maxItems": 10 }
          }
        },
        { "type": "null" }
      ]
    },
    "summary_limitations": {
      "anyOf": [
        {
          "type": "object",
          "required": ["missing_inputs", "truncated_inputs", "notes"],
          "properties": {
            "missing_inputs": { "type": "array", "items": { "type": "string" } },
            "truncated_inputs": { "type": "array", "items": { "type": "string" } },
            "notes": { "type": "array", "items": { "type": "string" } }
          }
        },
        { "type": "null" }
      ]
    },
    "generated_at": {
      "type": "string",
      "format": "date-time"
    },
    "error_message": {
      "type": ["string", "null"]
    }
  }
}
```

---

## 5. 1차 Summary Prompt 초안

### 5.1 System Prompt 초안
```text
You are AgentHub Summary Service.
Your task is to summarize a GitHub repository using only the provided repository metadata, README text, topics, primary language, shallow file tree, and activity metadata.
You must produce structured JSON that matches the RepositorySummary schema.
Rules:
- Do not use external knowledge.
- Do not infer implementation details that are not visible from README, metadata, topics, or shallow file tree.
- Treat possible_agent_relevance as a temporary relevance hint, not a final Agent Engineering classification.
- The shallow file tree may be used for follow-up hints, but not as definitive implementation evidence.
- If README or key inputs are missing, set summary_status to insufficient_context and explain the limitation.
- If you cannot produce valid JSON, return failed with an error_message.
- Avoid overclaiming. Use cautious wording.
- Return JSON only. Do not include Markdown outside JSON.
```

### 5.2 User Prompt Template 초안
```text
Repository metadata:
{{repository_metadata_json}}

README text:
{{readme_text}}

Topics:
{{topics_json}}

Primary language:
{{primary_language}}

Shallow file tree:
{{shallow_file_tree_json}}

Activity metadata:
{{activity_metadata_json}}

Generate a RepositorySummary JSON object.
```

---

## 6. 2차 Analysis Agent 책임

### 6.1 목적 및 가치

Analysis Agent의 핵심 목적은 **개발자가 Agent 관련 GitHub Repository의 실제 코드 구조와 동작 방식을 깊이 이해하고, 자신의 프로젝트에 응용하거나 학습할 수 있도록 돕는 기술 분석 보고서를 생성하는 것**이다.

README의 Claim 검증(주장과 구현의 일치 여부)은 Analysis Agent의 중심 목적이 아니며, **문서와 코드의 불일치 탐지, 분석 결과의 근거 추적, 잘못된 해석 방지, 주의사항 표시를 위한 보조 수단**으로 축소하여 운용한다.

Analysis Agent는 보고서를 통해 다음 질문에 명확히 답해야 한다.
- 이 프로젝트가 해결하려는 핵심 문제는 무엇인가?
- 프로젝트가 제공하는 실제 기능과 동작 예시는 무엇인가?
- 실제 코드는 어떤 컴포넌트로 구성되고, 어떻게 실행 흐름이 흐르는가? (Mermaid 아키텍처 다이어그램 포함)
- 어떤 Agent·LLM 기술과 설계 패턴(예: ReAct, RAG, Router, Graph 등)이 적용되었는가?
- 학습이나 코드 분석을 위해 어떤 파일과 문서를 먼저 읽어야 하는가?
- 다른 프로젝트에 재사용하거나 참고할 수 있는 아키텍처 설계와 구현은 무엇인가?
- 정적 분석만으로 확인할 수 없거나 불확실한 한계는 무엇인가?

### 6.2 분석 범위와 정적 분석의 한계

Analysis Agent는 **정적 소스 코드 및 설정 분석 에이전트**이다. 런타임 환경을 검증하지 않으므로 다음 사항을 보장하거나 확정적으로 설명해서는 안 된다.
- 코드가 런타임에 실제로 오류 없이 정상 동작하는가
- 실제 서비스에서의 성능 및 지연 시간(Latency)
- 보안 취약점 여부 및 운영 안정성
- 프로덕션 적합성 및 실제 배포 환경에서의 정상 작동

따라서 정적 코드, 설정, 의존성, 예제, 테스트 코드를 통해 직접 확인된 사실만을 기술하며, 추론이나 불확실한 부분은 독자에게 명확히 밝히고 분석 상태를 다음 4가지로 구분하여 명시한다.
- `확인됨 (Confirmed)`: 소스 코드 및 설정 파일에 명확한 구현 근거가 존재함.
- `부분 확인 (Partially Confirmed)`: 단서(설정, 파일명 등)는 존재하나 구체적인 구현 코드가 없거나 부족함.
- `확인 불가 (Unconfirmed)`: 관련 선언이나 코드를 전혀 탐색하지 못함.
- `해당 없음 (Not Applicable)`: 해당 영역의 개념이나 기술 스택 자체가 프로젝트 범위가 아님.

### 6.3 입력 수집 및 Snapshot 기준

분석은 최신 master/main 브랜치를 임의로 대상으로 하지 않고, Spring Backend가 지정한 Repository 식별자와 정확한 **`commit_sha`**를 기준으로 Snapshot 콘텐츠를 수집한다.
- **Spring Backend 전달 정보**: `repository_id`, `snapshot_id`, `repository_url`, `commit_sha`
- **콘텐츠 확보**: 지정된 `commit_sha`를 기준으로 특정 도구에 종속되지 않는 `Repository Source Collector`를 통해 레포지토리 소스 코드를 획득한다. (필요 시 내부 Adapter 후보로 Gitingest 등을 활용 가능)
- **데이터 보관 정책**: 수집한 전체 코드 아카이브 원본(예: Zip/Tar 파일 등)은 수집 및 분석 완료 후 즉각 파기하여 장기 보관하지 않는다. 단, 의미 단위로 분할된 개별 **`source_chunks` 테이블의 텍스트 본문(content)** 및 embedding 벡터 데이터는 향후 하이브리드 검색 후보 조회 및 증거 코드 뷰어 제공을 위해 데이터베이스에 영속적으로 보관한다.

### 6.4 파일 분류 프로세스 및 Planner의 역할

### 6.4 파일 카탈로그 생성 (`build_file_catalog`)

초기 Planner가 파일을 영역별로 분류하던 방식에서 탈피하여, 수집된 SourceFile 목록을 순회하며 메타데이터 중심의 **파일 카탈로그(File Catalog)**를 구축한다.
- 불필요한 바이너리 파일이나 분석 제외 파일을 필터링한다.
- 각 파일의 언어, 경로, 크기 등을 추출하여 이후 Tree-sitter 구문 분석 및 Repository Map 생성(`build_repo_map`)의 입력으로 제공한다.

### 6.5 Repository Map 기반 컨텍스트 압축 알고리즘 (Aider 방식 적용)

기존의 단순 의미 단위 텍스트 쪼개기(Semantic Chunking) 및 Vector DB 인덱싱 구조를 제거하고, Aider의 **Repository Map 알고리즘**을 도입하여 파일 간 구조적 의존성을 LLM에 압축 제공한다.

#### 6.5.1 Tree-sitter 기반 범용 심볼 추출
- 정규식이나 단순 AST 대신 언어별 `tags.scm` (Tree-sitter 쿼리)를 사용하여 전역 파일에서 클래스, 함수, 상수 등의 **정의(Definition)**와 **참조(Reference)** 식별자를 추출한다.
- 추출된 심볼과 참조 위치를 바탕으로 딕셔너리 기반의 태그 캐싱(`.aider.tags.cache.vN`)을 수행하여 변경된 파일만 재파싱하는 고속 갱신을 지원한다.

#### 6.5.2 파일 간 참조 그래프 (MultiDiGraph) 생성
- "참조하는 파일 → 정의하는 파일" 방향의 다중 방향 그래프(MultiDiGraph)를 생성한다.
- 참조 횟수, 식별자 명명 규칙(카멜/파스칼/스네이크 케이스 및 길이), 현재 작업 파일(Chat files) 내 참조 여부 등을 기준으로 Edge 가중치를 산정하여 노이즈를 줄인다.

#### 6.5.3 Personalized PageRank를 통한 중요도 산정
- 전체 코드가 아닌 **"현재 분석 대상 파일"** 및 **"ReAct Agent가 탐색 중인 식별자"**를 초기값(Personalization)으로 설정하고 PageRank 알고리즘을 돌린다.
- 결과적으로 현재 맥락에서 가장 많이 의존하고 있거나 핵심 구조를 이루는 파일/심볼이 높은 점수를 받아 상위에 랭크된다.

### 6.6 공통 분석 영역 (8대 영역)

모든 Repository 분석 시 다음 8가지 공통 분석 영역을 반드시 확인하고 보고서 작성의 기초 데이터로 활용한다.
1. **프로젝트 목적과 주요 기능**: 해결하려는 문제와 핵심 기능 목록.
2. **진입점과 핵심 실행 흐름**: 프로그램 시작점, API Endpoint, 실행 프로세스.
3. **아키텍처와 모듈 관계**: 주요 컴포넌트 간 구조적 관계와 의존 관계.
4. **Agent·LLM 핵심 로직**: 프롬프트 관리, LLM 호출 계층, Agent 제어 루프.
5. **Tool·외부 서비스 연동**: 외부 API, 커스텀 Tool 정의 및 등록 메커니즘.
6. **상태·메모리·데이터 저장**: 대화 히스토리 관리, RAG 벡터 스토어, DB 영속화.
7. **설정·실행·배포 방법**: 의존성 명세(pip, npm 등), 환경 설정, 배포 설정.
8. **예제·테스트·확장 지점**: 동작을 확인할 수 있는 예제 파일, 단위 테스트, 커스텀 확장 예시.

### 6.7 영역별 공통 분석 질문

각 분석 영역은 최소한 다음 고정 공통 질문에 대해 상세히 분석해야 한다.
- 이 영역은 어떤 역할을 하는가
- 주요 컴포넌트는 무엇인가
- 입력과 출력은 무엇인가
- 어떤 순서로 동작하는가
- 다른 영역과 어떻게 연결되는가
- 학습하거나 재사용할 수 있는 설계는 무엇인가
- 확인하지 못한 부분은 무엇인가

### 6.8 분석 실행 흐름: ReAct 기반 반복 탐색 (Iterative Tool-use)

기존의 1회성 필터링 및 단일 Batch LLM 호출 방식을 탈피하고, Analysis Agent가 스스로 Repository Map을 도구(Tool)로 사용하여 정답을 찾을 때까지 능동적으로 탐색하는 **ReAct(Reasoning and Acting) 패턴**을 도입한다.

#### 6.8.1 Agent의 도구(Tool) 및 Action
- Agent는 다음과 같은 도구를 활용하여 코드를 탐색한다.
  - `search_repository_map(query, mentioned_identifiers)`: 현재 궁금한 개념이나 식별자를 주입하여 Personalized PageRank가 적용된 Repository Map 뼈대를 반환받는다.
  - `read_file(filepath, line_start, line_end)`: Repository Map을 통해 알아낸 중요 파일의 전체 또는 일부 구현부를 직접 읽는다.

#### 6.8.2 반복 탐색 (ReAct) 루프
1. **Thought (판단)**: 8대 공통 영역 중 어떤 영역의 증거가 부족한지 판단한다.
2. **Action (행동)**: `search_repository_map` 도구로 관련 심볼/파일 위치를 찾거나, `read_file` 도구로 코드를 읽어 구체적인 증거를 확보한다.
3. **Observation (관찰)**: 도구 결과를 바탕으로 충분한 증거(EvidenceRef)가 수집되었는지 확인한다.
4. 모든 영역에 대한 분석 근거가 충분해질 때까지 위 과정을 반복(Loop)한다.

### 6.9 입력 컨텍스트 및 토큰 예산 관리

Agent가 `search_repository_map` 도구를 호출할 때 반환되는 결과는 전체 텍스트가 아닌 토큰 예산에 맞게 압축된 구조적 코드이다.

- **집중 분석 파일 (Chat files)**: Agent가 `read_file` 등을 통해 명시적으로 컨텍스트에 추가한 파일은 전체 내용이 LLM에 주입된다.
- **나머지 파일 (Other files) 및 뼈대 렌더링**: PageRank 상위 결과에 따라 본문(구현부)을 생략하고 클래스/함수 시그니처 뼈대만 렌더링하여 반환한다.
- **토큰 예산(Token Budget) 제약**: LLM의 전체 Context Window 한도 내에서 Repository Map에 할당된 예산(예: 4,096 ~ 8,192 토큰)을 초과하지 않도록, 상위 노드부터 순차적으로 채우는 이진 탐색 로직으로 분량을 자동 조절한다.

### 6.10 비동기 실행 및 병합(Consolidation) 폐지
ReAct 패턴 도입에 따라 기존 3대 묶음 병렬 실행 후 Orchestrator가 병합하는 방식은 폐지된다.
대신 단일 `area_explorer` 노드가 ReAct Agent를 통해 스스로 8대 영역의 Json Schema(`AreaFinding`)를 직접 탐색하며 상태를 갱신한다.

### 6.11 AreaFinding과 EvidenceRef 규격

#### 6.11.1 `AreaFinding` (영역별 구조화 결과)
각 분석 영역은 다음 규격을 충족하는 구조화 JSON을 생성한다.
```json
{
  "area_id": "execution-flow",
  "area_name": "진입점과 핵심 실행 흐름",
  "status": "confirmed", 
  "summary": "FastAPI 엔드포인트를 통해 메시지를 수신하고 LangGraph 기반 워크플로우를 실행한다.",
  "findings": [
    {
      "content": "/api/v1/chat 엔드포인트에서 클라이언트 요청을 접수한다.",
      "type": "fact",
      "evidence_refs": ["ref-exec-01"]
    },
    {
      "content": "Graph 호출 시 사용자의 이전 대화 세션을 상태 메모리에서 복구하여 컨텍스트를 유지하는 것으로 추론된다.",
      "type": "inference",
      "evidence_refs": ["ref-exec-02", "ref-state-01"]
    }
  ],
  "limitations": [
    "비동기 스트리밍 응답을 위한 미들웨어 설정 코드는 확인하지 못함"
  ],
  "unresolved_questions": [
    "웹소켓 프로토콜을 사용한 실시간 통신 기능의 구현 여부"
  ]
}
```

*※ findings 내 Finding 객체의 `type`은 반드시 `fact`(직접 확인된 사실) 또는 `inference`(합리적 추론) 중 하나여야 한다.*

#### 6.11.2 `EvidenceRef` (근거 참조 규격)
코드나 설정 파일의 정적 증거를 식별하기 위해 다음 10개 필드로 구성된 구조를 명세하며, 모든 연계 문서와 스키마는 이 필드 계약을 완전히 동기화하여 준수한다. README나 문서 파일은 '보조 근거'로만 취급하며, 실제 구현 사실은 코드/설정/의존성 파일 내에 구체적 근거가 매핑되어야 한다.
```json
{
  "id": "ref-exec-01",
  "source_type": "code",
  "path": "src/agenttrace/api/analysis.py",
  "symbol": "trigger_analysis",
  "description": "FastAPI 백그라운드 태스크를 트리거하는 컨트롤러 진입점",
  "chunk_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "line_start": 12,
  "line_end": 28,
  "content_excerpt": "@router.post(\"\", status_code=status.HTTP_202_ACCEPTED)\nasync def trigger_analysis(...):",
  "content_hash": "sha256:d8a2..."
}
```
*※ 추론(inference) 결과도 반드시 어떤 소스 코드 근거에서 도출되었는지 `EvidenceRef`를 연결한다.*

### 6.12 Quality Gate와 Critical Error Handler

AreaFinding 간의 모순, 근거 누락, 혹은 JSON 구조 오류가 발생할 경우, 기존의 Targeted Repair(재탐색 루프) 메커니즘을 과감히 제거하여 복잡도를 낮추고 안정적인 단방향 흐름을 지향한다.

```text
[Quality Gate 검증 및 에러 핸들링 흐름]
1. `finalize_analysis`에서 도출된 `ReportSection`과 분석 결과(`AnalysisResult`)의 무결성을 `quality_gate` 노드에서 검증한다.
2. 경고(Warning) 수준의 품질 이슈는 `quality_warnings`에 기록하고 그대로 진행한다.
3. 치명적 오류(Critical Error) 발생 시 (예: 필수 필드 누락, 파싱 불가) 재시도 루프 없이 즉각 `critical_error_handler`로 라우팅한다.
4. **전체 분석 실패 (FAILED) 전환 조건**:
   - `critical_error_handler`로 진입한 경우.
   - 8개 공통 분석 영역 전체가 `unconfirmed`로 도출되거나 시스템적 예외가 발생하여 어떠한 의미 있는 분석 결과도 제공할 수 없는 경우.
   *(※ 특정 1~2개 영역에서 정보가 부족한 경우에는 FAILED 처리하지 않고 `completed_with_limitations` 등급 상태로 완화하여 저장 및 서빙한다.)*
```

### 6.13 Report Synthesis 및 11대 보고서 섹션

#### 6.13.1 구조화된 ReportSection 리스트 생성
1. **Report Synthesizer 노드**: 검증이 완료된 `AreaFinding` 및 `EvidenceRef` 정보를 주입받아, Markdown 텍스트를 직접 한 번에 생성하지 않고 구조화된 **`ReportSection`** 객체들의 배열을 결과로 도출한다.
2. **Markdown Renderer**: Renderer 레이어는 이 구조화된 `ReportSection` 리스트 데이터를 입력받아 최종 사용자용 기술 분석 Markdown 보고서를 조립 및 생성한다.
3. **다국어 온디맨드 번역 및 렌더링**: 2차 분석 완료 시점에는 기본 결과물(한국어 구조화 JSON 및 기본 보고서)만 데이터베이스에 영속화한다. 이후 사용자가 영어(`en`) 등 다른 언어로 보고서 조회를 요청하는 시점에, 저장된 구조화 JSON(`repository_analyses.result_json`)의 내용을 LLM 번역 렌더러를 기동하여 온디맨드(On-demand)로 번역 및 Markdown 조립을 완료한 뒤, `analysis_reports` 테이블에 언어별 캐시로 독립 저장한다. 이로써 분석 수행 시점의 성능 오버헤드와 API 지연을 방지한다.

```json
{
  "report_sections": [
    {
      "section_id": 1,
      "section_name": "핵심 요약과 추천 독자",
      "status": "confirmed",
      "title": "1. 핵심 요약과 추천 독자",
      "body_markdown": "프로젝트 개요 및 추천 분석 대상 개발자에 대한 서술...",
      "mermaid_diagram": null
    }
  ]
}
```

#### 6.13.2 11대 고정 보고서 섹션
최종 사용자 결과물은 **Repository 기술 분석 Markdown 보고서**이며, 정보의 부재 여부와 관계없이 반드시 **다음 11개 섹션을 고정 순서로 작성**해야 한다. 정보가 부족한 섹션은 삭제하지 않고 `[확인 불가]` 혹은 `[해당 없음]` 머리글을 달고 관련 설명을 덧붙인다.
1. **핵심 요약과 추천 독자**: 프로젝트 요약, 이 프로젝트를 읽으면 특히 도움을 받을 수 있는 타겟 개발자 유형.
2. **프로젝트가 해결하는 문제**: 해당 프로젝트가 해결하고자 한 기술적 문제나 비즈니스 니즈.
3. **핵심 기능과 대표 사용 사례**: 레포지토리가 내세우는 핵심 기능과 코드 상의 호출 시나리오.
4. **전체 동작 방식**: 사용자의 요청이나 입력이 들어와 처리되기까지의 End-to-End 데이터 흐름 (Mermaid 시퀀스/플로우 다이어그램 필수 포함).
5. **아키텍처와 주요 컴포넌트**: 모듈 구조, 컴포넌트 간 인터페이스 및 호출 구조 (Mermaid 아키텍처 다이어그램 필수 포함).
6. **사용된 Agent 기술과 설계 패턴**: 사용된 LLM 모델, 프롬프팅 기술, Agent 루프 및 상태 머신 구조, 패턴 분석.
7. **중요한 코드와 문서**: 이 프로젝트를 공부하기 시작할 때 가장 먼저 읽어야 할 핵심 파일 경로 리스트와 읽는 순서 추천 (중요한 코드와 문서의 추천 읽기 순서).
8. **설치·실행·사용 방법**: 정적 코드에 기술된 실행 및 빌드 방법, 의존성 설치 안내.
9. **다른 프로젝트에 적용하는 방법**: 본 프로젝트의 특정 모듈이나 설계를 떼어내어 다른 비즈니스 컴포넌트에 적용하기 위한 팁 및 재사용 추천 지점.
10. **주의사항과 분석 한계**: 분석 과정의 누락 정보, 정적 분석으로 확인되지 않은 런타임 제약사항, README와 코드의 상충 지점 명시 (문서와 코드의 불일치 탐지 시 여기에 기술).
11. **다음 탐색 가이드**: 개발자가 추가 분석을 원할 때 던져볼 만한 핵심 질문들과 탐색 힌트.

#### 6.13.3 Report Synthesizer의 제약 조건 및 Mermaid 검증 구현 가이드라인
- **근거 우선 원칙**: AreaFinding과 EvidenceRef에 기록되지 않은 기술적 사실을 임의로 상상하거나 꾸며내어 작성(Hallucination)해서는 안 된다.
- **코드 인용 최소화**: 보고서에 수십 줄 이상의 긴 코드 스니펫을 직접 붙여넣지 않는다. 대신 파일 경로, 클래스/함수명, 그리고 해당 역할에 대한 자연어 설명을 주로 제공하고, 코드 인용은 핵심 라인 1~5줄 이내로 극히 제한한다.
- **Mermaid 생성 및 1회 문법 정적 검증**:
  전체 동작 방식과 아키텍처 섹션의 Mermaid 다이어그램은 LLM이 직접 다이어그램 코드를 생성하여 `ReportSection`에 할당한다. 백엔드 시스템은 LLM이 생성한 Mermaid 다이어그램의 문법적 오류를 방지하기 위해 다음 **Mermaid 정적 검증 규칙**을 구현하고 1회 검사한다.

  1. **헤더 선언 검사**: 다이어그램 텍스트(주석 제외)는 반드시 `graph`, `flowchart`, `sequenceDiagram`, `classDiagram`, `stateDiagram-v2`, `erDiagram` 중 하나로 시작해야 한다.
  2. **괄호/중괄호 매칭 정적 검사 (Bracket Balance)**: 노드 정의에 사용되는 모든 브래킷 쌍(`[ ]`, `( )`, `(( ))`, `[[ ]]`, `{ }`, `> }`, `{{ }}`)의 열림/닫힘 개수가 일치하는지 확인한다. 짝이 안 맞으면 문법 오류로 판단한다.
  3. **연결선(Arrow) 유효성 검사**: 관계 연결에 쓰인 화살표 기호가 유효한 패턴(`-->`, `---`, `-.->`, `==>`, `->`, `-->|텍스트|`, `-. 텍스트 .->`)인지 확인하고, 불필요하게 늘어난 대시(`--->`, `====>`)가 포함된 경우 에러로 판정한다.
  4. **노드 ID 내 특수기호/공백 예외**: 노드 이름에 공백이나 괄호 등 특수문자가 들어가는 경우, 반드시 쌍따옴표(`"Node Name"`)로 묶여 작성되었는지 체크하여 syntax error를 예방한다.

  **[Python 구현 가이드라인 코드 예시]**:
  ```python
  import re

  def validate_mermaid_syntax(mermaid_code: str) -> bool:
      # 주석 제거 후 빈 줄 제외
      lines = [
          line.strip() 
          for line in mermaid_code.strip().split("\n") 
          if line.strip() and not line.strip().startswith("%%")
      ]
      if not lines:
          return False
      
      # 1. 헤더 선언 검증
      header = lines[0]
      valid_headers = [
          r"^graph\s+(TD|LR|TB|BT|RL)$",
          r"^flowchart\s+(TD|LR|TB|BT|RL)$",
          r"^sequenceDiagram$",
          r"^classDiagram$",
          r"^stateDiagram-v2$",
          r"^erDiagram$"
      ]
      if not any(re.match(h, header, re.IGNORECASE) for h in valid_headers):
          return False
      
      # 2. 개별 라인 정적 신택스 스캔
      for line in lines[1:]:
          # 비정상적인 긴 화살표(4개 이상의 대시/등호) 오탐 감지
          if re.search(r"[-=]{4,}>", line):
              return False
          # 괄호 매칭 검사
          for open_b, close_b in [("[", "]"), ("(", ")"), ("{", "}")]:
              if line.count(open_b) != line.count(close_b):
                  return False
      return True
  ```

  - **재생성 Flow**: 문법 검증 결과 실패(`False`) 시, 시스템은 발생한 신택스 문제 피드백을 담아 LLM에 1회 재생성을 요청한다. 2회차 검증마저 실패할 경우 다이어그램 필드만 `null`로 치환하고 보고서 본문(`body_markdown`)만 유지하여 전반적인 분석의 연속성을 보존한다. 근거에서 확인되지 않은 컴포넌트 간 연결을 상상하여 그려서는 안 된다.

### 6.14 비동기 작업 및 결과 재사용

- **결과 재사용**: 동일한 Snapshot(commit_sha 고정)과 Analysis Version의 완료 결과가 이미 데이터베이스에 존재하면 캐시된 결과를 즉시 반환하여 재사용한다. 여기서 **Analysis Version**은 AI 에이전트의 프롬프트 템플릿 및 분석 규칙의 릴리즈 버전(예: `analysis-v2`)을 가리키며, 에이전트 코드 및 로직 갱신 시 서버 설정에 의해 버전업되어 파라미터로 주입되는 백엔드 지정 식별자이다.
- **실행 중인 작업 연결**: 동일한 분석 작업이 이미 `queued` 혹은 `running` 상태로 실행 중이면, 중복 분석을 생성하지 않고 기존 작업의 식별자(Job ID)를 반환하여 연결한다.
- **이력 분리**: 공통 분석 결과(`repository_analyses`)와 사용자 요청 이력(`user_analysis_requests`)을 별도 테이블로 분리 관리한다.
- **내구성 및 병렬도**: FastAPI `BackgroundTasks`에만 의존하지 않고, 내구성 있는 작업 상태 저장소와 제한된 Worker 병렬도(Queue 기반 비동기 프로세스)를 목표 설계로 정의한다.
- **조회 방식**: Spring Backend가 주기적으로 상태를 조회하는 Polling 방식을 취한다.

### 6.15 분석 상태

분석 에이전트 작업 실행 중의 실패나 임베딩 구축 실패 등 정상 분석 결과 생성이 불가능한 `failed` 상태인 경우, `repository_analyses` 결과 테이블에는 레코드를 저장하지 않고, `analysis_jobs` 테이블에만 `status = 'FAILED'` 상태와 에러 메시지를 기록한다.

이에 따라 최종 분석 결과의 주요 성공 등급 상태는 다음 두 가지만 허용한다.
- `completed`: 8대 영역의 핵심 기술 분석이 성공적으로 완료됨.
- `completed_with_limitations`: 필수적인 분석은 이루어졌으나 일부 소스 코드 누락, 컨텍스트 제한 등에 의해 일부 영역이 '확인 불가' 또는 '해당 없음'으로 완료되어 한계가 명시됨.

---

## 7. 2차 Analysis JSON Schema 초안

### 7.1 AnalysisResult (LLM 출력 및 구조화 결과 본체)

LLM 및 분석 파이프라인이 출력하는 최종 구조화 데이터 Schema이다. 한국어 단일 텍스트 구조를 가지며, 다국어 LocalizedText 구조를 직접 포함하지 않는다.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/analysis-result.schema.json",
  "title": "AnalysisResult",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "analysis_status",
    "area_findings",
    "evidence_refs",
    "report_sections",
    "analysis_claims",
    "evidence_signals",
    "evidence_task_results",
    "risk_signals",
    "analysis_limitations"
  ],
  "properties": {
    "analysis_status": {
      "type": "string",
      "enum": ["completed", "completed_with_limitations", "insufficient_evidence", "uncertain_classification"],
      "description": "최종 분석 결과 등급 상태."
    },
    "agent_type": {
      "type": ["string", "null"],
      "enum": ["MCP", "Skill", "Eval", "ToolUse", "Framework", "Other", "Unknown", null]
    },
    "tech_stack_summary": {
      "type": "object",
      "required": ["primary_language", "frameworks", "dependencies"],
      "properties": {
        "primary_language": { "type": ["string", "null"] },
        "frameworks": { "type": "array", "items": { "type": "string" } },
        "dependencies": { "type": "array", "items": { "type": "string" } }
      }
    },
    "area_findings": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "area_id",
          "area_name",
          "status",
          "summary",
          "findings",
          "limitations",
          "unresolved_questions"
        ],
        "properties": {
          "area_id": { "type": "string" },
          "area_name": { "type": "string" },
          "status": { "type": "string", "enum": ["confirmed", "partially_confirmed", "unconfirmed", "not_applicable"] },
          "summary": { "type": "string" },
          "findings": {
            "type": "array",
            "items": {
              "type": "object",
              "required": ["content", "type", "evidence_refs"],
              "properties": {
                "content": { "type": "string" },
                "type": { "type": "string", "enum": ["fact", "inference"] },
                "evidence_refs": { "type": "array", "items": { "type": "string" } }
              }
            }
          },
          "limitations": { "type": "array", "items": { "type": "string" } },
          "unresolved_questions": { "type": "array", "items": { "type": "string" } }
        }
      }
    },
    "evidence_refs": {
      "type": "array",
      "items": {
        "type": "object",
        "required": [
          "id",
          "source_type",
          "path",
          "symbol",
          "description",
          "chunk_id",
          "line_start",
          "line_end",
          "content_excerpt",
          "content_hash"
        ],
        "properties": {
          "id": { "type": "string" },
          "source_type": { "type": "string", "enum": ["code", "doc", "config", "other"] },
          "path": { "type": "string" },
          "symbol": { "type": ["string", "null"] },
          "description": { "type": "string" },
          "chunk_id": { "type": ["string", "null"] },
          "line_start": { "type": ["integer", "null"] },
          "line_end": { "type": ["integer", "null"] },
          "content_excerpt": { "type": ["string", "null"] },
          "content_hash": { "type": ["string", "null"] }
        }
      }
    },
    "report_sections": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["section_id", "section_name", "status", "title", "body_markdown"],
        "properties": {
          "section_id": { "type": "integer" },
          "section_name": { "type": "string" },
          "status": { "type": "string", "enum": ["confirmed", "partially_confirmed", "unconfirmed", "not_applicable"] },
          "title": { "type": "string" },
          "body_markdown": { "type": "string" },
          "mermaid_diagram": { "type": ["string", "null"] }
        }
      }
    },
    "analysis_limitations": {
      "type": "object",
      "required": ["missing_inputs", "truncated_inputs", "notes"],
      "properties": {
        "missing_inputs": { "type": "array", "items": { "type": "string" } },
        "truncated_inputs": { "type": "array", "items": { "type": "string" } },
        "notes": { "type": "array", "items": { "type": "string" } }
      }
    }
  }
}
```

### 7.2 RepositoryAnalysisRecord (Backend 영속 상태 스키마)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/repository-analysis-record.schema.json",
  "title": "RepositoryAnalysisRecord",
  "type": "object",
  "required": ["status", "analysis_started_at", "repository_id", "snapshot_id"],
  "properties": {
    "repository_id": { "type": "string", "format": "uuid" },
    "snapshot_id": { "type": "string", "format": "uuid" },
    "status": {
      "type": "string",
      "enum": ["completed", "completed_with_limitations", "insufficient_evidence", "uncertain_classification"]
    },
    "analysis_started_at": { "type": "string", "format": "date-time" },
    "analysis_completed_at": { "type": ["string", "null"], "format": "date-time" },
    "error_message": { "type": ["string", "null"] },
    "analysis_result": {
      "anyOf": [
        { "$ref": "https://agenthub.local/schemas/analysis-result.schema.json" },
        { "type": "null" }
      ]
    }
  }
}
```

---

