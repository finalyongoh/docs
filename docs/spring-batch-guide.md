# Spring Batch 기반 레포지토리 수집 및 요약 배치 개발자 가이드

이 문서는 AgentHub 시스템의 핵심 배치 프로세스인 **RepositoryBatchJob**(레포지토리 수집 및 1차 요약 파이프라인)의 구조, 핵심 설정, 실행 방법 및 장애 대응 방안을 처음 접하는 신규 개발자를 위해 설명합니다.

---

## 1. 배치 Job 구조 (`RepositoryBatchJob`)

`RepositoryBatchJob`은 12시간 주기로 활성 GitHub 레포지토리 정보를 수집하고, 수집된 데이터를 바탕으로 LLM을 활용한 1차 요약을 수행하는 단일 파이프라인(Spring Batch Job)입니다. 수집과 요약이 순차적인 Step으로 묶여 있어 데이터의 일관성을 보장하며, 실패 시 실패한 Step부터 안전하게 재시작할 수 있습니다.

### 1.1 배치 파이프라인 전체 흐름
아래 다이어그램은 스케줄러에 의해 배치가 구동되어 데이터 수집, 1차 요약, 그리고 비동기 2차 분석 큐(Queue)로 연계되는 전체 아키텍처 흐름을 보여줍니다.

```mermaid
flowchart TD
    %% 데이터 수집 및 1차 요약 (Spring Batch Job)
    subgraph BatchJob["Spring Batch Job (RepositoryBatchJob)"]
        Collector["Collector Step (수집)"] --> Snapshot["Repository Snapshot 생성"]
        Snapshot --> SummaryService["Summary Step (1차 요약)"]
    end
    
    GitHub["GitHub API"] --> Collector
    Snapshot --> DB[("Database")]
    SummaryService --> SummaryDB[("repository_summaries")]
    
    %% 2차 분석 에이전트 (비동기)
    SummaryService --> Queue["백그라운드 분석 큐"]
    Queue --> AnalysisWorker["Analysis Agent (2차 분석)"]
    AnalysisWorker --> AnalysisDB[("repository_analyses")]
    
    %% API 제공 및 사용자 인터페이스
    SummaryDB --> API["API Server"]
    AnalysisDB --> API
    API --> UI["User UI"]

    classDef step fill:#f9f,stroke:#333,stroke-width:2px;
    classDef db fill:#bbf,stroke:#333,stroke-width:1px;
    class Collector,SummaryService step;
    class DB,SummaryDB,AnalysisDB db;
```

### 1.2 Step별 상세 역할
`RepositoryBatchJob`은 다음 두 개의 핵심 Step으로 구성되어 있습니다.

```mermaid
sequenceDiagram
    participant Scheduler as "Scheduler (Cron)"
    participant Job as "RepositoryBatchJob"
    participant DB as "Database"
    participant LLM as "LLM API (GPT-4o mini)"
    participant Queue as "Background Queue"
    
    Scheduler->>Job: 1. 배치 구동 (12시간 주기)
    activate Job
    
    Note over Job, DB: Step 1: 수집 (Collector Step)
    Job->>DB: GitHub metadata 조회 및 repository_snapshots 생성
    activate DB
    DB-->>Job: snapshot_id 반환
    deactivate DB
    
    Note over Job, LLM: Step 2: 요약 (Summary Step)
    Job->>DB: 수집된 README, shallow file tree 조회
    activate DB
    DB-->>Job: 데이터 반환
    deactivate DB
    Job->>LLM: 1차 요약 생성 요청 (LLM Chain)
    activate LLM
    LLM-->>Job: 요약 결과 반환
    deactivate LLM
    Job->>DB: repository_summaries 저장 (status=completed)
    
    Job->>Queue: 2. 백그라운드 분석 큐에 snapshot_id 인입
    activate Queue
    Queue-->>Job: 인입 완료
    deactivate Queue
    deactivate Job
```

1. **Collector Step (수집)**
   - **역할**: GitHub API를 호출하여 최근 활동성(`pushed_at` 기준)이 감지된 레포지토리의 메타데이터, README, 디렉터리 구조(shallow file tree) 정보를 수집합니다.
   - **처리**: 수집된 데이터를 바탕으로 `repository_snapshots` 테이블에 새로운 스냅샷 레코드를 적재하고 생성된 `snapshot_id`를 획득합니다.
   - **방식**: 청크 지향 처리(Chunk-oriented Processing)를 적용하여 GitHub API의 Rate Limit을 준수하면서 트랜잭션을 분할 처리합니다.

2. **Summary Step (1차 요약)**
   - **역할**: 수집된 레포지토리의 README와 파일 구조를 입력 데이터로 삼아 LLM API를 호출하여 국문/영문 형태의 1차 요약을 동기식으로 생성합니다.
   - **처리**: 요약 결과(한 줄 요약, README 요약, 프로젝트 목적, 타겟 사용자군, 에이전트 연관성 수준 등)를 `repository_summaries` 테이블에 적재합니다. (요약 완료 시 `status = completed`)
   - **연계**: 요약이 정상 완료되면, 비동기 2차 분석(Analysis Agent)을 위해 `snapshot_id`를 백그라운드 분석 큐(RabbitMQ 등)에 발행(Produce)합니다.

---

## 2. 핵심 설정 (`application.yml`)

Spring Batch와 연동되는 데이터베이스 설정, LLM API 연결 정보, 스케줄링 주기 및 청크 사이즈 등의 환경 설정 가이드 예시입니다.

```yaml
spring:
  profiles:
    active: local
  # Spring Boot 기동 시 자동으로 모든 배치가 실행되는 것을 방지
  batch:
    job:
      enabled: false
    jdbc:
      initialize-schema: always # Spring Batch 메타데이터 테이블 자동 생성 활성화

  # Spring Batch 메타데이터 및 서비스 데이터 저장용 데이터베이스 (재시작 기능 검증을 위해 파일 기반 설정 권장)
  datasource:
    driver-class-name: org.h2.Driver
    url: jdbc:h2:file:./data/agenthubdb;DB_CLOSE_DELAY=-1;DB_CLOSE_ON_EXIT=FALSE
    username: sa
    password: 

# 레포지토리 배치 세부 설정
batch:
  config:
    # 12시간 주기 크론 표현식 (매일 0시 및 12시 실행)
    cron: "0 0 0,12 * * *"
    # 대량 데이터 처리를 위한 트랜잭션 청크 사이즈 지정
    chunk-size: 10
    
# 외부 API 연동 설정
github:
  api:
    url: https://api.github.com
    # GitHub Rate Limit 대응용 토큰
    token: ${GITHUB_TOKEN:github_pat_xxxxxx}
    # 활성 상태 기준 (pushed_at이 최근 N시간 이내인 대상)
    active-hours: 12

llm:
  api:
    provider: openai
    url: https://api.openai.com/v1
    key: ${OPENAI_API_KEY:sk-proj-xxxxxx}
    model: gpt-4o-mini
    temperature: 0.2
    timeout-seconds: 30
```

> [!NOTE]
> - **`spring.batch.job.enabled: false`**: 이 설정은 Spring Boot 어플리케이션이 구동될 때 Batch Job이 원치 않게 바로 실행되는 것을 막아줍니다. 특정 스케줄러나 CLI 명령어를 통해서만 Job이 구동되도록 제어할 수 있습니다.
> - **`batch.config.chunk-size`**: 네트워크 I/O(GitHub API 및 LLM 호출)가 빈번하므로 트랜잭션 크기와 메모리 점유율을 고려하여 `10` 내외의 적절한 값으로 조율하는 것을 권장합니다.
> 
> [!WARNING]
> - **인메모리 H2 데이터베이스 사용 시 데이터 유실**: 인메모리 모드(`jdbc:h2:mem:agenthubdb`)를 사용할 경우 애플리케이션 종료 시 Spring Batch 메타데이터가 모두 삭제됩니다. 이로 인해 실패한 배치의 재시작(Restart) 시나리오를 검증할 수 없으므로, 로컬 개발/테스트 환경에서는 파일 기반 설정(`jdbc:h2:file:./data/agenthubdb`)을 권장합니다.

---

## 3. 실행 방법

로컬 및 개발 환경에서 배치를 구동하는 세 가지 방법입니다.

### 3.1 Gradle을 이용한 로컬 실행 (추천)
개발 단계에서 Gradle Wrapper를 통해 특정 배치 Job을 기동하는 방법입니다.
```bash
# 기본 실행 방식 (system env에 GITHUB_TOKEN과 OPENAI_API_KEY가 설정되어 있어야 합니다)
./gradlew bootRun --args='--spring.batch.job.name=RepositoryBatchJob --spring.batch.job.enabled=true'

# 환경 변수를 직접 주입하여 실행하는 예시
GITHUB_TOKEN="your_github_token" \
OPENAI_API_KEY="your_openai_api_key" \
./gradlew bootRun --args='--spring.batch.job.name=RepositoryBatchJob --spring.batch.job.enabled=true'
```

### 3.2 빌드된 Jar 파일 직접 실행
배포 환경 혹은 빌드 산출물을 로컬에서 검증할 때 사용하는 방식입니다.
```bash
# 1. 빌드 수행
./gradlew bootJar

# 2. 빌드된 jar 실행 (Job 파라미터로 실행 날짜 주입)
java -jar build/libs/agenthub-batch-0.0.1-SNAPSHOT.jar \
  --spring.batch.job.name=RepositoryBatchJob \
  --spring.batch.job.enabled=true \
  runDate=20260612_1700
```

### 3.3 배치 실행 시 파라미터 유의 사항
Spring Batch는 동일한 `Job Name`과 `Job Parameters` 조합으로 이미 완료된 Job Instance가 존재하면 실행을 거부합니다 (`JobInstanceAlreadyCompleteException` 발생).
따라서 강제로 새로운 실행을 발생시키고 싶다면, 매 실행마다 고유한 파라미터(예: timestamp, version)를 추가해야 합니다.
```bash
# runDate 파라미터를 추가하여 고유한 인스턴스로 실행
./gradlew bootRun --args='--spring.batch.job.name=RepositoryBatchJob --spring.batch.job.enabled=true runDate=20260612_1720 version=1'
```

---

## 4. 실패 대응 & 재시작 (Restart) 가이드

배치 수행 중 외부 API 통신 장애(Rate Limit 초과, LLM Timeout 등)나 DB 오류로 인해 작업이 중단되었을 때의 대응 방안입니다.

### 4.1 Spring Batch 메타데이터 테이블 조회
배치 실행의 진행 상태와 실패 원인을 진단하기 위해 아래 SQL 쿼리를 활용할 수 있습니다.

```sql
-- 1. 최근 배치 Job 실행 내역 및 최종 상태 조회
SELECT 
    JOB_EXECUTION_ID, 
    JOB_INSTANCE_ID, 
    START_TIME, 
    END_TIME, 
    STATUS,        -- COMPLETED, FAILED, STARTED 등
    EXIT_CODE,     -- COMPLETED, FAILED 등
    EXIT_MESSAGE   -- 에러 로그 요약 정보
FROM BATCH_JOB_EXECUTION
ORDER BY JOB_EXECUTION_ID DESC 
LIMIT 5;

-- 2. 특정 실행(Job Execution) 내부의 Step별 처리 현황 조회
-- (어떤 Step에서 실패했는지와 읽기/쓰기/롤백 건수 파악 가능)
SELECT 
    STEP_EXECUTION_ID, 
    STEP_NAME, 
    START_TIME, 
    END_TIME, 
    STATUS, 
    READ_COUNT, 
    WRITE_COUNT, 
    ROLLBACK_COUNT, 
    EXIT_CODE, 
    EXIT_MESSAGE
FROM BATCH_STEP_EXECUTION
WHERE JOB_EXECUTION_ID = :jobExecutionId
ORDER BY STEP_EXECUTION_ID;
```

### 4.2 JobLauncher를 통한 재시작 (Restart) 작동 원리
Spring Batch는 강력한 재시작 기능을 제공합니다. 배치 구동 시 **동일한 Job Parameter**를 사용하면 프레임워크가 내부적으로 작동 원리에 맞춰 이전 실패 지점부터 이어서 작업을 재개합니다.

```mermaid
flowchart TD
    Start(["배치 재실행 요청"]) --> CheckInstance{"이전 동일 파라미터로<br/>실행된 이력이 있는가?"}
    CheckInstance -- "아니오 (신규 실행)" --> RunAll["처음부터 모든 Step 수행"]
    CheckInstance -- "예 (기존 이력 있음)" --> CheckStatus{"이전 실행의 최종<br/>상태가 FAILED인가?"}
    
    CheckStatus -- "아니오 (COMPLETED 등)" --> Reject["JobInstanceAlreadyCompleteException 발생"]
    CheckStatus -- "예 (FAILED)" --> Resume["이전 실패한 Step 찾기"]
    
    Resume --> RunResume["실패한 Step부터 재시작<br/>성공한 Step은 건너뜀"]
```

#### 예시 시나리오:
1. `CollectorStep`은 정상 완료되었으나, `SummaryStep` 수행 중 LLM API 호출 횟수 초과 혹은 타임아웃으로 인해 배치 Job이 `FAILED` 상태로 종료되었습니다.
2. 시스템 엔지니어가 API 키를 갱신하거나 타임아웃 시간을 늘려 이슈를 조치합니다.
3. **재시작**: 기존 실행 당시 사용했던 **동일한 파라미터**(예: `runDate=20260612_1700`)를 그대로 지정하여 배치를 다시 실행합니다.
   ```bash
   ./gradlew bootRun --args='--spring.batch.job.name=RepositoryBatchJob --spring.batch.job.enabled=true runDate=20260612_1700'
   ```
4. **결과**: Spring Batch는 `CollectorStep`이 이미 성공했음을 메타데이터(`BATCH_STEP_EXECUTION`)를 통해 감지하고, **`CollectorStep`은 실행하지 않고 건너뛴 뒤 `SummaryStep`부터 시작**하여 작업을 마저 처리합니다. 이를 통해 외부 API 추가 과금이나 중복 데이터 적재를 방지할 수 있습니다.
