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
→ 기존 인덱스 확인 (snapshot_id, commit_sha, config_version 일치 여부)
→ 필요 시 Repository 콘텐츠 수집 (Repository Source Collector 활용)
→ 규칙 기반 전처리 (경로, 파일명, 일반 구조 규칙에 따른 초기 영역 배정)
→ 의미 단위 SourceChunk 생성 (코드, 문서, 설정 등)
→ Embedding 및 하이브리드 검색 인덱스 구축 (Lazy / On-demand)
→ Planner의 초기 영역 보정 및 Repository별 추가 분석 영역 생성
→ Planner의 Repository별 추가 질문 및 검색어 생성
→ 하이브리드 검색 (벡터, 경로, 심볼, 키워드) 및 Chunk 확장 탐색 (import, 호출 관계)
→ 3개 의미 묶음 기반 분석 수행 (LLM 분석 실행 묶음)
→ 영역별 구조화된 AreaFinding 생성 (EvidenceRef 연결)
→ Quality Gate 검증 (Warning / Critical Error 구분)
→ 문제 영역 감지 시 Targeted Repair 실행 (최대 2회)
→ Report Synthesis (Report Synthesizer가 11대 섹션 구조화 ReportSection 리스트 생성)
→ Mermaid 다이어그램 생성 및 문법 검증
→ 기본 구조화 결과(한국어) 및 보고서 생성 및 DB 저장
→ (온디맨드 시점) 영어 등 타 언어 조회 요청 시 Markdown Renderer를 통한 실시간 번역/렌더링 및 캐시 DB 저장
→ Spring Backend에 작업 완료 알림 및 상태 변경 (completed / completed_with_limitations)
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
    
    TriggerAPI --> FetchContent[Repository 콘텐츠 수집 commit_sha 기준]
    FetchContent --> RulePreprocess[규칙 기반 전처리 파일 초기 영역 분류]
    RulePreprocess --> Preprocess[SourceChunk 생성 의미 단위 분할]
    Preprocess --> Indexing[Embedding & 검색 인덱스 Lazy 구축]
    
    Indexing --> Plan[Planner 보정: 추가 분석 영역 및 추가 질문 생성]
    Plan --> HybridSearch[하이브리드 검색 및 Chunk 확장 탐색]
    
    HybridSearch --> BatchAnalysis[3개 의미 묶음 분석 실행]
    BatchAnalysis --> CreateFindings[영역별 AreaFinding 생성]
    
    CreateFindings --> QualityGate{Quality Gate 검증}
    QualityGate --> |오류 감지| TargetedRepair[Targeted Repair 최대 2회]
    TargetedRepair --> QualityGate
    
    QualityGate --> |검증 통과| Synthesize[Report Synthesizer: ReportSection 리스트 생성]
    Synthesize --> MermaidGen[Mermaid 생성 및 검증]
    MermaidGen --> Render[Markdown Renderer 언어별 보고서 생성]
    
    Render --> Persist[구조화 결과 & 보고서 분리 저장]
    Persist --> Complete[Job 상태 완료 completed/completed_with_limitations]
    
    QualityGate --> |Critical Error & 복구 실패| Fail[Job 상태 실패 failed]
    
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

#### 6.4.1 3단계 파일 분류 흐름
분석 시작 시 파일 분류는 Planner가 처음부터 모든 파일을 자유롭게 분류하는 것이 아니라 다음 단계를 거쳐 수행된다.
1. **규칙 기반 전처리**: 파일 경로, 파일명 패턴, 일반 폴더 구조 규칙에 따라 수집된 파일과 Chunk의 초기 영역 배정 분류를 자동 완료한다.
2. **Planner 보정**: Planner 노드는 이 초기 분류 결과를 입력받아 잘못 배정된 파일/Chunk를 올바른 영역으로 이동시키고, 누락된 영역을 탐색하여 추가한다. Planner는 고정된 8대 공통 영역을 임의로 병합하거나 제거할 수 없다.
3. **추가 속성 생성**: 보정이 완료되면 Planner는 해당 Repository의 기술 특성을 분석하여 **Repository 고유의 추가 분석 영역**을 동적으로 생성하고, 영역별 추가 질문 및 하이브리드 검색어를 생성한다.

#### 6.4.2 Planner의 추가 생성 규칙
Planner는 공통 8개 분석 영역을 준수하면서도, 대상 프로젝트의 컴포넌트 특이성을 반영하여 **레포지토리 고유의 추가 영역**을 동적으로 정의하고 생성하여 검색 범위에 반영할 수 있다.

### 6.5 SourceChunk 분할 및 인덱싱

#### 6.5.1 의미 단위 SourceChunk 생성 및 기술 명세
수집된 전체 소스 코드를 임의의 바이트/글자 단위로 단순 분할하지 않고, 프로그래밍 언어의 구문(Syntax) 및 문서 구조를 파악하여 **의미 단위(Semantic Chunk)**로 정적 분할한다. 이는 분석 시 모듈의 기능적 맥락을 온전히 보존하기 위함이다.

1. **제외 대상 필터링**:
   - `.git`, `node_modules`, `vendor`, `dist`, `build`, `out`, `coverage`, `generated`, `cache`, `*.lock`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock` 파일, 바이너리, 이미지, 오디오/비디오, 대용량 정적 데이터(.json, .csv 등 50KB 초과 데이터 파일)는 수집 및 분할 대상에서 기본 제외한다.

2. **소스 코드 언어별 AST 및 정적 파서 활용 규칙**:
   - **Python**: 내장 `ast` 모듈을 사용하여 소스 코드를 파싱하고, `ast.ClassDef` 및 `ast.FunctionDef` 노드를 탐색한다. 각 노드의 `lineno`와 `end_lineno`를 추출하여 클래스 및 함수 단위의 라인 범위를 획득하고, 해당 범위의 텍스트를 독립된 Chunk로 생성한다.
   - **JavaScript / TypeScript**: `esprima`, `acorn` 또는 `@typescript-eslint/parser` (혹은 프로젝트가 지원하는 경우 `tree-sitter` 바인딩)를 사용하여 Class, Function, Method, Interface 선언부의 시작 라인과 끝 라인을 파악하여 분할한다.
   - **기타 소스 코드**: 구문 분석 실패 시 또는 AST 파서가 제공되지 않는 언어는 들여쓰기 기반 블록 구조 분석 또는 중괄호 `{}` 쌍 매칭 정적 알고리즘을 사용하며, 이마저 실패할 경우 **정규표현식 기반의 함수 정의 패턴**(`def `, `function `, `class ` 등)을 마커로 활용해 분할한다.

3. **구조화 문서 및 설정 파일 분할 규칙**:
   - **Markdown 문서**: 마크다운 헤더 태그(`#`, `##`, `###`)를 기준으로 섹션을 분할한다. 각 섹션은 헤더 타이틀을 포함하여 분할하되, 이전 상위 헤더의 맥락(예: 부모 헤더 제목)을 메타데이터로 Chunk에 함께 기입한다.
   - **설정 파일 (YAML, TOML, JSON, XML 등)**: 파일 크기가 500자 이하일 경우 파일 전체를 단일 Chunk로 보존한다. 크기가 초과하는 경우 YAML/TOML/JSON 파서를 통해 로드한 후, 최상위 Key 또는 Section 블록 단위로 분할하여 개별 텍스트로 직렬화한다.

4. **Chunk 크기 임계치 및 Fallback**:
   - **Target Size**: 단일 Chunk의 표준 크기는 1,000자 ~ 3,000자(약 300 ~ 1,000 토큰)를 권장한다.
   - **대용량 블록 처리**: 단일 클래스나 함수가 극도로 길어 8,000자(약 2,500 토큰)를 초과하는 경우, 내부 메서드 단위로 재귀 분할하거나, 100라인 단위로 슬라이싱 분할하되 분할된 하위 Chunk의 선두에 파일 선언부 및 Import 문을 컨텍스트 정보로 복제하여 삽입한다.
   - **Fallback 분할**: 구문 분석 실패 혹은 무구조 텍스트 파일의 경우, 줄(Line) 수 기준 100라인(혹은 빈 줄(Double Newline) 단위)으로 슬라이싱하고 10라인의 중첩(Overlap) 구간을 두어 분할한다.

5. **SourceChunk 메타데이터 및 고유 식별**:
   - 생성된 각 Chunk는 데이터베이스(`source_chunks` 테이블)에 적재될 때 다음 메타데이터를 반드시 유지해야 한다.
     - `chunk_id`: `SHA-256(file_path + ":" + str(line_start) + ":" + str(line_end) + ":" + content_hash)` 형식의 고유 식별자 생성.
     - `path`: 레포지토리 루트 기준 상대 파일 경로.
     - `line_start` / `line_end`: 원본 파일에서의 1-indexed 기준 시작/종료 라인 번호.
     - `symbol`: 해당 Chunk가 대표하는 클래스/함수명 (해당 시).

#### 6.5.2 Lazy / On-demand 인덱싱 및 생명주기
1. **인덱스 생성 시점**: 모든 레포지토리에 대해 미리 인덱스를 만들지 않고, 사용자가 2차 분석을 요청했을 때 필요한 인덱스를 생성하는 Lazy 방식을 기본으로 한다. Spring Batch 기반 선행 인덱싱 및 세밀한 Analysis fingerprint 자동화는 후속 확장 과제로 연기한다.
2. **인덱스 빌드 상태**: 인덱싱 상태는 `PENDING`(대기), `BUILDING`(생성 중), `COMPLETED`(완료), `FAILED`(실패) 단계로 제어 및 추적된다.
3. **인덱스 생명주기 제어**: 새로운 인덱스를 재빌드(On-demand)하는 동안, 새로운 인덱스 빌드가 완료되어 `COMPLETED` 상태가 되기 전까지는 기존에 존재하는 최신 사용 가능 인덱스(`COMPLETED`)를 그대로 유지하고 검색에 사용한다.
4. **동시 요청 처리**: 동일한 Snapshot에 대한 인덱싱 요청이 동시에 여러 번 수집될 경우, 작업 빌드를 단일화하여 공유한다.
5. **인덱스 고유 식별**: 인덱스는 `snapshot_id`/`commit_sha`, `chunking_version`, `embedding_model`, `embedding_dimension`, `index_version` 5가지 조합으로 캐싱 및 식별된다.
6. **실패 처리**: Embedding 생성 실패 시 최대 3회 재시도하며, 모두 실패할 경우 Keyword fallback을 적용하지 않고 분석 실패(`failed`)로 처리한다. Embedding 인덱스는 정상 분석의 필수 조건이다.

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

### 6.8 분석 실행 묶음 (Batch Analysis) 및 취합 스펙

8개 결과 영역을 유지하되, LLM 호출 횟수와 비용을 줄이기 위해 관련성 높은 영역들을 그룹핑하여 묶음 분석을 수행한다.

#### 6.8.1 3대 분석 실행 묶음 구성 및 영역 식별자(area_id) 매핑
1. **프로젝트 이해 묶음**:
   - 영역 1: **프로젝트 목적과 주요 기능** (`project-purpose`)
   - 영역 8: **예제·테스트·확장 지점** (`examples-and-tests`)
2. **핵심 내부 구조 묶음**:
   - 영역 2: **진입점과 핵심 실행 흐름** (`execution-flow`)
   - 영역 3: **아키텍처와 모듈 관계** (`architecture-and-modules`)
   - 영역 4: **Agent·LLM 핵심 로직** (`agent-and-llm`)
   - 영역 5: **Tool·외부 서비스 연동** (`tools-and-integrations`)
   - 영역 6: **상태·메모리·데이터 저장** (`state-and-storage`)
3. **실행과 적용 묶음**:
   - 영역 7: **설정·실행·배포 방법** (`configuration-and-deployment`)

*참고*: Planner가 동적으로 추가한 고유 분석 영역(`dynamic_areas`)은 해당 동적 영역의 성격에 따라 가장 밀접한 묶음의 컨텍스트에 포함시켜 분석하거나 별도 독립 호출로 처리한다.

#### 6.8.2 Batch Analysis LLM 출력 포맷
각 묶음 분석은 관련 Chunk들을 입력 컨텍스트에 적재하여 1회의 LLM 호출로 분석하되, 응답은 다음 구조를 준수하는 단일 JSON 객체여야 한다.

```json
{
  "area_findings": [
    {
      "area_id": "execution-flow",
      "area_name": "진입점과 핵심 실행 흐름",
      "status": "confirmed",
      "summary": "...",
      "findings": [
        {
          "content": "...",
          "type": "fact",
          "evidence_refs": ["ref-exec-01"]
        }
      ],
      "limitations": [],
      "unresolved_questions": []
    }
  ],
  "evidence_refs": [
    {
      "id": "ref-exec-01",
      "source_type": "code",
      "path": "app/main.py",
      "symbol": "app",
      "description": "...",
      "chunk_id": "chunk_sha256_xxx",
      "line_start": 1,
      "line_end": 15,
      "content_excerpt": "...",
      "content_hash": "..."
    }
  ]
}
```

#### 6.8.3 Orchestrator 취합 및 병합(Consolidation) 메커니즘
3개 Batch Analysis의 비동기 실행이 완료되면 Orchestrator는 각 결과를 취합하여 최종 `AnalysisResult` 스펙에 맞추어 하나의 통합 JSON 객체로 병합한다.

1. **AreaFindings 병합**:
   - 각 Batch에서 반환한 `area_findings` 리스트를 합쳐 총 8개 공통 영역(및 추가 동적 영역)의 `area_findings` 배열을 구성한다.
   - 특정 영역의 분석 결과가 LLM 출력 누락 등의 이유로 누락된 경우, Orchestrator는 해당 `area_id`에 대해 `status = "unconfirmed"`, `summary = "분석 중 누락됨"`, `findings = []` 형태의 default 객체를 자동 삽입하여 API 규격을 보장한다.
2. **EvidenceRefs 병합 및 중복 제거**:
   - 각 Batch에서 생성된 `evidence_refs`들을 수집한다.
   - 동일한 파일/Chunk가 여러 영역에서 중복 참조되어 중복된 `id` (또는 동일한 `chunk_id` / `path` 범위)가 발견될 경우, `id` 기준으로 중복을 제거한다.
3. **최종 구조화 결과 생성**:
   - 취합된 `area_findings`와 중복 제거된 `evidence_refs`를 바탕으로 최종 `AnalysisResult` 객체의 `area_findings` 및 `evidence_refs` 필드를 바인딩한다.

### 6.9 하이브리드 검색 및 확장 탐색

벡터 의미 검색(Vector Semantic Search)에만 의존하지 않고, 다차원 검색을 결합한다.
- **검색 기법**: (1) 경로 및 파일명 패턴 대조, (2) 클래스/함수/설정 키 명칭 기준의 심볼 검색, (3) 키워드 검색, (4) 벡터 의미 검색.
- **검색 순위의 성격**: 검색 결과의 순위나 유사도 스코어는 후보 Chunk를 찾기 위한 참고 정보로만 활용할 뿐이며, 최종 Chunk 선택을 위해 다차원 검색 결과를 가중치로 합산하는 임의의 종합 점수제는 도입하지 않는다.
- **코드 연결 추적**: 질문 유형별로 필수로 요구되는 근거 파일 패턴 및 심볼 참조 흐름을 명시하고, 발견된 핵심 Chunk에서 호출하는 외부 심볼이나 파일 연결 관계(Imports, Call graph, 설정 키, 심볼 참조)를 따라 검색 범위를 능동적으로 확장한다.

### 6.10 입력 컨텍스트 관리

기존의 30,000자 고정 물리 제한, TaskPart 단위의 조각 분석, PartialFinding 병합 및 request_builder, task_result_merge 구조는 **목표 설계에서 완전히 제거**한다.
- **컨텍스트 한도**: LLM 모델의 실제 Context Window 한도를 기준으로 안전 마진(Safety Buffer)을 둔 가용 입력을 사용한다.
- **동적 가용 입력 계산**: `모델 전체 Context` - `시스템 프롬프트 및 지시사항` - `출력 예상 토큰` - `안전 여유분` = `가용 소스 코드 입력 크기`.
- **Context 초과 시 입력 축소 순서**:
  1. 여러 영역에 중복 배정된 Chunk 제거
  2. 예제 코드, 테스트 코드, 보조 문서 Chunk의 컨텍스트 비중 축소
  3. 아키텍처 아웃라인, 진입점 파일, 핵심 Agent 구현 모듈, 필수 설정 파일만 남김
  4. 컨텍스트 초과로 인해 제외된 파일과 분석 범위를 최종 보고서의 `limitations`에 기록하여 전체 분석 실패를 방지한다.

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

### 6.12 Quality Gate와 Targeted Repair

AreaFinding 간의 모순, 근거 누락, 혹은 JSON 구조 오류가 발생할 경우, 에러를 즉시 사용자 보고서에 노출하지 않고 보완 탐색하는 **Targeted Repair** 메커니즘을 가동한다.

```text
[Quality Gate 검증 및 Targeted Repair 흐름]
1. 분석 결과(AreaFinding 목록) 접수 및 문제 AreaFinding/EvidenceRef 식별
2. 결함 발견 시:
   - 전체 분석을 재실행하지 않고, 오류가 있는 특정 영역(Area)만 식별
   - 관련된 기존 검색 쿼리, 방문했던 Chunk, 실패 사유를 분석하여 새로운 대체 검색어 생성 (동일 검색 반복 금지)
   - 이전 검색어, 확인 Chunk, Repair 이유 및 횟수를 기록 관리
   - Chunk 재검색 및 해당 영역만 LLM 재분석 실행
   - 보정된 AreaFinding으로 교체한 뒤 Quality Gate 재평가
3. 횟수 제한: 영역별 최대 2회까지 Targeted Repair를 반복하며, 2회 실패 시에도 해결되지 않은 정보는 '부분 확인' 또는 '확인 불가' 상태로 처리하고 limitations에 기록을 남긴 채 완료한다.
4. **전체 분석 실패 (FAILED) 전환 조건**:
   - 분석 결과 JSON 자체가 손상되거나 구조가 깨져 파싱이 불가능한 경우.
   - Embedding 빌드 및 인덱싱 과정이 재시도 한도 초과로 최종 실패하여 하이브리드 검색 자체가 불가능한 경우.
   - 8개 공통 분석 영역 전체가 `unconfirmed`로 도출되거나 시스템적 예외(API Timeout 등)가 발생하여 어떠한 의미 있는 분석 결과도 제공할 수 없는 경우.
   *(※ 특정 1~2개 영역에서 정보가 부족하거나 Targeted Repair에 실패한 경우에는 FAILED 처리하지 않고 `completed_with_limitations` 등급 상태로 완화하여 저장 및 서빙한다.)*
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
    "agent_type",
    "tech_stack_summary",
    "area_findings",
    "evidence_refs",
    "report_sections",
    "analysis_limitations"
  ],
  "properties": {
    "analysis_status": {
      "type": "string",
      "enum": ["completed", "completed_with_limitations"],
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
      "enum": ["completed", "completed_with_limitations"]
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

### 7.3 AnalysisPlan (Planner 출력 스키마)

분석의 첫 단계인 `analysis_planner` 노드가 출력하는 구조화 JSON Schema이다.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/analysis-plan.schema.json",
  "title": "AnalysisPlan",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "corrected_assignments",
    "dynamic_areas",
    "hybrid_search_queries"
  ],
  "properties": {
    "corrected_assignments": {
      "type": "array",
      "description": "파일 경로별 최종 분석 영역 매핑 결과.",
      "items": {
        "type": "object",
        "required": ["file_path", "area_ids"],
        "properties": {
          "file_path": { "type": "string", "description": "분석 대상 소스 파일 경로" },
          "area_ids": {
            "type": "array",
            "items": { "type": "string" },
            "description": "배정된 영역 ID (공통 8개 영역 ID 혹은 dynamic_areas에 정의된 영역 ID)"
          }
        }
      }
    },
    "dynamic_areas": {
      "type": "array",
      "description": "레포지토리 특이성에 의해 동적으로 생성된 추가 분석 영역 목록.",
      "items": {
        "type": "object",
        "required": ["area_id", "area_name", "description"],
        "properties": {
          "area_id": { "type": "string", "description": "동적 영역 식별자 (예: AREA_DYNAMIC_01)" },
          "area_name": { "type": "string", "description": "동적 영역 이름" },
          "description": { "type": "string", "description": "해당 영역의 분석 목적 및 대상 정의" }
        }
      }
    },
    "hybrid_search_queries": {
      "type": "array",
      "description": "영역별 하이브리드 검색 유도 질문 및 키워드 목록.",
      "items": {
        "type": "object",
        "required": ["area_id", "search_questions", "keywords"],
        "properties": {
          "area_id": { "type": "string", "description": "해당 질문 및 키워드가 적용될 영역 ID" },
          "search_questions": {
            "type": "array",
            "items": { "type": "string" },
            "description": "하이브리드 검색 시 LLM 및 벡터 검색에 사용될 자연어 질문 목록"
          },
          "keywords": {
            "type": "array",
            "items": { "type": "string" },
            "description": "키워드/Sparse 검색에 활용할 핵심 용어 및 코드 심볼 목록"
          }
        }
      }
    }
  }
}
```

---

## 8. 2차 Analysis Prompt 초안

### 8.1 analysis_planner Prompt
```text
System:
You are AgentHub analysis_planner.
Your task is to review the rule-based pre-assigned files and chunks, correct any errors, and output the final assignment for the 8 fixed areas.
You may also dynamically create repository-specific analysis areas to capture unique architectural traits.
Generate specific search questions and hybrid keywords for each area to guide hybrid search.
Return JSON matching the AnalysisPlan schema only.
```

### 8.2 area_evaluator Prompt
```text
System:
You are AgentHub area_evaluator.
Analyze the pre-assigned repository areas based on the provided chunks.
For each area, output status (confirmed, partially_confirmed, unconfirmed, not_applicable), summary, and findings.
Each finding must be labeled 'fact' or 'inference' and linked to evidence IDs.
Extract specific EvidenceRef objects containing exact file path, symbol, description, chunk_id, line_start, line_end, and content excerpt.
Do not assume runtime performance or stability.
Return JSON only.
```

### 8.3 report_synthesizer Prompt
```text
System:
You are AgentHub report_synthesizer.
Synthesize the structured AreaFindings and EvidenceRefs into structural report sections.
Generate exactly 11 ReportSection objects in order. Do not skip any section.
If information is missing, prefix the section status with unconfirmed/not_applicable and add brief notes.
Identify specific file reading recommendations and Mermaid diagram structure (without hallucinating component connections).
Return JSON matching the ReportSections schema only.
```

---

## 9. API/UI 상태 표시 원칙

### 9.1 Summary 표시
- `completed`: 개요 및 후속 힌트 표시.
- `insufficient_context`: 컨텍스트 부족 안내.
- `failed`: 실패 알림.

### 9.2 Analysis 표시
- `queued` / `running`: Polling 로딩 표시.
- `completed` / `completed_with_limitations`: 기술 보고서, Mermaid, 근거 뷰 활성화. `completed_with_limitations`인 경우 분석 한계를 경고 배너로 함께 노출.

---

## 10. 평가 기준 초안

*(정식 평가 시스템 설계 및 구현은 분석 기능 완성 후 별도 작업으로 유예한다.)*
최소 정합성 평가 기준:
1. **Schema 적합성**: 결과 JSON의 스키마 및 참조 무결성 검증.
2. **근거 진위**: `EvidenceRef` 경로의 실제 존재 여부 및 내용 해시 일치성.
3. **경계 준수**: 정적 분석 한계 준수 여부(단정 표현 필터링).

---

## 11. 구현 전 확인 필요 체크리스트

주요 설계 요소에 대해 합리적으로 제안 및 확정 가능한 기술 사양은 **목표 구현설계**로 구체화하여 고정하고, 기존 데이터 마이그레이션 및 서비스 과도기 운영 정책과 같이 사람의 비즈니스적 판단이 무조건적으로 필요한 사항만 **[구현 전 확인사항 - 결정 필요]**로 선별하여 관리한다.

### 11.1 Repository 소스 수집 방식

1. **확정된 방향**
   - Analysis Agent는 특정 도구에 종속되지 않는 `Repository Source Collector` 인터페이스 및 역할을 정립한다.
   - 공식 계약: 입력(`repository_url`, `commit_sha`, 필요한 인증 정보) 및 출력(지정된 commit 기준 파일 목록, 파일별 원문, 파일 경로, 파일 크기와 유형, content hash, 수집 실패 및 제외 정보).
   - 분석은 최신 기본 브랜치를 임의로 사용하지 않고, 반드시 지정된 Snapshot과 `commit_sha` 기준으로 수행한다.
   - Gitingest는 필수 구성요소가 아니며, 필요할 경우 Source Collector의 내부 Adapter 후보로만 사용한다.
2. **목표 구현설계 (에이전트 제안 확정)**
   - **기본 수집 방식**: OAuth 토큰을 활용한 `GitHub Content API 및 Archive Download (Zip/Tar) API`를 기본 수집 어댑터로 채택한다. SSH/인증 키 오버헤드 없이 특정 `commit_sha` 기준 아카이브를 직접 내려받아 필요한 소스 파일만 메모리 및 임시 디스크에서 Sparse Extraction 처리함으로써 Rate Limit과 성능을 최적화한다.
   - **Fallback 수집 방식**: API 오류 또는 대용량 레포지토리 등의 사유로 아카이브 다운로드 실패 시 `Git shallow clone & sparse checkout (depth=1)`을 적용하여 차선책으로 소스를 수집한다.
3. **현재 구현과의 차이**
   - 기존의 프로토타입 설계는 Gitingest를 유일한 콘텐츠 수집 도구로 전제하고 고정 구성요소로 하드코딩하려 했으나, 이를 추상화된 Collector 구조로 교체한다.
4. **구현 전 확인사항**
   - 없음 (기본 수집 방식으로 확정함).

### 11.2 Backend Analysis API

1. **확정된 방향**
   - 2차 상세 기술 분석은 사용자 요청 시 비동기 Job으로 실행하며, 기본 흐름은 [사용자 분석 요청 → 분석 식별자 반환 → 상태 Polling → 완료 결과 조회 → 언어별 Markdown 보고서 조회]로 고정한다.
   - 동일한 Snapshot 및 Analysis Version의 완료 결과는 재사용(Caching)한다.
   - 동일한 분석이 이미 실행 중이면 중복 실행하지 않고 기존 작업(Job)에 연결한다.
   - 외부 Spring 사용자 API와 내부 AgentTrace API의 책임을 명확히 분리한다.
2. **목표 구현설계 (에이전트 제안 확정)**
   - `API_SPEC.md`와 `openapi_draft.yaml`에 상세 설계된 API 리소스 명세(`/api/v1/repositories/{repositoryId}/analysis` 및 하위 status, report 엔드포인트)와 Response/DTO 포맷을 최종 표준 명세로 확정한다. Spring Backend는 사용자 API 인입 통제 및 DB Caching 판단을 수행하고, 내부 AgentTrace의 분석 트리거 API를 호출하도록 설계한다.
3. **현재 구현과의 차이**
   - 기존 설계에서는 비동기 Job 상태와 완료 분석 결과의 식별자가 구별되지 않고 API 경로 및 완료 판단 기준이 혼재했으나, 본 명세를 통해 `job_id` / `analysis_id`로 역할이 이원화되었다.
4. **구현 전 확인사항**
   - 없음 (정의된 명세를 최종 표준 API 규격으로 확정함).

### 11.3 Spring과 AgentTrace의 DB 쓰기 책임

1. **확정된 방향**
   - Spring과 AgentTrace는 동일한 PostgreSQL DB를 사용할 수 있으나, 데이터의 무결성을 유지하기 위해 하나의 테이블/데이터에 대해 두 서비스가 동시에 임의로 쓰는(Write) 구조는 금지한다.
   - **Spring 단독 책임**: `repositories`, `repository_snapshots`, `users`, `user_auth_tokens`, 일반 서비스 데이터.
   - **AgentTrace 단독 책임**: `source_chunks`, pgvector/임베딩 저장소 정보, `content_indices`, 검색 메타데이터 및 인덱싱 내부 데이터.
2. **목표 구현설계 (에이전트 제안 확정)**
   - 엔티티별 Write 단일 책임 주체를 다음과 같이 공식 분배 및 확정한다.
     - `user_analysis_requests` (요청 이력): 사용자의 요청 접수를 담당하는 **Spring Backend**가 단독으로 Write를 수행한다.
     - `analysis_jobs` (비동기 작업): 최초 queued 상태의 Job 생성은 **Spring Backend**가 수행하나, 작업 실행 및 완료/실패에 따른 상태값 변경(`RUNNING`, `COMPLETED`, `FAILED`)과 에러 로그 갱신 책임은 **AgentTrace**가 전담한다.
     - `repository_analyses` (8대 영역 결과) & `analysis_reports` (Markdown 보고서): LLM 기술 분석 및 Markdown 번역/렌더링의 주체인 **AgentTrace**가 분석 성공 시 단독으로 Write를 수행한다.
3. **현재 구현과의 차이**
   - 기존에는 분석 이력이나 작업 데이터의 생명주기를 누가 통제하고 DB에 영속화하는지 책임 경계가 명문화되어 있지 않았다.
4. **구현 전 확인사항**
   - 없음 (분배된 책임을 최종 설계 계약으로 확정함).

### 11.4 Vector 저장 및 검색 방식

1. **확정된 방향**
   - Embedding 기반 검색은 2차 분석의 필수적인 선결 조건이다.
   - 검색은 단일 벡터 검색에만 의존하지 않고, 경로/파일명, 심볼, 키워드, 벡터 의미 검색을 조합한 하이브리드 검색으로 수행한다.
   - `source_chunks`, pgvector(또는 관련 임베딩 정보), `content_indices`는 AgentTrace가 PostgreSQL 내부에서 직접 관리하며, 외부 Vector DB를 별도 필수 인프라로 추가 도입하지 않는다.
2. **목표 구현설계 (에이전트 제안 확정)**
   - PostgreSQL의 `pgvector` 확장을 공식 채택하고, OpenAI `text-embedding-3-small` 등의 표준 차원에 부합하는 **`vector(1536)`** 컬럼 데이터 타입을 기본 물리 규격으로 확정한다. Python(SQLAlchemy/pgvector) 및 Spring(Hibernate/pgvector 라이브러리) 계층에서 해당 컬럼을 매핑하여 하이브리드 검색 후보 Chunk 탐색 쿼리를 수행한다.
3. **현재 구현과의 차이**
   - 기존의 파편화된 설계에서는 외부 Vector DB 도입안이 대안으로 명시되어 있었으나, PostgreSQL 내부 관리 방식으로 설계 방향을 공식 확정한다.
4. **구현 전 확인사항**
   - 없음 (PostgreSQL pgvector 내부 관리를 물리 규격으로 확정함).

### 11.5 비동기 Worker 실행 방식

1. **확정된 방향**
   - 최종 목표는 FastAPI 프로세스 메모리와 `BackgroundTasks`에만 의존하지 않는 durable 비동기 실행 구조이다.
   - PostgreSQL 기반의 durable 경량 Job Queue를 구축하여, Worker 프로세스 실행, 제한된 병렬도(Queue 기반 비동기 프로세스), 상태 저장, 재시도 및 중복 실행 방지를 구현한다.
   - 동일한 분석 또는 동일한 인덱싱 요청은 하나의 작업을 공유하도록 설계한다.
2. **목표 구현설계 (에이전트 제안 확정)**
   - PostgreSQL의 `analysis_jobs` 테이블과 **`SELECT FOR UPDATE SKIP LOCKED`** row-level 락 방식을 사용하여 분산된 Worker 프로세스가 경합 없이 안전하게 queued 작업을 점유(Claim)하도록 제어한다.
   - `analysis_jobs` 테이블에 `started_at`과 `heartbeat_at` 컬럼을 명시적으로 추가하여, 각 Worker가 30초 주기로 heartbeat를 업데이트한다. 최종 5분 이상 업데이트되지 않는 임계 상태 of stale running 작업은 유실(Server Down 등) 상태로 감지해 자동으로 실패(`FAILED`) 또는 재처리 처리하는 fail-safe 루틴을 기본 비동기 큐 메커니즘으로 고정한다.
3. **현재 구현과의 차이**
   - 기존에는 비동기 작업 처리를 단순 FastAPI 메모리 백그라운드 태스크로 구상하여 서버 다운 시 작업이 소실될 위험이 있었으나, DB 기반 durable Job Queue로 고도화했다.
4. **구현 전 확인사항**
   - 없음 (PostgreSQL row lock 및 heartbeat 방식을 큐 표준 구조로 확정함. 단, 성능/트래픽 한계로 불충분할 때만 외부 MQ 인프라를 대안으로 검토한다.)

### 11.6 기존 Callback과 Claim 관련 구조

1. **확정된 방향**
   - 목표 MVP의 Backend 연동 방식은 Callback 중심이 아닌 Polling으로 고정한다.
   - Claim 검증은 중심 분석 파이프라인에서 제외하고 [README와 코드의 불일치 탐지, 분석 신뢰성 보조, 주의사항 생성, 근거 추적]을 위한 보조 기능으로 전면 축소한다.
   - 기존의 [Claim 기준 EvidenceTask, TaskPart, ClaimVerdict 중심 결과, required Claim 성공 여부에 따른 전체 상태 결정] 구조는 목표 파이프라인에서 완전히 제거한다.
2. **목표 구현설계**
   - 8대 영역 구조화 결과(`AreaFinding`) 및 11대 섹션 사용자 보고서(`ReportSection`)를 생성하는 것이 주 파이프라인이 되며, 기존 Claim 관련 테이블은 보조 신호(`evidence_signals`)로만 제한 기록하고 향후 완전 제거를 고려하는 Deprecated 후보로 관리한다.
3. **현재 구현과의 차이**
   - 이전 스펙에서는 README의 모든 주장을 검증하는 Claim-Evidence 매핑이 에이전트 핵심 로프였으나, 이번 스펙 개편으로 기술 분석 중심 파이프라인으로 전면 개편되었다.
4. **구현 전 확인사항 (결정 확정)**
   - **`기존 Callback 즉시 제거`**: 과도기 운영 단계 없이 기존 Backend Callback API를 즉각 제거하고, Polling 단일 방식으로 연동 구조를 단순화한다.
   - **`구버전 데이터 Deprecated 및 단절`**: 기존 DB에 쌓여 있는 구버전 Claim 검증 기반 데이터는 포맷 변환 마이그레이션이나 일괄 재실행 없이 Deprecated 처리(단절)한다. 향후 신규 분석 요청 인입 시에만 신버전 규격에 따라 재분석하여 저장하는 방식으로 순차적 갱신을 수행한다.

### 11.7 테이블명, API Endpoint 및 내부 enum 명칭

1. **확정된 방향**
   - 필요한 데이터 역할(SourceChunk, Content Index 등), API 동작(요청, 상태조회, 결과조회 등), 그리고 분석 및 결과 영역 상태의 의미(completed, completed_with_limitations, 확인됨, 부분 확인 등)는 이미 기정사실로 확정한다.
2. **목표 구현설계 (에이전트 제안 확정)**
   - `DB_SCHEMA.md`에 명시된 신규/개편 테이블명(`source_chunks`, `content_indices`, `analysis_jobs`, `repository_analyses`, `analysis_reports`) 및 Unique 제약조건, 그리고 DTO 규격(`RepositoryAnalysisResponse`, `AreaFindingDto`, `EvidenceRefDto`, `ReportSectionDto`)을 표준 아키텍처 네이밍으로 승격하여 확정한다.
3. **현재 구현과의 차이**
   - 이전 명세 문서들은 각기 다른 claims, evidenceSignals, LocalizedText 등을 혼용하여 일관성이 깨져 있었으나 본 명세를 통해 최종 DTO 및 DDL 스펙이 동기화되었다.
4. **구현 전 확인사항**
   - 없음 (정합화된 물리 명칭 및 규격을 표준 스키마 계약으로 확정함).
