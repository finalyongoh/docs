# Spring Batch 기반 레포지토리 수집 및 요약 파이프라인 반영 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 12시간 주기 배치를 통한 레포지토리 수집 및 1차 요약 단일 파이프라인(Spring Batch) 설계 내용을 설계 문서 4종에 반영하고, 이를 손쉽게 파악하고 실행할 수 있는 신규 개발자용 사용 가이드를 작성합니다.

**Architecture:** 기존의 '동적 트리거 방식의 1차 요약' 설계를 'Spring Batch Job 내 순차 Step(수집 Step -> 요약 Step)'으로 통합 변경하고, 실패 시의 재시작(Restart) 및 배치 관리 흐름을 일치시킵니다.

**Tech Stack:** Java/Kotlin, Spring Boot, Spring Batch, Spring Scheduler, Mermaid

---

### Task 1: 시스템정의서 업데이트
**Files:**
- Modify: `artifacts/current/시스템정의서.md`

- [ ] **Step 1: 1차 요약 서비스 실행 방식 수정**
  기존의 동적 트리거 문구를 Spring Batch Step 연계 방식으로 수정합니다.
  
  *수정 내용 (Line 231-235 근처)*:
  ```markdown
  1. **1차 요약 서비스(Summary Service)**:
     - LLM 기반의 Repository Summary Chain/Service로 동작한다.
     - Spring Batch Job 내의 독립된 Step(`SummaryStep`)으로 구성되며, 수집 Step 완료 후 동기적으로 실행된다.
     - README, 레포지토리 메타데이터, topics, primary language, shallow file tree를 입력으로 삼는다.
  ```

- [ ] **Step 2: 데이터 갱신 원칙 보완**
  12시간 주기 배치에 1차 요약 Step이 묶여 있음을 명시합니다.

  *수정 내용 (Line 428 근처)*:
  ```markdown
  - 배치 수집 주기는 12시간 주기(하루 2회)로 가동하며, 최근 활동성이 감지된(`pushed_at` 변경) 활성 레포지토리만 증분(Delta) 수집 및 스냅샷을 생성한 뒤, 동일한 Batch Job 내부에서 즉시 1차 요약 생성을 수행한다.
  ```

- [ ] **Step 3: 변경 사항 커밋**
  ```bash
  git add artifacts/current/시스템정의서.md
  git commit -m "docs: 시스템정의서에 Spring Batch 기반 수집-요약 통합 파이프라인 반영"
  ```

---

### Task 2: 요구사항정의서 업데이트
**Files:**
- Modify: `artifacts/current/요구사항정의서.md`

- [ ] **Step 1: F07 및 F21 요구사항 상세화**
  1차 요약 및 데이터 갱신 주기에 Spring Batch 스택 반영을 명시합니다.

  *수정 내용 (F21 상세)*:
  ```markdown
  | F21 | 시스템        | 데이터 갱신                   | 12시간 주기의 Spring Batch Job(수집 Step -> 요약 Step)을 통해 레포지토리 메타데이터 및 스냅샷, 1차 요약을 일괄 갱신해야 한다. | 높음   |
  ```

- [ ] **Step 2: 변경 사항 커밋**
  ```bash
  git add artifacts/current/요구사항정의서.md
  git commit -m "docs: 요구사항정의서에 Spring Batch 기반 갱신 요건 추가"
  ```

---

### Task 3: 유즈케이스 업데이트
**Files:**
- Modify: `artifacts/current/유즈케이스.md`

- [ ] **Step 1: 배치 수집 및 요약 시나리오 업데이트**
  `UC-07` 및 `UC-12`에 Spring Batch Job 및 Step 개념을 반영하여 액터와 시스템의 상호작용을 수정합니다.

  *수정 내용 (UC-12. 배치 및 수집 관리)*:
  ```markdown
  - Spring Batch의 `JobRepository` 메타데이터 테이블(`BATCH_JOB_EXECUTION` 등) 또는 이를 래핑한 API를 통해 수집/요약 배치 상태를 조회하고 실패한 Step부터 재시작(Restart)을 실행할 수 있도록 지원한다.
  ```

- [ ] **Step 2: 변경 사항 커밋**
  ```bash
  git add artifacts/current/유즈케이스.md
  git commit -m "docs: 유즈케이스 시나리오에 Spring Batch Job/Step 실행 흐름 반영"
  ```

---

### Task 4: 시스템설계서 업데이트
**Files:**
- Modify: `artifacts/current/시스템설계서.md`

- [ ] **Step 1: 주요 데이터 흐름 Mermaid 다이어그램 수정**
  1차 요약 서비스가 수집 워커 내의 순차 Step으로 묶인 구조로 Mermaid 다이어그램을 수정합니다.

  *수정 내용 (Line 1205-1215 근처)*:
  ```mermaid
  flowchart TD
      %% 데이터 수집 및 1차 요약 (Spring Batch Job)
      subgraph BatchJob["Spring Batch Job (RepositoryBatchJob)"]
          Collector[Collector Step (수집)] --> Snapshot[Repository Snapshot 생성]
          Snapshot --> SummaryService[Summary Step (1차 요약)]
      end
      
      SummaryService --> SummaryDB[(repository_summaries)]
      Snapshot --> DB[(Database)]
  ```

- [ ] **Step 2: 배치 파이프라인 시퀀스 다이어그램 수정**
  동적 트리거 구조에서 Spring Batch 단일 Job 내부 실행 시퀀스로 변경합니다.

  *수정 내용 (Line 1240-1265 근처)*:
  ```mermaid
  sequenceDiagram
      participant Scheduler as Scheduler (Cron/Quartz)
      participant Job as RepositoryBatchJob (Spring Batch)
      participant DB as Database
      participant LLM as LLM API (GPT-4o mini)
      participant Queue as Background Queue
  
      Scheduler->>Job: 1. 배치 구동 (12시간 주기)
      activate Job
      
      Note over Job, DB: Step 1: 수집 (Collector Step)
      Job->>DB: GitHub metadata 조회 및 repository_snapshots 생성
      DB-->>Job: snapshot_id 반환
  
      Note over Job, LLM: Step 2: 요약 (Summary Step)
      Job->>DB: 수집된 README, shallow file tree 조회
      DB-->>Job: 데이터 반환
      Job->>LLM: 1차 요약 생성 요청 (LLM Chain)
      LLM-->>Job: 요약 데이터 반환
      Job->>DB: repository_summaries 저장 (status=completed)
      
      Job->>Queue: 3. 백그라운드 분석 큐에 snapshot_id 인입
      deactivate Job
  ```

- [ ] **Step 3: 기술 스택 확정**
  Section 14 (기술 스택) 테이블의 `[확인 필요]` 항목을 구체적인 기술로 채웁니다.

  *수정 내용 (Line 1748-1754 근처)*:
  ```markdown
  | Backend Language | Java / Kotlin | API 서버 및 도메인 로직 | 구현팀 표준 스택 | 완료 |
  | Backend Framework | Spring Boot | REST API, 인증, 권한 처리 | 생산성 및 생태계 고려 | 완료 |
  | Queue/Worker | RabbitMQ (또는 DB 기반 큐) | 2차 심화 분석 비동기 처리 | 외부 API 지연 분리 | 완료 |
  | Scheduler | Spring Scheduler / Spring Batch | 정기 수집/갱신/리포트 생성 | Spring 배치 연동 편의성 | 완료 |
  ```

- [ ] **Step 4: 변경 사항 커밋**
  ```bash
  git add artifacts/current/시스템설계서.md
  git commit -m "docs: 시스템설계서 시퀀스 다이어그램 및 기술 스택에 Spring Batch 반영"
  ```

---

### Task 5: 신규 개발자용 사용 가이드 문서 작성
**Files:**
- Create: `docs/spring-batch-guide.md`

- [ ] **Step 1: 가이드 문서 신설**
  Spring Batch 기반 수집 및 요약 기능을 신규 작업자가 바로 이해하고 로컬에서 돌려볼 수 있도록 구체적인 사용 가이드를 작성합니다.
  
  *상세 내용*:
  1. **배치 Job 구조**: `RepositoryBatchJob` (수집 Step -> 요약 Step) 구조 시각화 및 설명.
  2. **핵심 설정**: `application.yml` 설정 샘플 (LLM API Key, cron 주기, chunk-size 등).
  3. **실행 방법**: Gradle 및 Command Line을 활용한 로컬 구동 명령어 예시 (`./gradlew bootRun --args='--job.name=RepositoryBatchJob'`).
  4. **실패 대응 & 재시작**: BATCH 테이블 조회 및 `JobLauncher`를 통한 Restart 작동 원리 가이드.

- [ ] **Step 2: 변경 사항 커밋**
  ```bash
  git add docs/spring-batch-guide.md
  git commit -m "docs: 신규 개발자용 Spring Batch 사용 가이드 문서 작성"
  ```
