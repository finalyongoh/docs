# AgentHub AI 요약 및 분석 스펙

## 0. 문서 메타

| 항목 | 내용 |
|---|---|
| 문서명 | AgentHub AI 요약 및 분석 스펙 |
| 경로 | `artifacts/current/AI_ANALYSIS_SPEC.md` |
| 상태 | 초안 |
| 기준 문서 | `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `시스템설계서.md` |
| 작성 원칙 | 기존 문서의 결정과 충돌하지 않으며, 문서에 없는 내용은 `[추정]`, 결정이 필요한 내용은 `[확인 필요]`로 표시한다. |

---

## 1. 문서 목적

본 문서는 AgentHub의 **1차 Summary Service**와 **2차 Analysis Agent**가 어떤 입력을 받아 어떤 구조화 결과를 생성하고, 어떤 상태와 한계를 명시해야 하는지 정의하기 위한 AI 분석 스펙 문서이다.

이 문서는 다음 범위를 다룬다.

1. **Summary Service와 Analysis Agent의 책임 분리**: 1차 Summary Service는 배치/Job/Worker가 비동기로 생성해 DB에 저장하며, 사용자 조회 API는 저장된 최신 Summary를 반환한다. 2차 Analysis Agent는 사용자의 요청에 의해 비동기로 실행된다.
2. **1차 Summary Service 입력·출력·상태·한계**: README와 메타데이터 중심 요약, JSON Schema, Prompt 초안
3. **2차 Analysis Agent 입력·출력·상태·한계**: README Claim 추출, EvidenceTask 계획, 근거 탐색·평가, Quality Gate, 저장
4. **LLM 출력 Schema(`AnalysisResult`)와 Backend 저장 Schema(`RepositoryAnalysisRecord`) 분리**: LLM이 반환하는 분석 내용과 Backend가 관리하는 실행 상태·시각·오류 정보를 구분한다.
5. **노드별 책임 정의**: `claim_analyzer`, `analysis_planner`, `evidence_scout`, `request_builder`, `evidence_evaluator`, `task_result_merge`, `finalize_task`, `repository_synthesizer`, `risk_and_followup`, `finalize_analysis`, `result_repair`, `targeted_evidence_repair`
6. **Quality Gate 오류 등급**: Warning(limitations 기록 후 저장)과 Critical Error(정상 결과 저장 차단, `persist_failure`로 실패 기록)
7. **상태 관리 주체**: Backend/Orchestrator 관리 상태와 LLM 최종 분석 상태 구분
8. **평가 기준 초안**: JSON Schema 적합성, 입력 근거 일치, 책임 분리 등

---

## 2. 전체 AI 분석 구조

### 2.1 전체 실행 흐름

Analysis Agent는 사용자가 레포지토리 상세 화면에서 분석을 요청할 때 실행한다. Spring Backend는 분석 요청을 접수하고 `repository_analyses`에 실행 상태를 생성한 뒤, AgentTrace 분석 API를 비동기로 호출한다.

분석 흐름은 다음 단계로 구성된다.

1. **입력 수집**: Snapshot과 파일 본문을 수집하고, 결과에 따라 정상 분석·제한 분석·복구 시도·실패 중 하나로 분기한다.
2. **전처리**: 파일 본문을 파일 경계를 유지하면서 Chunk 단위로 분할하고, 경로·Chunk ID·위치를 기록한 ChunkIndex를 구성한다.
3. **분석 범위 확인 및 Claim 추출**: `analysis_precheck`가 분석 가능 여부를 판단하고, `claim_analyzer`가 README에서 검증할 Claim 목록을 추출한다. Summary Service의 요약문·프로젝트 목적은 재생성하지 않는다.
4. **EvidenceTask 계획**: `analysis_planner`가 Claim을 관련 파일 영역 기준으로 그룹화하여 EvidenceTask를 구성한다. 각 Task에는 `required` 여부가 부여된다.
5. **Task별 근거 탐색·평가**: Task별로 관련 Chunk를 탐색하고, 3만 자 제한에 맞춰 TaskPart로 분할하여 평가한다. 근거 부족 시 `task_search_attempt` 한도 내에서 추가 탐색한다.
6. **결과 통합**: 모든 Task 결과를 하나의 기능·기술 스택·Claim 판정·아키텍처 요약으로 통합하고, 부분 성공 여부를 결정한다.
7. **Quality Gate**: 출력 형식 오류 또는 특정 Task 근거 누락을 감지하면 해당 부분만 `quality_repair_attempt` 한도 내에서 보완한다.
8. **저장**: 최종 결과와 상태를 `repository_analyses`, `analysis_claims`, `evidence_signals`, `risk_signals`에 저장한다.
9. 재생성이 필요한 경우 Admin 비동기 Job으로 분리 실행

```mermaid
flowchart TD
    GitHub[GitHub API] --> Collector[RepositoryBatchJob - Collector Step]

    Collector --> RepoMeta[repository metadata]
    Collector --> RepoFiles[README / 주요 설정 파일 / shallow file tree]
    Collector --> Snapshot[repository_snapshots]

    RepoMeta --> SummaryStep[RepositoryBatchJob - Summary Step]
    RepoFiles --> SummaryStep
    Snapshot --> SummaryStep
    SummaryStep --> SummaryDB[(repository_summaries)]

    User[사용자 분석 요청] --> Backend[Spring Backend]
    Backend --> |분석 실행 상태 생성| AnalysisAPI[AgentTrace Analysis API]

    RepoMeta --> AnalysisAPI
    RepoFiles --> AnalysisAPI
    Snapshot --> AnalysisAPI
    SummaryDB --> |한계 및 힌트 참고| AnalysisAPI

    AnalysisAPI --> collect_inputs[입력 수집]

    collect_inputs --> |필수 입력 정상| content_preprocessor[파일 본문 전처리 및 Chunk 구성]
    collect_inputs --> |보완 수집 가능| input_recovery[파일 별도 수집 재시도]
    collect_inputs --> |제한 분석 가능| analysis_precheck
    collect_inputs --> |필수 입력 실패| fail_analysis[실패 결과 구성]
    input_recovery --> |성공| content_preprocessor
    input_recovery --> |실패| analysis_precheck

    content_preprocessor --> analysis_precheck[분석 범위 확인]
    analysis_precheck --> |분석 대상| claim_analyzer[README Claim 추출]
    analysis_precheck --> |분석 대상 아님| finalize_analysis

    claim_analyzer --> analysis_planner[EvidenceTask 계획]
    analysis_planner --> evidence_scout[관련 Chunk 탐색]
    evidence_scout --> request_builder[TaskPart 구성 3만 자 제한]
    request_builder --> evidence_evaluator[TaskPart 평가]
    evidence_evaluator --> task_result_merge[TaskPart 결과 통합]

    task_result_merge --> |근거 충족| finalize_task[Task 결과 확정]
    task_result_merge --> |추가 탐색 한도 내| evidence_scout
    task_result_merge --> |한도 초과 또는 탐색 불가| finalize_task

    finalize_task --> all_tasks_done{모든 EvidenceTask 완료?}
    all_tasks_done -- 아니오 --> select_next_task[다음 Task 선택]
    select_next_task --> evidence_scout
    all_tasks_done -- 예 --> repository_synthesizer[결과 통합 및 부분 성공 결정]

    repository_synthesizer --> risk_and_followup[Risk 후보 및 팔로우업 경로 생성]
    risk_and_followup --> finalize_analysis[최종 결과 구성]

    finalize_analysis --> quality_gate[Quality Gate]
    quality_gate --> |출력 형식 문제 Warning| result_repair[형식 보완]
    quality_gate --> |특정 Task 근거 누락 Warning| targeted_evidence_repair[해당 Task만 재탐색]
    quality_gate --> |Critical Error 감지| critical_error_handler[Critical 오류 처리]
    quality_gate --> |보완 한도 초과 또는 품질 충족| persist_analysis

    result_repair --> finalize_analysis
    targeted_evidence_repair --> evidence_scout
    evidence_scout --> request_builder
    request_builder --> evidence_evaluator
    evidence_evaluator --> task_result_merge
    task_result_merge --> finalize_task
    critical_error_handler --> persist_failure[실패 기록 저장]
    fail_analysis --> persist_failure
    persist_failure --> AnalysesDB

    persist_analysis[정상 결과 저장] --> AnalysesDB[(repository_analyses)]
    persist_analysis --> ClaimsDB[(analysis_claims)]
    persist_analysis --> EvidenceDB[(evidence_signals)]
    persist_analysis --> RiskDB[(risk_signals)]

    SummaryDB --> API[API]
    AnalysesDB --> API
    ClaimsDB --> API
    EvidenceDB --> API
    RiskDB --> API
    API --> UI[API/UI 상태 표시]
```

### 2.2 책임 경계

| 구분 | 1차 Summary Service | 2차 Analysis Agent |
|---|---|---|
| 목적 | 레포지토리 개요를 빠르게 이해할 수 있는 요약 생성 | README Claim과 정적 파일/디렉토리/설정 신호를 대조해 팔로우업 지점 제공 |
| 실행 방식 | `RepositoryBatchJob` Worker가 `Summary Step`을 비동기(배치/Job)로 실행 → `repository_summaries`에 저장; 사용자 조회 API는 저장된 결과만 반환 | 사용자 분석 요청 시 `AgentTrace Analysis API` 비동기 호출 |
| 주요 입력 | metadata, README, topics, primary language, shallow file tree, stars/forks/pushed_at | Summary 결과(참고용), README text, Gitingest 전체 본문(조건부), shallow file tree, 설정 파일, snapshot |
| 주요 출력 | `repository_summaries` | `repository_analyses`, `analysis_claims`, `evidence_signals`, `risk_signals` |
| 사용자 가치 | “이 레포가 무엇인지” 빠르게 파악 | “어디를 더 확인해야 하는지” 파악 |
| MVP 한계 | 구현 근거 대조를 수행하지 않음 | 정적 신호 기반의 대조와 후보 진단으로 제한 |

---

## 3. 1차 Summary Service 책임

### 3.1 목적

Summary Service의 목적은 사용자가 레포지토리 상세 화면에 진입했을 때 다음 정보를 빠르게 파악할 수 있도록 **README와 메타데이터 중심 요약**을 생성하는 것이다.

- 레포지토리가 무엇을 하는 프로젝트인지
- README 기준 프로젝트 목적은 무엇인지
- 예상 대상 사용자는 누구인지
- AgentHub 관점에서 관심을 둘 만한 임시 힌트가 있는지
- 사용자가 다음에 어떤 파일, 디렉토리, 질문을 확인하면 좋은지
- 입력 부족 또는 요약 한계가 무엇인지

`possible_agent_relevance`는 최종 Agent 유형 분류가 아니라, README와 metadata만을 기준으로 한 **임시 연관성 힌트**이다. 품질 점수, 추천 순위, 프로덕션 적합성 점수로 사용하지 않으며 사용자 화면에서는 `Agent 관련 가능성` 또는 `Agent 관련 힌트`처럼 보수적인 표현으로 표시한다.

### 3.2 실행 시점 및 생성 방식

| 항목 | 내용 |
|---|---|
| 실행 위치 | `RepositoryBatchJob - Summary Step` (배치/Job/Worker) |
| 실행 방식 | 비동기 배치 생성. 생성 결과는 `repository_summaries`에 저장한다. 사용자 조회 API는 저장된 최신 Summary를 반환하며 요청 시 실시간 생성하지 않는다. |
| 실행 단위 | repository + snapshot 기준 |
| 갱신 기준 | 최신 snapshot 기준으로 요약 생성 |
| 재생성 기준 | GitHub `updated_at` 또는 `repository_snapshots.snapshot_id`가 기존 Summary 기준과 달라진 경우 Stale Summary로 표시 후 재생성 대상 처리. 재생성은 Admin 비동기 Job(`ReanalyzeRequest`)으로 분리하여 실행한다. |
| 사용자 조회 | `GET /api/repositories/{id}/summary`는 저장된 최신 Summary를 조회한다. 이 API는 새 Summary를 생성하지 않는다. |

### 3.3 입력 데이터

Summary Service의 입력은 Collector Step이 수집한 최소 정적 정보로 제한한다.

| 입력 | 설명 | 필수 여부 | 비고 |
|---|---|---:|---|
| repository metadata | full_name, description, github_url, created_at, updated_at 등 | 필수 | `[확인 필요]` 최종 필드 목록 |
| README text | README 본문 텍스트 | 조건부 필수 | README가 없거나 매우 짧으면 `insufficient_context` 가능 |
| topics | GitHub topics | 선택 | Agent/MCP/Skill/Eval 힌트로 사용 |
| primary language | GitHub primary language | 선택 | 기술 맥락 보조 |
| shallow file tree | 상위 디렉토리/파일 구조 | 선택 | follow-up hint 생성용. 구현 근거로 단정하지 않음 |
| stars/forks/pushed_at | 활동성 메타데이터 | 선택 | 관심도와 최신성 힌트로만 사용 |

입력 예시:

```json
{
  "repository": {
    "full_name": "example/agent-toolkit",
    "description": "A toolkit for building AI agent workflows",
    "primary_language": "Python",
    "topics": ["agent", "mcp", "langchain"],
    "stars": 1240,
    "forks": 180,
    "pushed_at": "2026-06-10T12:30:00Z"
  },
  "readme_text": "# Agent Toolkit\n...",
  "shallow_file_tree": [
    "README.md",
    "pyproject.toml",
    "src/agent_toolkit/",
    "examples/basic_agent.py"
  ]
}
```

### 3.4 출력 데이터

Summary Service는 `repository_summaries`에 저장 가능한 구조화 JSON을 생성한다.

| 출력 필드 | 설명 |
|---|---|
| `summary_status` | `completed`, `insufficient_context`, `failed` 중 하나 |
| `one_line_summary` | 한 줄 요약. 한국어 단일 문자열 |
| `readme_summary` | README 기반 요약. 한국어 단일 문자열 |
| `project_purpose` | 프로젝트 목적 요약. 한국어 단일 문자열 |
| `target_users` | README 기준 예상 대상 사용자 목록 |
| `possible_agent_relevance` | AgentHub 관점의 임시 연관성 힌트 (최종 분류/점수가 아닌 임시 힌트) |
| `followup_hints` | 사용자가 다음에 확인할 파일, 디렉토리, 질문 힌트 |
| `summary_limitations` | 입력 부족, README 편향, 잘린 입력 등 요약 한계. `missing_inputs`, `truncated_inputs`, `notes`를 구분하는 구조화 객체 |
| `generated_at` | 요약 생성 시각 |
| `error_message` | 실패 또는 입력 부족 원인 메시지 |

#### 3.4.1 필드별 최소 근거 기준

1차 요약은 README와 메타데이터에 근거한 빠른 이해를 돕는 결과이므로, 입력 근거보다 강한 표현을 생성하지 않는다.

| 필드/항목 | 최소 근거 | 근거 부족 시 처리 |
|---|---|---|
| `target_users` | README 또는 공식 문서에 대상 사용자가 명시됨 | 추론하지 않고 `summary_limitations.notes`에 기록 |
| Provider/Tool/MCP 지원 | README 명시, 설정 파일, adapter 경로 중 하나 이상 확인 | 지원 확정 표현을 쓰지 않고 `summary_limitations.missing_inputs` 또는 `notes`에 기록 |
| 설치 전제/지원 버전 | README, release note, package metadata에 명시 | 버전 미확인으로 표시 |
| `possible_agent_relevance` | README, topics, description, shallow file tree 중 Agent/MCP/Skill/Eval 관련 힌트 확인 | 품질 또는 추천 점수로 환산하지 않고 불확실성을 함께 표시 |

### 3.5 하지 않는 일

Summary Service는 다음을 수행하지 않는다.

- README Claim과 실제 파일/설정 신호의 상세 대조
- 최종 Agent 유형 분류
- Risk 후보 진단
- 기술 스택의 상세 식별
- 코드 실행, 테스트 실행, benchmark 실행
- 런타임 동작 추적
- 보안성, 성능, 운영 적합성에 대한 단정
- 커뮤니티 신호와 자동 요약 결과의 혼합

### 3.6 실패/입력 부족 처리

| 상황 | 상태 | 처리 방식 |
|---|---|---|
| README 없음 | `insufficient_context` | metadata와 topics만으로 제한적 요약 가능 여부를 판단하고, 한계를 `summary_limitations`에 명시 |
| README가 너무 짧음 | `insufficient_context` | 프로젝트 목적 또는 대상 사용자를 단정하지 않음 |
| LLM API 실패 | `failed` | `error_message` 저장, 재시도 또는 재요약 대상으로 관리 |
| JSON 파싱 실패 | `failed` | 원문 응답 저장 여부는 `[확인 필요]`, 재시도 대상 처리 |
| 입력 토큰 초과 | `insufficient_context` 또는 `failed` | 잘린 입력 범위를 `summary_limitations.truncated_inputs`에 명시 |

`insufficient_context` 상태에서도 최소한의 metadata 기반 힌트를 저장할지 여부는 `[확인 필요]`이다. MVP에서는 사용자 화면에 입력 부족 상태를 명확히 표시해야 한다.

### 3.7 모델 후보

| 용도 | 모델 후보 | 비고 |
|---|---|---|
| 1차 요약 기본 | GPT-4o mini 또는 비용 효율형 모델 `[확인 필요]` | 대량 요약 비용 절감 우선 |
| 1차 요약 보정 | GPT-4o 또는 상위 모델 `[확인 필요]` | 파싱 실패, 입력 복잡도 높은 경우 제한적으로 사용 |
| 2차 분석 기본 | GPT-4o / GPT-5.4 mini 하이브리드 후보 `[확인 필요]` | 기존 시스템설계서의 후보를 따르되 최종 Provider/모델명 확정 필요 |

모델명과 Provider는 외부 API 정책, 비용, structured output 안정성에 따라 변경될 수 있다.

### 3.8 비용 제한

| 항목 | 제한 방향 |
|---|---|
| 실행 단위 | repository + snapshot 기준으로 캐싱 |
| 중복 호출 방지 | 동일 snapshot에 대한 Summary 재생성 방지 |
| 입력 길이 제한 | README 최대 입력 토큰 수 `[확인 필요]` |
| 출력 길이 제한 | 한 줄 요약, README 요약, followup_hints 항목 수 제한 |
| 일일 쿼터 | 기존 설계의 일일 최대 분석 쿼터 100개 제한을 우선 고려. Summary/Analysis별 세부 배분은 `[확인 필요]` |
| 재시도 | 파싱 실패/일시 장애에 한해 제한 재시도. 재시도 횟수는 `[확인 필요]` |

---

## 4. 1차 Summary JSON Schema 초안

### 4.1 `possible_agent_relevance` 고정 형태

`possible_agent_relevance`는 다음 형태를 유지한다.

```json
{
  "level": "high | medium | low | unknown",
  "reason": "README/metadata 기준 AgentHub 연관성 힌트"
}
```

### 4.2 필드 정의

언어 정책: `one_line_summary`, `readme_summary`, `project_purpose`는 현재 한국어 단일 문자열로 유지한다. `{ ko, en }` 이중언어 객체(LocalizedText)를 사용하지 않는다.

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `summary_status` | string enum | No | 요약 상태. `completed`, `insufficient_context`, `failed` 중 하나 | `completed` |
| `one_line_summary` | string | Yes | 한 줄 요약. 한국어 단일 문자열 | `"AI Agent 워크플로우를 만들기 위한 도구 모음"` |
| `readme_summary` | string | Yes | README 기반 요약. 한국어 단일 문자열 | `"README는 에이전트 워크플로우 실행기와 도구 등록 예제를 설명한다."` |
| `project_purpose` | string | Yes | 프로젝트 목적. 한국어 단일 문자열 | `"개발자가 에이전트 기반 작업 흐름을 빠르게 구성하도록 돕는다."` |
| `target_users` | string array | Yes | README 기준 대상 사용자 | `["AI agent developers", "backend developers"]` |
| `possible_agent_relevance` | object | No | AgentHub 연관성 임시 힌트. 최종 분류/점수가 아닌 임시 힌트 | `{ "level": "medium", "reason": "README에 tool-use 흐름이 언급됨" }` |
| `followup_hints` | object | Yes | 후속 확인 힌트 | `{ "files": ["examples/basic_agent.py"], "questions": ["tool 호출 구조는 어디에 있는가?"] }` |
| `summary_limitations` | object | Yes | 요약 한계. `missing_inputs`, `truncated_inputs`, `notes`를 구분하는 구조화 객체 | `{ "missing_inputs": [], "truncated_inputs": [], "notes": ["README 기준 요약"] }` |
| `generated_at` | string(date-time) | No | 생성 시각 | `2026-06-12T10:30:00Z` |
| `error_message` | string | Yes | 실패/입력 부족 메시지 | `README not found` |

### 4.3 JSON Schema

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
      "enum": ["completed", "insufficient_context", "failed"],
      "description": "Nullable: No. 1차 요약 상태.",
      "examples": ["completed"]
    },
    "one_line_summary": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. 레포지토리를 한 문장으로 설명하는 한국어 요약. 언어 정책: 한국어 단일 문자열.",
      "examples": ["AI Agent 워크플로우를 만들기 위한 도구 모음"]
    },
    "readme_summary": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. README에 근거한 3~5문장 수준의 한국어 요약. 언어 정책: 한국어 단일 문자열.",
      "examples": ["README는 에이전트 워크플로우 실행기와 도구 등록 예제를 설명한다."]
    },
    "project_purpose": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. README와 metadata 기준으로 파악한 프로젝트 목적. 한국어 단일 문자열.",
      "examples": ["개발자가 에이전트 기반 작업 흐름을 빠르게 구성하도록 돕는다."]
    },
    "target_users": {
      "anyOf": [
        {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 8
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. README 기준 예상 대상 사용자. 입력에서 알 수 없으면 null 또는 빈 배열을 사용한다.",
      "examples": [["AI agent developers", "workflow tool builders"]]
    },
    "possible_agent_relevance": {
      "type": "object",
      "additionalProperties": false,
      "required": ["level", "reason"],
      "description": "Nullable: No. README/metadata 기준 AgentHub 연관성 임시 힌트. 최종 Agent 유형 분류가 아니다.",
      "properties": {
        "level": {
          "type": "string",
          "enum": ["high", "medium", "low", "unknown"],
          "description": "Nullable: No. README/metadata만으로 판단한 관심도 힌트.",
          "examples": ["medium"]
        },
        "reason": {
          "type": "string",
          "description": "Nullable: No. level 판단 근거. README/metadata에 없는 내용을 단정하지 않는다.",
          "examples": ["README에 agent workflow와 tool registration이 언급되어 AgentHub 관점에서 관련성이 있다."]
        }
      },
      "examples": [
        {
          "level": "medium",
          "reason": "README에 agent workflow와 tool registration이 언급되어 AgentHub 관점에서 관련성이 있다."
        }
      ]
    },
    "followup_hints": {
      "anyOf": [
        { "$ref": "#/$defs/SummaryFollowupHints" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 사용자가 원본 레포지토리에서 다음으로 확인할 지점.",
      "examples": [
        {
          "files": ["examples/basic_agent.py", "src/agent_toolkit/tools.py"],
          "directories": ["examples/"],
          "questions": ["도구 호출 흐름은 어디에서 정의되는가?"],
          "keywords": ["agent", "tool", "workflow"]
        }
      ]
    },
    "summary_limitations": {
      "anyOf": [
        { "$ref": "#/$defs/SummaryLimitations" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 요약 결과의 입력상 한계와 주의점.",
      "examples": [
        {
          "missing_inputs": [],
          "truncated_inputs": ["README"],
          "notes": ["README 본문 일부만 사용되었으므로 상세 기능은 원본 확인 필요"]
        }
      ]
    },
    "generated_at": {
      "type": "string",
      "format": "date-time",
      "description": "Nullable: No. 요약 생성 시각.",
      "examples": ["2026-06-12T10:30:00Z"]
    },
    "error_message": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. failed 또는 insufficient_context 상태의 원인 메시지. completed인 경우 null.",
      "examples": [null, "README not found"]
    }
  },
  "$defs": {
    "SummaryFollowupHints": {
      "type": "object",
      "additionalProperties": false,
      "required": ["files", "directories", "questions", "keywords"],
      "properties": {
        "files": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "확인할 만한 파일 경로 후보.",
          "examples": [["examples/basic_agent.py"]]
        },
        "directories": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "확인할 만한 디렉토리 후보.",
          "examples": [["examples/", "src/"]]
        },
        "questions": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "사용자가 후속 탐색에서 던질 만한 질문.",
          "examples": [["tool 호출 구조는 어디에 정의되어 있는가?"]]
        },
        "keywords": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "후속 탐색 키워드.",
          "examples": [["agent", "mcp", "tool-use"]]
        }
      }
    },
    "SummaryLimitations": {
      "type": "object",
      "additionalProperties": false,
      "required": ["missing_inputs", "truncated_inputs", "notes"],
      "properties": {
        "missing_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "누락된 입력 데이터 목록.",
          "examples": [["README"]]
        },
        "truncated_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "토큰 제한 등으로 일부만 사용한 입력 데이터 목록.",
          "examples": [["README"]]
        },
        "notes": {
          "type": "array",
          "items": { "type": "string" },
          "description": "요약 결과를 해석할 때의 주의사항.",
          "examples": [["README 기준 요약이며, 실제 구현 상세는 2차 분석에서 정적 신호와 대조한다."]]
        }
      }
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
- Avoid overclaiming. Use cautious wording such as "README suggests", "metadata indicates", or "follow-up should check".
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

Output requirements:
- summary_status must be one of: completed, insufficient_context, failed. Do not use other status values such as limited.
- one_line_summary, readme_summary, and project_purpose must be provided as Korean single strings (not {ko, en} objects) when enough context exists.
- possible_agent_relevance must use this fixed shape (temporary hint, not a final classification or score):
  {
    "level": "high | medium | low | unknown",
    "reason": "README/metadata 기준 AgentHub 연관성 힌트"
  }
- followup_hints should focus on files, directories, questions, and keywords that help a developer decide whether to inspect the repository further.
- summary_limitations must clearly state missing inputs, truncated inputs, or README-only limitations using this structured object: { "missing_inputs": [], "truncated_inputs": [], "notes": [] }
```

---

## 6. 2차 Analysis Agent 책임

### 6.1 목적

Analysis Agent의 목적은 사용자 요청에 의해 실행되어 README Claim과 정적 파일/디렉토리/설정 신호를 대조하고, 사용자가 팔로우업할 지점을 더 구체적으로 파악할 수 있도록 돕는 것이다.

1차 Summary Service가 생성한 프로젝트 요약, 목적, 대상 사용자는 재생성하지 않는다. Summary 결과는 입력 한계, 프로젝트 개요, 임시 Agent 관련성 힌트, 후속 확인 파일 후보를 참고하는 데만 사용한다.

MVP의 Analysis Agent는 다음을 제공한다.

- 정적 입력 기반 Agent 유형 후보
- README Claim 목록과 정적 신호 대조 결과
- 기술 스택 요약 후보
- Risk 후보 진단
- 팔로우업 시작 가이드
- 분석 한계와 불확실성 상태

### 6.2 실행 시점 및 실행 방식

| 항목 | 내용 |
|---|---|
| 실행 시점 | 사용자 분석 요청 시 |
| 실행 방식 | 요청 접수 후 비동기 실행. Spring Backend가 `repository_analyses`에 실행 상태를 생성하고 AgentTrace Analysis API를 비동기로 호출한다. |
| 실행 단위 | repository + snapshot |
| 재분석 기준 | 사용자의 재분석 요청 또는 snapshot 변경 |

### 6.3 입력 수집 및 부분 실패 정책

Analysis Agent의 입력 수집은 Snapshot, Gitingest 전체 파일 본문, 기존 Summary 결과를 포함한다. 수집 결과에 따라 다음 네 가지 경로로 분기한다.

#### 6.3.1 입력 경로 분기

| 상태 | 조건 | 처리 방식 |
|---|---|---|
| 정상 분석 | Snapshot + README + file tree + Gitingest 전체 본문 확보 | `content_preprocessor`로 진행 |
| 제한 분석 | Snapshot + README + file tree 확보, 전체 파일 본문 없음 | 분석 계속. 본문 근거가 필요한 Task는 `INSUFFICIENT_EVIDENCE`로 종료 |
| 복구 시도 | Gitingest 호출 실패 또는 일부 파일 누락 | 해당 파일만 별도 재수집. 성공 시 정상 분석, 실패 시 제한 분석 |
| 전체 실패 | Snapshot ID 확인 실패, Repository 식별 실패, README와 file tree 모두 없음 | `fail_analysis`로 분기, `FAILED` 상태로 저장 |

#### 6.3.2 입력 데이터 정의

| 입력 | 설명 | 필수 여부 | 비고 |
|---|---|---:|---|
| repository metadata | 레포지토리 기본 정보 | 필수 | full_name, URL, description, primary_language 등 |
| repository snapshot | stars, forks, pushed_at, captured_at | 필수 | Stale 판단 기준 |
| Summary 결과 | 1차 요약의 한계, 프로젝트 개요, 임시 힌트 | 참고용 | Summary의 Claim 목록이 아닌 참고 정보로만 사용. Claim은 `claim_analyzer`가 README에서 직접 추출한다. |
| README text | Claim 추출 기준 | 조건부 필수 | 없으면 `insufficient_evidence` 가능 |
| shallow file tree | 디렉토리/파일 패턴 대조 | 필수에 가까움 | `[확인 필요]` 최소 depth |
| Gitingest 전체 본문 | 파일별 소스 본문 | 조건부 | 없을 경우 제한 분석으로 진행 |
| 주요 설정 파일 텍스트 | package.json, pyproject.toml, pom.xml 등 | 선택 | 기술 스택 후보 식별 |

### 6.4 ContentChunk와 ChunkIndex

Gitingest 전체 본문은 한 번의 LLM 요청으로 처리하기 어려우므로, 파일 경계를 유지하면서 작은 단위로 분할한다.

#### 6.4.1 ContentChunk

파일 본문의 분할 단위이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `chunk_id` | string | 청크 고유 ID. 예: `chunk-001` |
| `file_path` | string | 원본 파일 경로 |
| `content` | string | 파일 본문 중 해당 청크 내용 |
| `start_byte` | integer | 원본 파일 내 시작 위치 |
| `end_byte` | integer | 원본 파일 내 종료 위치 |
| `is_partial` | boolean | 파일이 여러 Chunk로 분할된 경우 true |

#### 6.4.2 ChunkIndex

ContentChunk를 파일 경로와 키워드 기준으로 탐색할 수 있도록 구성하는 인덱스 구조이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `file_path` | string | 파일 경로 |
| `chunk_ids` | string[] | 해당 파일의 Chunk ID 목록 |
| `keywords` | string[] | 파일명·경로·내용에서 추출한 탐색 키워드 |
| `chunk_count` | integer | 청크 수 |

### 6.5 analysis_precheck와 claim_analyzer

#### 6.5.1 analysis_precheck

`analysis_precheck`는 분석을 시작하기 전에 다음을 확인한다.

- 분석 가능한 최소 입력이 갖춰졌는지 (README 또는 file tree 존재 여부)
- AgentHub 분석 범위에 해당하는지 (Agent·MCP·Skill·Eval 관련 가능성)
- 제한 분석인 경우 어떤 입력이 없는지 기록

분석 대상이 아니거나 최소 입력이 없으면 `finalize_analysis`로 분기하고, Claim 추출과 EvidenceTask를 생성하지 않는다.

#### 6.5.2 claim_analyzer

`claim_analyzer`는 README에서 분석 대상 Claim 목록을 추출한다.

**재생성하지 않는 것**: Summary Service가 제공하는 한 줄 요약, README 요약, 프로젝트 목적, 대상 사용자

**추출하는 것**: 레포지토리가 무엇을 제공한다고 주장하는지 — 기능, 통합, 지원 방식에 관한 README의 주요 명제

Summary 결과는 입력 한계, 프로젝트 개요, 임시 Agent 관련성 힌트, 후속 확인 파일 후보를 참고하는 데만 사용한다.

```text
claim_analyzer 책임
→ README에서 검증할 Claim 목록 추출
→ Claim 출처(문단·섹션) 기록
→ Summary 요약문 재생성 금지
```

### 6.6 AnalysisPlan과 EvidenceTask

#### 6.6.1 AnalysisPlan

`analysis_planner`가 생성하는 실행 계획 구조이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `plan_id` | string | 계획 고유 ID |
| `repository_id` | string | 대상 레포지토리 ID |
| `tasks` | EvidenceTask[] | 구성된 Task 목록 |
| `created_at` | string(date-time) | 계획 생성 시각 |

#### 6.6.2 EvidenceTask

관련 Claim을 기능 영역 기준으로 그룹화한 분석 단위이다. `analysis_planner`는 의미 단위를 결정하고, 물리적 요청 분할은 `request_builder`가 담당한다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `task_id` | string | Task 고유 ID |
| `claims` | string[] | 이 Task에서 검증할 Claim 목록 |
| `target_paths` | string[] | 탐색 우선순위 파일·디렉토리 경로 |
| `required` | boolean | true이면 이 Task 실패 시 최종 상태가 `insufficient_evidence` 가능 |
| `status` | string | `PENDING`, `RESOLVED`, `INSUFFICIENT_EVIDENCE` 중 하나 |
| `result` | EvidenceTaskResult | Task 완료 후 채워지는 결과 |

**EvidenceTask 순회 상태 필드** (`AnalysisPlan` 실행 중 Orchestrator가 관리)

| 필드 | 타입 | 설명 |
|---|---|---|
| `current_task_id` | string \| null | 현재 실행 중인 EvidenceTask ID. 실행 전·완료 후에는 null |
| `next_task_id` | string \| null | 다음 실행 예정 EvidenceTask ID. `select_next_task`가 결정. 마지막 Task 완료 시 null |

**EvidenceTask 구성 예시**

```text
Task: MCP 서버 구현 확인  (required: true)
Claims:
  - MCP 서버를 제공한다
  - Tool 등록을 지원한다
  - stdio transport를 지원한다
target_paths: ["src/", "server.py", "mcp/"]
```

`analysis_planner`는 예상 입력 크기를 고려하여 너무 큰 Task는 사전 분리한다.

### 6.7 EvidenceTask 탐색·평가·종료 조건

#### 6.7.1 탐색 흐름

| 단계 | 구성 요소 | 역할 |
|---|---|---|
| 1 | `evidence_scout` | ChunkIndex를 이용해 Task의 `target_paths`와 Claim에 관련된 Chunk 후보 탐색 |
| 2 | `request_builder` | 탐색된 Chunk를 3만 자 제한에 맞게 TaskPart로 분할 |
| 3 | `evidence_evaluator` | 각 TaskPart를 LLM으로 평가 |
| 4 | `task_result_merge` | TaskPart 평가 결과를 하나의 EvidenceTaskResult로 통합 |

#### 6.7.2 task_search_attempt 한도

| 항목 | 내용 |
|---|---|
| 정의 | EvidenceTask 하나에 대한 추가 탐색 반복 횟수 |
| 기본 횟수 | `[확인 필요]` |
| 한도 초과 시 | 현재까지의 근거로 `finalize_task` 실행, Task를 `INSUFFICIENT_EVIDENCE`로 종료 |
| 초과 기록 | `EvidenceTaskResult.search_limit_reached: true`로 표시 |

#### 6.7.3 종료 조건

| 조건 | 처리 |
|---|---|
| 근거 충족 | Task를 `RESOLVED`로 종료 |
| 추가 탐색 가능 + 한도 내 | `evidence_scout`으로 재탐색 |
| 탐색할 새 Chunk 없음 | Task를 `INSUFFICIENT_EVIDENCE`로 종료 |
| `task_search_attempt` 한도 초과 | Task를 `INSUFFICIENT_EVIDENCE`로 종료 |

### 6.8 요청 크기 제한과 TaskPart 분할

#### 6.8.1 Planner와 RequestBuilder 책임 분리

| 구성 요소 | 책임 |
|---|---|
| `analysis_planner` | **의미 단위** Task 구성. 어떤 Claim과 파일 영역을 함께 분석할지 결정 |
| `request_builder` | **물리적 요청 분할**. Task의 의미를 바꾸지 않고 3만 자 제한에 맞게 TaskPart로 분할 |

#### 6.8.2 EvidenceTaskPart

`request_builder`가 생성하는 단일 LLM 요청 단위이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `part_id` | string | TaskPart 고유 ID |
| `task_id` | string | 속하는 EvidenceTask ID |
| `chunks` | string[] | 포함된 Chunk ID 목록 |
| `char_count` | integer | 최종 LLM 입력 길이 (3만 자 이하 보장) |

#### 6.8.3 ClaimVerdict

Claim별 판정 결과 타입이다. `EvidenceTaskResult.claim_verdicts` 배열의 원소 타입.

| 필드 | 타입 | 설명 |
|---|---|---|
| `claim_id` | string | 판정 대상 Claim ID |
| `verdict` | string enum | 판정 결과. 아래 enum 참조 |
| `reason` | string | 판정 근거 설명 |
| `evidence_signal_ids` | string[] | 이 판정을 뒷받침하는 EvidenceSignal ID 목록 |
| `limitations` | string[] | 이 Claim에 대한 분석 한계 메시지 |

**verdict enum**

| 값 | 의미 |
|---|---|
| `SUPPORTED` | 정적 근거가 Claim을 뒷받침함 |
| `PARTIALLY_SUPPORTED` | 일부 근거만 확인됨 |
| `CONTRADICTED` | 정적 근거가 Claim과 상충함 |
| `NOT_FOUND` | 관련 근거를 탐색했지만 찾지 못함 |
| `INSUFFICIENT_EVIDENCE` | 탐색 자체가 제한되어 판정 불가 |

#### 6.8.4 EvidenceTaskResult

Task 평가가 완료된 후 채워지는 결과 구조이다. 여러 TaskPart 평가 결과를 통합한 최종 Task 결과를 담는다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `task_id` | string | 대상 EvidenceTask ID |
| `status` | string | `RESOLVED` 또는 `INSUFFICIENT_EVIDENCE` |
| `claim_verdicts` | ClaimVerdict[] | Claim별 판정 결과. 위 ClaimVerdict 타입 참조 |
| `evidence_signal_ids` | string[] | 이 Task에서 확인된 근거 신호 ID 전체 목록 |
| `search_limit_reached` | boolean | `task_search_attempt` 한도 초과 여부 |
| `limitations` | string[] | 이 Task의 분석 한계 메시지 |

### 6.9 결과 통합 및 부분 성공 상태

#### 6.9.1 repository_synthesizer

모든 EvidenceTask 결과를 단일 분석 결과로 통합한다.

- 기능·기술 스택·아키텍처 요약
- Claim별 최종 판정 (evidence_signal과 연결)
- Risk 후보 진단
- 부분 성공 여부 결정

불충분한 Task의 결과는 숨기지 않고 `analysis_limitations`에 포함한다.

#### 6.9.2 부분 성공 상태 결정 규칙

| 상태 | 조건 |
|---|---|
| `completed` | `required: true`인 EvidenceTask가 모두 `RESOLVED`로 종료됨 |
| `completed_with_limitations` | `required: true` Task는 모두 판정됐지만 일부 선택 Task 또는 부가 Claim의 근거가 부족함 |
| `insufficient_evidence` | `required: true` Task 중 하나 이상이 `INSUFFICIENT_EVIDENCE`로 종료되어 핵심 결과를 신뢰하기 어려움 |
| `failed` | 입력 획득, 실행, 파싱 등 시스템 실패 |

### 6.10 Quality Gate와 보완 횟수

#### 6.10.1 검증 항목

Quality Gate는 다음을 확인한다.

- 출력 JSON 형식이 스키마를 충족하는지
- 필수 Task의 근거가 누락된 Claim이 있는지
- Claim–Evidence 연결 오류가 있는지

#### 6.10.2 보완 경로 및 오류 등급

Quality Gate는 문제를 **Warning**과 **Critical Error**로 구분한다.

**Warning** — limitations에 기록 후 저장 허용

| 문제 유형 | 보완 방식 |
|---|---|
| 출력 형식 문제 (파싱 가능한 수준) | `result_repair`: 형식만 보완하고 `finalize_analysis`로 복귀 |
| 특정 Task 근거 누락 (선택 Task) | `targeted_evidence_repair` → `evidence_scout` → `request_builder` → `evidence_evaluator` → `task_result_merge` → `finalize_task` 순으로 재탐색 수행 |
| 보완 한도 초과 | 한계를 `analysis_limitations`에 포함하고 `persist_analysis`로 진행 |

**Critical Error** — 정상 결과 저장 차단. `critical_error_handler` → **`persist_failure`**(실패 기록 저장)로 분기

`persist_failure`는 `persist_analysis`와 별도 경로로 실패 이유(`error_message`)와 `failed` 상태를 `RepositoryAnalysisRecord`에 기록한다. AnalysisResult 본체는 저장하지 않는다.

| Critical Error | 처리 방식 |
|---|---|
| JSON Schema 파싱 불가 | `persist_failure` 호출. `failed` 상태 기록 |
| 존재하지 않는 claim_id / chunk_id 참조 | `persist_failure` 호출. 오류 원인을 `error_message`에 기록 |
| 필수 Task 결과 누락 (`required: true` Task의 result가 없음) | `persist_failure` 호출. `failed` 상태 기록 |
| 근거와 반대되는 판정 (SUPPORTED 판정인데 근거 신호가 CONTRADICTED를 지시) | `persist_failure` 호출. 오류 원인 기록 |
| 필수 Task가 INSUFFICIENT_EVIDENCE인데 `completed` 상태로 반환 | `persist_failure` 호출. 상태를 `insufficient_evidence`로 강제 변경 후 재검토 |

#### 6.10.3 quality_repair_attempt 한도

| 항목 | 내용 |
|---|---|
| 정의 | 전체 분석 결과 생성 후 Quality Gate 수준의 보완 반복 횟수 |
| 기본 횟수 | `[확인 필요]` |
| 적용 범위 | `result_repair`와 `targeted_evidence_repair` 합산 횟수 |
| 한도 초과 시 | 보완 제한 사실을 `analysis_limitations`에 포함하고 저장 |

#### 6.10.4 QualityRepairState

Quality Gate가 보완 상태를 추적하는 내부 구조이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `repair_attempt` | integer | 현재까지 시도한 보완 횟수 |
| `last_repair_type` | string | `result_repair` 또는 `targeted_evidence_repair` |
| `limit_reached` | boolean | `quality_repair_attempt` 한도 초과 여부 |

### 6.11 노드 책임 요약

| 노드 | 책임 |
|---|---|
| `claim_analyzer` | README에서 검증할 Claim 목록(`AnalysisClaim[]`) 추출 |
| `analysis_planner` | Claim을 기능 영역 기준으로 그룹화하여 `EvidenceTask[]` 생성 |
| `evidence_scout` | ChunkIndex를 이용해 Task의 `target_paths`와 Claim에 관련된 Chunk 후보 탐색 |
| `request_builder` | 탐색된 Chunk를 3만 자 제한에 맞게 `EvidenceTaskPart[]`로 분할 |
| `evidence_evaluator` | 각 TaskPart를 LLM으로 평가하여 `EvidenceSignal[]`과 `ClaimVerdict[]` 초안 생성 |
| `task_result_merge` | TaskPart 평가 결과를 하나의 `EvidenceTaskResult`로 통합 |
| `finalize_task` | Task 상태(`RESOLVED` 또는 `INSUFFICIENT_EVIDENCE`)를 확정 |
| `select_next_task` | 미완료 Task 중 다음 실행 Task를 선택하고 `next_task_id` 결정 |
| `repository_synthesizer` | 모든 EvidenceTask 결과를 통합하여 기능·기술 스택·Claim 판정·부분 성공 여부 결정 |
| `risk_and_followup` | Risk 후보(`RiskSignal[]`)와 팔로우업 가이드(`follow_up_guide`) 생성 |
| `finalize_analysis` | 최종 분석 상태와 `AnalysisResult` JSON 구성 |
| `result_repair` | Quality Gate Warning 수준의 형식 문제 보완 후 `finalize_analysis`로 복귀 |
| `targeted_evidence_repair` | 선택 Task 근거 부족 시 해당 Task만 재탐색 흐름 시작 |
| `critical_error_handler` | Critical Error 감지 시 `persist_failure`로 실패 기록 저장 |

### 6.12 출력 데이터

**LLM 출력 (`AnalysisResult`)** — §7.2에서 스키마 정의

| 필드 그룹 | 포함 필드 | 설명 |
|---|---|---|
| 분석 상태 | `analysis_status` | LLM이 반환하는 최종 분석 상태 |
| 분석 내용 | `agent_type`, `tech_stack_summary`, `analysis_claims`, `evidence_signals`, `evidence_task_results`, `risk_signals`, `follow_up_guide`, `analysis_limitations` | 분석 결과 본체 |

**Backend 저장 (`RepositoryAnalysisRecord`)** — §7.3에서 스키마 정의

| 저장 위치 | 주요 필드 | 설명 |
|---|---|---|
| `repository_analyses` | `status`, `analysis_started_at`, `analysis_completed_at`, `error_message` | 실행 단위의 상태·시각·오류 정보. Backend/Orchestrator가 관리 |
| `analysis_claims` | `claim_id`, `claim_text`, `source_path`, `source_section`, `confidence`, `evidence_signal_ids` | README에서 추출한 Claim |
| `evidence_signals` | `signal_id`, `signal_type`, `path`, `chunk_id`, `line_start`, `line_end`, `content_excerpt`, `content_hash`, `summary`, `confidence` | Claim과 연결 가능한 정적 신호 |
| `risk_signals` | `risk_type`, `summary`, `severity` | 유지보수, 문서 부족, activity 저하 등 Risk 후보 |

사용자 화면에서는 내부 필드명을 그대로 노출하지 않는다.

| 내부 필드 | 사용자 표시명 | 표시 원칙 |
|---|---|---|
| `analysis_claims` | README 주장 | README에서 추출한 주장임을 표시하고 구현 검증 완료로 표현하지 않는다. |
| `evidence_signals` | 관련 구현 근거 또는 구현 흔적 | 검증 완료 증거가 아니라 정적 입력에서 확인한 근거 후보로 표시한다. |
| `risk_signals` | 미확인·주의사항 | 확정 위험 판정이 아니라 추가 확인이 필요한 항목으로 표시한다. |
| `follow_up_guide` | 다음 확인 순서 | 분석 결과를 확정 결론으로 보완하기 위해 사용자가 확인할 파일, 문서, 질문을 안내한다. |

### 6.13 하지 않는 일

Analysis Agent는 다음을 수행하지 않는다.

- 전체 소스코드의 완전한 구조 분석
- 실제 실행, 테스트, benchmark 수행
- 런타임 trace 수집
- 모든 언어별 AST 분석
- 취약점 여부에 대한 확정 판정
- 성능, 확장성, 운영 안정성에 대한 단정
- 커뮤니티 피드백을 자동 분석 결과에 혼합
- Summary Service가 생성한 요약문, 프로젝트 목적, 대상 사용자 재생성

### 6.14 Analysis 상태

상태 관리 **주체**에 따라 두 그룹으로 구분한다.

**Backend / Orchestrator 관리 상태** — LLM이 직접 반환하지 않음

| 상태 | 의미 | UI 표시 방향 |
|---|---|---|
| `not_requested` | 분석 요청 전 | 상세 분석 대기 |
| `queued` | 큐에 등록됨 | 비동기 분석 대기 중 |
| `running` | 분석 실행 중 | 분석 진행 중 |
| `failed` | 입력 획득·실행·파싱 등 시스템 실패 | 분석 실패 및 재분석 안내 |
| `reanalysis_needed` | snapshot 변경 등으로 기존 결과가 오래됨 | 새 업데이트 이후 미분석 경고 |

**LLM 최종 분석 상태** — LLM이 분석 결과로 직접 반환할 수 있는 값

| 상태 | 의미 | UI 표시 방향 |
|---|---|---|
| `completed` | `required` EvidenceTask가 모두 `RESOLVED`로 판정됨 | 정적 신호 기반 분석 결과 표시 |
| `completed_with_limitations` | 필수 Task 판정됐으나 일부 선택 Task 또는 부가 Claim 근거 부족 | 분석 결과 표시, 한계 섹션 함께 표시 |
| `insufficient_evidence` | 핵심 Claim 또는 필수 Task를 판정할 수 없음 | 근거 신호가 부족함을 경고 |
| `uncertain_classification` | 대표 유형 분류가 불확실 | 분류 불확실 상태 표시 |

---

## 7. 2차 Analysis JSON Schema 초안

LLM 출력 스키마(`AnalysisResult`)와 Backend 저장 스키마(`RepositoryAnalysisRecord`)를 분리한다. LLM은 분석 내용(`AnalysisResult`)만 반환하며, 실행 상태·시각·오류 정보는 Backend/Orchestrator가 `RepositoryAnalysisRecord`에 기록한다.

### 7.1 AnalysisResult 필드 정의 (LLM 출력)

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `analysis_status` | string enum | No | LLM이 반환하는 최종 분석 상태 | `completed` |
| `agent_type` | string enum | Yes | MVP 단일 대표 유형 후보 | `MCP` |
| `tech_stack_summary` | LocalizedText | Yes | 기술 스택 요약 후보 | `{ "ko": "Python 기반", "en": "Python-based" }` |
| `analysis_claims` | AnalysisClaim[] | Yes | README Claim 목록 | — |
| `evidence_signals` | EvidenceSignal[] | Yes | 정적 신호 목록 | — |
| `evidence_task_results` | EvidenceTaskResult[] | **No** | EvidenceTask별 판정 결과. ClaimVerdict 포함. 필수 필드 | — |
| `risk_signals` | RiskSignal[] | Yes | Risk 후보 목록 | — |
| `follow_up_guide` | LocalizedText | Yes | 팔로우업 시작 가이드 | `{ "ko": "examples부터 확인", "en": "Start with examples" }` |
| `analysis_limitations` | object | Yes | 분석 한계 | — |

### 7.1-B RepositoryAnalysisRecord 필드 정의 (Backend 저장)

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `status` | string enum | No | Backend/Orchestrator 관리 상태 전체 범위 포함 | `running` |
| `analysis_started_at` | string(date-time) | No | 분석 시작 시각 | `2026-06-12T10:35:00Z` |
| `analysis_completed_at` | string(date-time) | Yes | 분석 완료 시각 | `2026-06-12T10:36:00Z` |
| `error_message` | string | Yes | 실패/오류 메시지 | `LLM response parse failed` |
| `analysis_result` | AnalysisResult | Yes | LLM 출력 본체. 성공 시 저장 | — |

### 7.2 AnalysisResult JSON Schema (LLM 출력)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/analysis-result.schema.json",
  "title": "AnalysisResult",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "analysis_status",
    "agent_type",
    "tech_stack_summary",
    "analysis_claims",
    "evidence_signals",
    "evidence_task_results",
    "risk_signals",
    "follow_up_guide",
    "analysis_limitations"
  ],
  "properties": {
    "analysis_status": {
      "type": "string",
      "enum": [
        "completed",
        "completed_with_limitations",
        "insufficient_evidence",
        "uncertain_classification"
      ],
      "description": "Nullable: No. LLM이 직접 반환하는 최종 분석 상태. not_requested/queued/running/failed/reanalysis_needed는 Backend/Orchestrator가 관리하며 LLM 출력에 포함하지 않는다. completed_with_limitations는 required Task가 모두 판정됐지만 일부 선택 Task 또는 부가 Claim의 근거가 부족한 부분 성공 상태이다.",
      "examples": ["completed"]
    },
    "agent_type": {
      "type": ["string", "null"],
      "enum": [
        "MCP",
        "Skill",
        "Eval",
        "ToolUse",
        "Framework",
        "Other",
        "Unknown",
        null
      ],
      "description": "Nullable: Yes. MVP 단일 대표 Agent 유형 후보. 유형 체계는 [확인 필요].",
      "examples": ["eval_harness"]
    },
    "tech_stack_summary": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 정적 설정 파일과 README 기준 기술 스택 요약 후보.",
      "examples": [
        { "ko": "Python 기반이며 pyproject.toml이 확인된다.", "en": "It appears Python-based and includes pyproject.toml." }
      ]
    },
    "analysis_claims": {
      "anyOf": [
        {
          "type": "array",
          "items": { "$ref": "#/$defs/AnalysisClaim" },
          "maxItems": 12
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. README에서 추출한 주요 Claim 목록.",
      "examples": [
        [
          {
            "claim_text": "Provides examples for building tool-using agents.",
            "source": "README",
            "confidence": 0.74,
            "evidence_signal_ids": ["ev-001"]
          }
        ]
      ]
    },
    "evidence_signals": {
      "anyOf": [
        {
          "type": "array",
          "items": { "$ref": "#/$defs/EvidenceSignal" },
          "maxItems": 30
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. Claim과 대조 가능한 정적 파일/디렉토리/설정 신호. chunk_id·위치·원문 발췌를 포함하여 Human 또는 LLM Judge가 원문 근거를 재확인할 수 있다.",
      "examples": [
        [
          {
            "signal_id": "ev-001",
            "signal_type": "file_content",
            "path": "examples/basic_agent.py",
            "chunk_id": "chunk-007",
            "line_start": 12,
            "line_end": 28,
            "content_excerpt": "def register_tool(name, handler):\n    ...",
            "content_hash": "sha256:a1b2c3d4",
            "summary": "Tool registration function found in basic_agent.py.",
            "confidence": 0.82
          }
        ]
      ]
    },
    "evidence_task_results": {
      "type": "array",
      "items": { "$ref": "#/$defs/EvidenceTaskResult" },
      "description": "Nullable: No. EvidenceTask별 판정 결과 목록. ClaimVerdict를 포함하여 판정 근거를 추적 가능하다. 필수 필드."
    },
    "risk_signals": {
      "anyOf": [
        {
          "type": "array",
          "items": { "$ref": "#/$defs/RiskSignal" },
          "maxItems": 12
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 정적 입력에서 보이는 Risk 후보. 확정 판정이 아니다."
    },

    "follow_up_guide": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 사용자가 원본 레포지토리를 확인할 때의 시작 가이드.",
      "examples": [
        { "ko": "먼저 README의 Quickstart와 examples 디렉토리를 확인한다.", "en": "Start with the README Quickstart and the examples directory." }
      ]
    },
    "analysis_limitations": {
      "anyOf": [
        { "$ref": "#/$defs/AnalysisLimitations" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 분석의 입력상 한계와 주의점.",
      "examples": [
        {
          "missing_inputs": ["full source tree"],
          "truncated_inputs": [],
          "notes": ["정적 파일명과 설정 파일 신호를 기준으로 한 후보 분석이다."]
        }
      ]
    }
  },
  "$defs": {
    "LocalizedText": {
      "type": "object",
      "additionalProperties": false,
      "required": ["ko", "en"],
      "properties": {
        "ko": { "type": "string", "examples": ["먼저 examples 디렉토리를 확인한다."] },
        "en": { "type": "string", "examples": ["Start with the examples directory."] }
      }
    },
    "AnalysisClaim": {
      "type": "object",
      "additionalProperties": false,
      "required": ["claim_id", "claim_text", "confidence", "evidence_signal_ids"],
      "description": "claim_analyzer가 출력하는 Claim 타입. claim_id는 ClaimVerdict.claim_id와 연결된다.",
      "properties": {
        "claim_id": {
          "type": "string",
          "description": "Claim 고유 ID. ClaimVerdict.claim_id와 1:1 매핑.",
          "examples": ["claim-001"]
        },
        "claim_text": {
          "type": "string",
          "description": "README 또는 문서에서 추출한 Claim 본문.",
          "examples": ["Provides a tool-use framework for agents."]
        },
        "source_path": {
          "type": ["string", "null"],
          "description": "Claim 출처 파일 경로. 대부분 README.md.",
          "examples": ["README.md"]
        },
        "source_section": {
          "type": ["string", "null"],
          "description": "Claim이 포함된 문단·섹션 제목.",
          "examples": ["## Features"]
        },
        "confidence": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "description": "LLM이 산출한 Claim 추출 신뢰도. 사용자에게 절대적 확률처럼 표시하지 않는다.",
          "examples": [0.74]
        },
        "evidence_signal_ids": {
          "type": "array",
          "items": { "type": "string" },
          "description": "연결되는 EvidenceSignal의 signal_id 목록. DB 저장 시 FK 구조로 변환 가능. [추정]",
          "examples": [["ev-001", "ev-002"]]
        }
      }
    },
    "EvidenceSignal": {
      "type": "object",
      "additionalProperties": false,
      "required": ["signal_id", "signal_type", "summary", "confidence"],
      "properties": {
        "signal_id": {
          "type": "string",
          "description": "LLM 출력 내 임시 신호 ID. DB 저장 시 evidence_id로 대체 가능. [추정]",
          "examples": ["ev-001"]
        },
        "signal_type": {
          "type": "string",
          "enum": [
            "file_path",
            "file_content",
            "directory_pattern",
            "config_file",
            "dependency",
            "topic",
            "metadata",
            "keyword",
            "other"
          ],
          "description": "정적 신호 유형. file_content는 chunk 기반 본문 근거. 세부 enum은 [확인 필요].",
          "examples": ["file_content"]
        },
        "path": {
          "type": ["string", "null"],
          "description": "관련 파일 또는 디렉토리 경로. metadata/topic 기반 신호는 null 가능.",
          "examples": ["src/tools.py"]
        },
        "chunk_id": {
          "type": ["string", "null"],
          "description": "근거가 포함된 ContentChunk ID. signal_type=file_content이면 조건부 필수.",
          "examples": ["chunk-007"]
        },
        "line_start": {
          "type": ["integer", "null"],
          "description": "근거 시작 라인 번호 (1-indexed). signal_type=file_content이면 조건부 필수.",
          "examples": [12]
        },
        "line_end": {
          "type": ["integer", "null"],
          "description": "근거 종료 라인 번호 (1-indexed, inclusive). signal_type=file_content이면 조건부 필수.",
          "examples": [28]
        },
        "content_excerpt": {
          "type": ["string", "null"],
          "description": "Human 또는 LLM Judge가 원문 근거를 재확인할 수 있도록 포함하는 원문 발췌. 최대 500자 권장. signal_type=file_content이면 조건부 필수.",
          "examples": ["def register_tool(name, handler):\n    ..."]
        },
        "content_hash": {
          "type": ["string", "null"],
          "description": "원문 발췌의 SHA-256 해시. signal_type=file_content이면 조건부 필수.",
          "examples": ["sha256:a1b2c3d4e5f6..."]
        },
        "summary": {
          "type": "string",
          "description": "신호 요약. 실제 동작 단정이 아니라 확인 가능한 정적 패턴 중심으로 작성.",
          "examples": ["Tool registration function found in src/tools.py."]
        },
        "confidence": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "description": "정적 신호와 Claim의 관련성 신뢰도. 사용자에게 절대적 확률처럼 표시하지 않는다.",
          "examples": [0.82]
        }
      },
      "if": { "properties": { "signal_type": { "const": "file_content" } }, "required": ["signal_type"] },
      "then": { 
        "required": ["chunk_id", "line_start", "line_end", "content_excerpt", "content_hash"],
        "properties": {
          "chunk_id": { "type": "string" },
          "line_start": { "type": "integer" },
          "line_end": { "type": "integer" },
          "content_excerpt": { "type": "string" },
          "content_hash": { "type": "string" }
        }
      }
    },
    "ClaimVerdict": {
      "type": "object",
      "additionalProperties": false,
      "required": ["claim_id", "verdict", "reason", "evidence_signal_ids", "limitations"],
      "properties": {
        "claim_id": {
          "type": "string",
          "description": "판정 대상 Claim ID.",
          "examples": ["claim-001"]
        },
        "verdict": {
          "type": "string",
          "enum": [
            "SUPPORTED",
            "PARTIALLY_SUPPORTED",
            "CONTRADICTED",
            "NOT_FOUND",
            "INSUFFICIENT_EVIDENCE"
          ],
          "description": "Claim 판정 결과. SUPPORTED=근거 확인, PARTIALLY_SUPPORTED=일부 근거, CONTRADICTED=근거와 상충, NOT_FOUND=탐색 후 미발견, INSUFFICIENT_EVIDENCE=탐색 제한으로 판정 불가.",
          "examples": ["SUPPORTED"]
        },
        "reason": {
          "type": "string",
          "description": "판정 근거 설명. 정적 신호 ID 또는 근거 발췌를 참조한다.",
          "examples": ["ev-001의 register_tool 함수가 MCP tool 등록 Claim을 뒷받침한다."]
        },
        "evidence_signal_ids": {
          "type": "array",
          "items": { "type": "string" },
          "description": "이 판정을 뒷받침하는 EvidenceSignal ID 목록.",
          "examples": [["ev-001", "ev-002"]]
        },
        "limitations": {
          "type": "array",
          "items": { "type": "string" },
          "description": "이 Claim 판정의 분석 한계 메시지.",
          "examples": [["전체 소스 본문이 없어 구현 완전성을 확인하지 못함"]]
        }
      }
    },
    "EvidenceTaskResult": {
      "type": "object",
      "additionalProperties": false,
      "required": ["task_id", "status", "claim_verdicts", "evidence_signal_ids", "search_limit_reached", "limitations"],
      "properties": {
        "task_id": {
          "type": "string",
          "description": "대상 EvidenceTask ID.",
          "examples": ["task-001"]
        },
        "status": {
          "type": "string",
          "enum": ["RESOLVED", "INSUFFICIENT_EVIDENCE"],
          "description": "Task 최종 상태.",
          "examples": ["RESOLVED"]
        },
        "claim_verdicts": {
          "type": "array",
          "items": { "$ref": "#/$defs/ClaimVerdict" },
          "description": "이 Task에 포함된 Claim별 판정 결과 목록."
        },
        "evidence_signal_ids": {
          "type": "array",
          "items": { "type": "string" },
          "description": "이 Task에서 확인된 EvidenceSignal ID 전체 목록.",
          "examples": [["ev-001", "ev-002"]]
        },
        "search_limit_reached": {
          "type": "boolean",
          "description": "task_search_attempt 한도 초과 여부.",
          "examples": [false]
        },
        "limitations": {
          "type": "array",
          "items": { "type": "string" },
          "description": "이 Task의 분석 한계 메시지.",
          "examples": [["mcp/ 디렉토리 본문을 수집하지 못함"]]
        }
      }
    },
    "RiskSignal": {
      "type": "object",
      "additionalProperties": false,
      "required": ["risk_type", "summary", "severity", "evidence_signal_ids"],
      "properties": {
        "risk_type": {
          "type": "string",
          "enum": [
            "low_activity",
            "archived_or_readonly",
            "missing_readme",
            "unclear_license",
            "deprecated_dependency_hint",
            "insufficient_examples",
            "unclear_scope",
            "other"
          ],
          "description": "Risk 후보 유형. 세부 기준은 [확인 필요].",
          "examples": ["low_activity"]
        },
        "summary": {
          "type": "string",
          "description": "Risk 후보 설명. 단정 표현을 피하고 후속 확인이 필요한 이유를 작성.",
          "examples": ["최근 pushed_at이 오래되어 유지보수 상태 확인이 필요하다."]
        },
        "severity": {
          "type": "string",
          "enum": ["Critical", "Major", "Minor", "Suggestion"],
          "description": "Risk 후보의 표시 우선순위. 심각도 기준은 [확인 필요].",
          "examples": ["Minor"]
        },
        "evidence_signal_ids": {
          "type": "array",
          "items": { "type": "string" },
          "description": "Risk 후보와 연결되는 evidence signal ID 목록.",
          "examples": [["ev-003"]]
        }
      }
    },
    "AnalysisLimitations": {
      "type": "object",
      "additionalProperties": false,
      "required": ["missing_inputs", "truncated_inputs", "notes"],
      "properties": {
        "missing_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "누락된 분석 입력.",
          "examples": [["README", "package manifest"]]
        },
        "truncated_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "일부만 사용한 입력.",
          "examples": [["README"]]
        },
        "notes": {
          "type": "array",
          "items": { "type": "string" },
          "description": "분석 해석 시 주의사항.",
          "examples": [["정적 파일/디렉토리 신호 기반 후보 분석이며 실제 실행 결과가 아니다."]]
        }
      }
    }
  }
}
```

### 7.3 RepositoryAnalysisRecord JSON Schema (Backend 저장)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/repository-analysis-record.schema.json",
  "title": "RepositoryAnalysisRecord",
  "type": "object",
  "additionalProperties": false,
  "required": ["status", "analysis_started_at"],
  "properties": {
    "status": {
      "type": "string",
      "enum": [
        "not_requested",
        "queued",
        "running",
        "completed",
        "completed_with_limitations",
        "insufficient_evidence",
        "uncertain_classification",
        "failed",
        "reanalysis_needed"
      ],
      "description": "Nullable: No. Backend/Orchestrator가 관리하는 전체 상태 범위. LLM 반환 상태(completed 등)는 persist_analysis 시 이 필드에 기록된다."
    },
    "analysis_started_at": {
      "type": "string",
      "format": "date-time",
      "description": "Nullable: No. 분석 시작 시각."
    },
    "analysis_completed_at": {
      "type": ["string", "null"],
      "format": "date-time",
      "description": "Nullable: Yes. 분석 완료 시각. queued/running/failed 상태에서는 null."
    },
    "error_message": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. failed 상태 또는 Critical Error 발생 시 오류 원인 메시지."
    },
    "analysis_result": {
      "anyOf": [
        { "$ref": "https://agenthub.local/schemas/analysis-result.schema.json" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. LLM이 반환한 AnalysisResult 본체. persist_failure 경로에서는 null."
    }
  },
  "allOf": [
    {
      "if": {
        "properties": {
          "status": {
            "enum": [
              "completed",
              "completed_with_limitations",
              "insufficient_evidence",
              "uncertain_classification"
            ]
          }
        }
      },
      "then": {
        "required": ["analysis_completed_at", "analysis_result"],
        "properties": {
          "analysis_completed_at": {
            "type": "string",
            "format": "date-time"
          },
          "analysis_result": {
            "type": "object"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "status": { "const": "failed" }
        }
      },
      "then": {
        "required": ["error_message", "analysis_result"],
        "properties": {
          "error_message": {
            "type": "string"
          },
          "analysis_result": {
            "type": "null"
          }
        }
      }
    }
  ]
}
```

### 7.4 중간 출력 타입 계약 정의

각 분석 노드 간에 주고받는 중간 메시지의 데이터 구조 규격을 정의한다.

#### 7.4.1 TaskPartEvaluationResult (evidence_evaluator 출력)

`evidence_evaluator`가 개별 TaskPart(Chunk 묶음)를 분석한 뒤 반환하는 중간 규격이다.

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `task_id` | string | No | 대상 EvidenceTask ID | `"task-001"` |
| `part_id` | string | No | Task 내에서 해당 파트(Chunk 묶음)의 순번 ID | `"part-001"` |
| `evidence_signals` | EvidenceSignal[] | No | 해당 파트 본문 분석 중 수집된 증거 신호들 | — |
| `partial_claim_verdicts` | ClaimVerdict[] | No | 해당 파트의 증거를 근거로 한 Claim 판정 초안 | — |

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/task-part-evaluation-result.schema.json",
  "title": "TaskPartEvaluationResult",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "task_id",
    "part_id",
    "evidence_signals",
    "partial_claim_verdicts"
  ],
  "properties": {
    "task_id": {
      "type": "string",
      "description": "대상 EvidenceTask ID."
    },
    "part_id": {
      "type": "string",
      "description": "TaskPart ID."
    },
    "evidence_signals": {
      "type": "array",
      "items": {
        "$ref": "https://agenthub.local/schemas/analysis-result.schema.json#/$defs/EvidenceSignal"
      },
      "description": "이 파트에서 발견된 EvidenceSignal 목록."
    },
    "partial_claim_verdicts": {
      "type": "array",
      "items": {
        "$ref": "https://agenthub.local/schemas/analysis-result.schema.json#/$defs/ClaimVerdict"
      },
      "description": "이 파트에 대한 ClaimVerdict 목록."
    }
  }
}
```

#### 7.4.2 AnalysisSynthesis (repository_synthesizer 출력)

`repository_synthesizer`가 전체 EvidenceTask 결과를 통합하고 최종 상태 및 유형 분류 등을 수집한 중간 결과물이다.

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `analysis_status` | string enum | No | 최종 완료 계열 상태 결정 | `"completed"` |
| `agent_type` | string enum | Yes | 대표 유형 후보 | `"MCP"` |
| `tech_stack_summary` | LocalizedText | Yes | 기술 스택 다국어 요약 | `{"ko": "Python 기반", "en": "Python-based"}` |
| `evidence_task_results` | EvidenceTaskResult[] | No | Task별 최종 병합 판정 목록 | — |

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/analysis-synthesis.schema.json",
  "title": "AnalysisSynthesis",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "analysis_status",
    "agent_type",
    "tech_stack_summary",
    "evidence_task_results"
  ],
  "properties": {
    "analysis_status": {
      "type": "string",
      "enum": [
        "completed",
        "completed_with_limitations",
        "insufficient_evidence",
        "uncertain_classification"
      ]
    },
    "agent_type": {
      "type": ["string", "null"],
      "enum": [
        "MCP",
        "Skill",
        "Eval",
        "ToolUse",
        "Framework",
        "Other",
        "Unknown",
        null
      ]
    },
    "tech_stack_summary": {
      "anyOf": [
        { "$ref": "https://agenthub.local/schemas/analysis-result.schema.json#/$defs/LocalizedText" },
        { "type": "null" }
      ]
    },
    "evidence_task_results": {
      "type": "array",
      "items": {
        "$ref": "https://agenthub.local/schemas/analysis-result.schema.json#/$defs/EvidenceTaskResult"
      }
    }
  }
}
```

#### 7.4.3 RiskAndFollowup (risk_and_followup 출력)

`risk_and_followup` 노드가 레포지토리의 위험 요인과 팔로우업 가이드를 도출한 중간 규격이다.

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `risk_signals` | RiskSignal[] | No | Risk 요인 목록 | — |
| `follow_up_guide` | LocalizedText | Yes | 팔로우업 가이드 다국어 정보 | — |

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/risk-and-followup.schema.json",
  "title": "RiskAndFollowup",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "risk_signals",
    "follow_up_guide"
  ],
  "properties": {
    "risk_signals": {
      "type": "array",
      "items": {
        "$ref": "https://agenthub.local/schemas/analysis-result.schema.json#/$defs/RiskSignal"
      }
    },
    "follow_up_guide": {
      "anyOf": [
        { "$ref": "https://agenthub.local/schemas/analysis-result.schema.json#/$defs/LocalizedText" },
        { "type": "null" }
      ]
    }
  }
}
```

---

## 8. 2차 Analysis Prompt 초안

Analysis Agent의 Prompt는 노드별로 분리한다. 각 노드 Prompt는 해당 노드의 **입력**과 **출력**을 명시한다.

### 8.1 claim_analyzer Prompt

**역할**: README에서 검증 대상 Claim 목록을 추출한다.

**입력**: `readme_text`, `repository_metadata_json`, `summary_result_json`(참고용)

**출력**: AnalysisClaim 배열 (`claim_id`, `claim_text`, `source_path`, `source_section`, `confidence`, `evidence_signal_ids`)

```text
System:
You are AgentHub claim_analyzer.
Extract verifiable claims from the provided README text.
Do not copy claims from the Summary result; use it only as context.
Do not regenerate one_line_summary, readme_summary, project_purpose, or target_users.
For each claim, record claim_id, claim_text, source_path (e.g. "README.md"), source_section, confidence (0-1), and evidence_signal_ids (empty array at this stage).
Return JSON only.

User:
README text:
{{readme_text}}

Summary result (context only):
{{repository_summary_json}}

Extract README claims as a JSON array matching the AnalysisClaim schema:
{ claim_id, claim_text, source_path, source_section, confidence, evidence_signal_ids }.
```

### 8.2 analysis_planner Prompt

**역할**: Claim 목록을 기능 영역 기준으로 그룹화하여 EvidenceTask 계획을 생성한다.

**입력**: `claims_json`, `shallow_file_tree_json`, `chunk_index_json`

**출력**: AnalysisPlan (`plan_id`, `tasks[]`)

```text
System:
You are AgentHub analysis_planner.
Group the provided claims into EvidenceTask units by functional area.
For each task, set task_id, claims[], target_paths[], and required (boolean).
Do not split tasks by physical request size; that is request_builder's responsibility.
Return JSON only.

User:
Claims:
{{claims_json}}

Shallow file tree:
{{shallow_file_tree_json}}

Chunk index summary:
{{chunk_index_json}}

Generate an AnalysisPlan JSON object.
```

### 8.3 evidence_evaluator Prompt

**역할**: 단일 TaskPart(Chunk 묶음)를 평가하여 Claim별 근거 신호와 ClaimVerdict 초안을 생성한다.

**입력**: `task_id`, `claims_json`, `chunks_content` (3만 자 이하)

**출력**: TaskPart 평가 결과 (`task_id`, `part_id`, `evidence_signals[]`, `partial_claim_verdicts[]`)

```text
System:
You are AgentHub evidence_evaluator.
Evaluate the provided file chunks against the given claims.
For each claim, produce a partial ClaimVerdict with verdict, reason, evidence_signal_ids, and limitations.
For each evidence signal found, include chunk_id, line_start, line_end, content_excerpt, content_hash.
Do not claim runtime behavior. Use only the provided chunk content.
Return JSON only.

User:
Task ID: {{task_id}}
Part ID: {{part_id}}

Claims to evaluate:
{{claims_json}}

File chunk content:
{{chunks_content}}

Generate a TaskPart evaluation result JSON.
```

### 8.4 repository_synthesizer Prompt

**역할**: 모든 EvidenceTask 결과를 통합하여 최종 분석 결과를 생성한다.

**입력**: `evidence_task_results_json`, `repository_metadata_json`, `repository_summary_json` (참고용)

**출력**: `AnalysisSynthesis` JSON (`analysis_status`, `agent_type`, `tech_stack_summary`, `evidence_task_results`)

```text
System:
You are AgentHub repository_synthesizer.
Integrate all EvidenceTask results into a single AnalysisSynthesis JSON.
Determine analysis_status based on required task outcomes:
  - completed: all required tasks RESOLVED
  - completed_with_limitations: required tasks resolved but some optional tasks or claims lack evidence
  - insufficient_evidence: one or more required tasks are INSUFFICIENT_EVIDENCE
  - uncertain_classification: agent type cannot be confidently determined
Do not use not_requested, queued, running, failed, or reanalysis_needed; those are managed by Backend/Orchestrator.
Return JSON only.

User:
Evidence task results:
{{evidence_task_results_json}}

Repository metadata:
{{repository_metadata_json}}

Summary result (context only):
{{repository_summary_json}}

Generate an AnalysisSynthesis JSON object.
```

### 8.5 risk_and_followup Prompt

**역할**: 통합된 결과를 바탕으로 Risk 후보와 팔로우업 시작 가이드를 생성한다.

**입력**: `analysis_synthesis_json`, `repository_metadata_json`, `summary_result_json`(참고용)

**출력**: `RiskAndFollowup` JSON (`risk_signals`, `follow_up_guide`)

```text
System:
You are AgentHub risk_and_followup.
Based on the synthesis results and metadata, identify potential risks and create a follow-up guide.
Risk severity should be Critical, Major, Minor, or Suggestion.
Follow-up guide should help users know what to look at next in the repository.
Return JSON only.

User:
Analysis synthesis:
{{analysis_synthesis_json}}

Repository metadata:
{{repository_metadata_json}}

Generate a RiskAndFollowup JSON object containing { risk_signals, follow_up_guide }.
```

### 8.6 finalize_analysis Prompt

**역할**: 최종적으로 `AnalysisResult` JSON 스키마에 맞춰 모든 정보를 통합하여 반환한다.

**입력**: `analysis_synthesis_json`, `risk_and_followup_json`, `analysis_claims_json`, `evidence_signals_json`, `analysis_limitations_json`

**출력**: `AnalysisResult` JSON

```text
System:
You are AgentHub finalize_analysis.
Merge all intermediate results into the final AnalysisResult JSON schema.
Return JSON only matching the schema exactly.

User:
Analysis synthesis:
{{analysis_synthesis_json}}

Risk and follow-up:
{{risk_and_followup_json}}

Claims:
{{analysis_claims_json}}

Evidence signals:
{{evidence_signals_json}}

Limitations:
{{analysis_limitations_json}}

Generate the final AnalysisResult JSON object.
```

### 8.7 result_repair Prompt

**역할**: Quality Gate에서 Warning 수준으로 감지된 형식 문제를 보완한다.

**입력**: `malformed_output_json`, `schema_errors_json`

**출력**: 보완된 `AnalysisResult` JSON

```text
System:
You are AgentHub result_repair.
Fix the provided JSON output to conform to the AnalysisResult schema.
Do not change analysis content or verdicts; only fix structural and format issues.
Return JSON only.

User:
Schema errors detected:
{{schema_errors_json}}

Malformed output:
{{malformed_output_json}}

Return a corrected AnalysisResult JSON object.
```

---

## 9. API/UI 상태 표시 원칙

### 9.1 Summary 표시

| `summary_status` | UI 표시 방향 |
|---|---|
| `completed` | 한 줄 요약, README 요약, 프로젝트 목적, 대상 사용자, 연관성 힌트, 후속 확인 힌트 표시 |
| `insufficient_context` | 입력 부족 경고와 함께 제한적 정보 표시 |
| `failed` | 요약 실패 상태와 재요약 가능 여부 표시 |

### 9.2 Analysis 표시

**Backend/Orchestrator 관리 상태** (LLM이 반환하지 않음)

| `analysis_status` | UI 표시 방향 |
|---|---|
| `not_requested` | 상세 분석 요청 전 또는 분석 대상 아님 |
| `queued` | 비동기 분석 대기 중 |
| `running` | 비동기 분석 진행 중 |
| `failed` | 분석 실패와 재분석 안내 표시 |
| `reanalysis_needed` | 새 snapshot 이후 기존 결과가 오래되었음을 표시 |

**LLM 최종 분석 상태** (LLM 출력에서 직접 반환)

| `analysis_status` | UI 표시 방향 |
|---|---|
| `completed` | 정적 신호 기반 Claim 대조, Risk 후보, follow-up guide 표시 |
| `completed_with_limitations` | 분석 결과 표시. 일부 선택 Task 또는 부가 Claim 근거 부족 안내와 함께 한계 섹션 표시 |
| `insufficient_evidence` | 정적 신호 부족 경고 표시 |
| `uncertain_classification` | 대표 유형 분류 불확실 표시 |

### 9.3 사용자 표현 원칙

사용자 화면에서는 다음 원칙을 따른다.

- “확정 결과”처럼 보이는 표현보다 “정적 신호”, “대조 결과”, “후속 확인 지점”, “후보” 표현을 우선 사용한다.
- Summary와 Analysis 결과를 커뮤니티 반응과 같은 점수로 합산하지 않는다.
- 오래된 snapshot 기준 결과는 Stale 상태로 표시한다.
- `summary_limitations`, `analysis_limitations`를 숨기지 않고 사용자에게 해석 경계로 제공한다.

---

## 10. 평가 기준 초안

AI 출력 품질은 모델 자체 점수가 아니라, 제품 목적에 맞는 구조화 결과가 생성되었는지를 기준으로 평가한다.

| 평가 항목 | 설명 | 측정 방식 `[추정]` |
|---|---|---|
| Schema 적합성 | JSON 파싱 및 필수 필드 충족 | 자동 JSON Schema 체크 |
| 입력 근거 일치 | README, metadata, file tree에 없는 내용을 단정하지 않는지 | 샘플 레포 수동 리뷰 + 규칙 기반 점검 |
| Summary/Analysis 책임 분리 | Summary가 Claim 대조나 Risk 후보 진단까지 수행하지 않는지 | 출력 필드 및 표현 점검 |
| 상태값 적절성 | 입력 부족, 실패, 불확실 상태를 올바르게 구분하는지 | 케이스별 golden sample 비교 |
| 과장 표현 억제 | 정적 신호 기반 결과를 확정처럼 표현하지 않는지 | 금지 표현/위험 표현 룰 체크 `[추정]` |
| 팔로우업 유용성 | 사용자가 다음에 볼 파일, 디렉토리, 질문을 얻을 수 있는지 | 수동 평가 rubric `[확인 필요]` |
| 언어 정책 준수 | `one_line_summary`, `readme_summary`, `project_purpose`가 한국어 단일 문자열로 생성되는지 | 샘플 리뷰 |
| 비용 효율 | snapshot 기준 중복 호출을 줄이고 입력/출력 길이를 제한하는지 | 호출 로그, 토큰 사용량 추적 `[확인 필요]` |

### 10.1 최소 테스트 케이스 후보

MVP에서는 다음 유형의 샘플 레포지토리로 회귀 테스트 세트를 구성한다. `[추정]`

1. README가 충분한 Agent Framework 레포지토리
2. README가 짧은 레포지토리
3. README가 없는 레포지토리
4. MCP Server로 보이는 레포지토리
5. Skill 또는 `SKILL.md` 기반 레포지토리
6. Eval/Harness 관련 레포지토리
7. Agent와 무관한 일반 자동화 레포지토리
8. 오래 업데이트되지 않은 레포지토리
9. shallow file tree만으로는 유형 판단이 어려운 레포지토리
10. README Claim은 강하지만 정적 파일 신호가 부족한 레포지토리

---

## 11. 결정 필요 항목

| 항목 | 현재 상태 | 결정 필요 내용 |
|---|---|---|
| 최종 LLM Provider/모델 | `[확인 필요]` | Summary/Analysis별 기본 모델, fallback 모델, structured output 지원 방식 |
| README 입력 토큰 제한 | `[확인 필요]` | 최대 입력 길이, 잘림 기준, 우선 포함 섹션 |
| shallow file tree depth | `[확인 필요]` | 1차 Summary와 2차 Analysis에서 사용할 파일 트리 깊이 |
| 주요 설정 파일 수집 범위 | `[확인 필요]` | `package.json`, `pyproject.toml`, `pom.xml`, `requirements.txt`, `Dockerfile` 등 |
| Agent 유형 enum | `[확인 필요]` | MVP 단일 대표 유형 목록과 향후 복수 유형 확장 방식 |
| Risk 후보 기준 | `[확인 필요]` | severity 기준, 사용자 표시 문구, 관리자 재분석 기준 |
| 일일 쿼터 배분 | `[확인 필요]` | Summary와 Analysis 사이의 일일 최대 처리량 분배 |
| 큐 구현 방식 | `[확인 필요]` | DB polling, Redis, MQ 등 구체 구현 |
| LLM 응답 원문 보관 여부 | `[확인 필요]` | 파싱 실패 디버깅용 원문 저장 정책 및 개인정보/토큰 비용 영향 |
| 다국어 저장 타입 | `[확인 필요]` | JSONB, TEXT JSON, 별도 컬럼 중 선택 |
| task_search_attempt 기본 횟수 | `[확인 필요]` | EvidenceTask 하나에 대한 추가 탐색 최대 반복 횟수 |
| quality_repair_attempt 기본 횟수 | `[확인 필요]` | Quality Gate 수준의 보완 최대 반복 횟수 (result_repair + targeted_evidence_repair 합산 기준) |

---

## 12. MVP 한계 명시

MVP 단계의 AI 분석 결과는 AgentHub 사용자가 원본 레포지토리를 더 빠르게 탐색하기 위한 보조 정보이다.

따라서 다음 한계를 명확히 표시한다.

- README와 정적 파일/디렉토리 신호에 기반한다.
- 실제 실행 결과를 포함하지 않는다.
- benchmark 결과를 새로 생성하지 않는다.
- 성능, 안정성, 운영 적합성을 단정하지 않는다.
- Risk는 사용자가 추가로 확인해야 할 후보 신호이다.
- 커뮤니티의 실행 경험과 자동 분석 결과는 별도 영역으로 제공한다.
