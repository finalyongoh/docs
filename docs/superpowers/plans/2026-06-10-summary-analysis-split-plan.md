# Summary and Analysis Split Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Summary(1차 요약)와 Analysis(2차 분석)의 역할 및 물리적 데이터베이스(테이블) 설계를 분리하고, 4종의 프로젝트 산출물 문서(시스템정의서, 요구사항정의서, 유즈케이스, 시스템설계서)에 관련 스펙 및 한계 상황, 용어 지침을 일관되게 반영한다.

**Architecture:** 
1. `시스템정의서.md` -> 1차 요약 및 2차 분석 정의, 입력/출력 범위 및 연관성 힌트 개념 보강.
2. `요구사항정의서.md` -> F07, F08, F18, F20 등의 상세 명세를 요약/분석으로 이원화하고 NF10 한계 감지 명확화.
3. `유즈케이스.md` -> UC-03(조회), UC-07(갱신)의 흐름과 상태값을 1차/2차 단계별로 분리 기술.
4. `시스템설계서.md` -> `repository_summaries` 신설, `repository_analyses` 수정 스키마 반영 및 stale 판단 시퀀스 기술.
각 수정 단계마다 git diff 확인 후 빈번하게 커밋하고, 최종적으로 harness.py로 검증을 통과시킨다.

**Tech Stack:** Markdown, git, python3 (harness)

---

### Task 1: 시스템정의서.md 수정

**Files:**
- Modify: `artifacts/current/시스템정의서.md`

- [ ] **Step 1: 시스템정의서에 1차 요약과 2차 분석의 책임 및 범위 분리 반영**

  `7.1 자동 분석 결과` 아래에 `7.1.3 요약 서비스(Summary)와 분석 에이전트(Analysis)의 책임 분리` 섹션을 추가하고, `11.2 MVP 포함 방향` 및 `15. 시스템 정의 요약`을 수정한다.

  **수정 텍스트 (7.1.3 신설)**:
  ```markdown
  ### 7.1.3 요약 서비스(Summary)와 분석 에이전트(Analysis)의 책임 분리

  본 시스템은 효율적인 탐색과 신뢰성 경계 보장을 위해 1차 요약 서비스와 2차 분석 에이전트의 역할을 물리적/논리적으로 명확히 분리한다.

  1. **1차 요약 서비스(Summary Service)**:
     - LLM 기반의 Repository Summary Chain/Service로 동작한다 (자율 에이전트 루프가 아님).
     - README, 저장소 메타데이터, topics, primary language, shallow file tree를 입력으로 삼는다.
     - 단, shallow file tree는 요약 보강 및 follow-up hint 생성에만 참고하며, 구현 검증 근거로 확정하지 않는다.
     - 출력: 한 줄 요약, readme_summary(README 요약), 프로젝트 목적, target_users(대상 사용자 목록), possible_agent_relevance(연관성 힌트), followup_hints(후속 행동 힌트), summary_limitations(요약의 한계 정보), 요약 상태(summary_status).
     - **possible_agent_relevance**는 다음과 같은 JSON 고정 스펙으로 구성되며, 최종 Agent Engineering 유형 분류가 아니며 2차 Analysis 전의 임시 관심도 힌트로만 사용한다:
       ```json
       {
         "level": "high | medium | low | unknown",
         "reason": "README/metadata 기준 AgentHub 연관성 힌트"
       }
       ```
  2. **2차 분석 에이전트(Analysis Agent)**:
     - 백그라운드 비동기 워커로 실행되는 심화 분석 에이전트이다.
     - README의 주장에 대해 실제 파일/디렉토리 구조 및 설정 파일 등 정적 신호를 대조하여 Claims 대조(evidence mapping) 및 Risk 후보 진단을 수행한다.
     - "정밀 코드 검증", "실제 코드 검증", "위험 확정 진단"과 같은 검증 보장을 암시하는 단정적 표현을 절대 피하고, 객관적인 대조 및 후보 진단 수준으로 한정한다.
  ```

  **수정 텍스트 (11.2 MVP 포함 방향 수정)**:
  - README 요약을 `1차 요약(readme_summary, target_users, possible_agent_relevance 등 수집)`으로 명시.
  - 주요 구현 근거 확인을 `2차 Claims 대조 및 Risk 후보 진단`으로 명시.
  - `repository_summaries` 신설 테이블과 `repository_analyses` 수정 테이블 적용 추가.

- [ ] **Step 2: Git diff를 실행하여 텍스트 반영이 정확히 되었는지 검증**
  
  Run: `git diff artifacts/current/시스템정의서.md`
  Expected: 신규 7.1.3 섹션 및 MVP 개정 내용이 누락 없이 포맷에 맞게 출력됨.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/시스템정의서.md
  git commit -m "docs: split summary and analysis responsibilities in system definition"
  ```

---

### Task 2: 요구사항정의서.md 수정

**Files:**
- Modify: `artifacts/current/요구사항정의서.md`

- [ ] **Step 1: 요구사항 표(F07, F08, F18, F20) 및 비기능적 요구사항(NF10) 수정**

  **수정 텍스트**:
  - `F07` 요구사항명: "README 및 메타데이터 요약"
    - 상세: "1차 요약 서비스가 README, 메타데이터, shallow file tree를 분석하여 한 줄 요약, readme_summary, 프로젝트 목적, target_users, possible_agent_relevance, followup_hints, summary_limitations를 생성하여 제공해야 한다."
  - `F08` 요구사항명: "구조 신호 대조 및 분석"
    - 상세: "2차 분석 에이전트가 백그라운드 비동기 방식으로 구동되어 README Claims 대조(evidence mapping) 및 구조 분석 결과를 제공해야 한다."
  - `F18` 요구사항명: "1차 요약 파이프라인"
    - 상세: "수집한 데이터를 기반으로 1차 요약을 즉시 동기/준실시간 생성해야 한다."
  - `F20` 요구사항명: "2차 비동기 분석 파이프라인"
    - 상세: "1차 요약 완료 후, 백그라운드 큐를 통해 정적 파일/디렉토리 신호를 분석하고 Claims 대조 및 Risk 후보 진단을 비동기 수행해야 한다."
  - `NF10` 데이터 정확성 요구사항 상세 수정:
    - "AI 요약/분석의 한계를 구분하여 `insufficient_context` 또는 `insufficient_evidence`와 같이 원인이 식별된 구체적 상태로 나누어 관리하고 화면상에 경고 처리해야 한다."

- [ ] **Step 2: Git diff 검증**

  Run: `git diff artifacts/current/요구사항정의서.md`
  Expected: F07, F08, F18, F20 및 NF10의 이원화된 명세가 정상 출력됨.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/요구사항정의서.md
  git commit -m "docs: update requirements definition for summary/analysis split and status refinement"
  ```

---

### Task 3: 유즈케이스.md 수정

**Files:**
- Modify: `artifacts/current/유즈케이스.md`

- [ ] **Step 1: UC-03 및 UC-07 유즈케이스 시나리오 분리**

  **수정 텍스트 (UC-03 제공 정보)**:
  - 1차 요약 정보: 한 줄 요약, readme_summary, 프로젝트 목적, target_users, possible_agent_relevance, followup_hints, summary_limitations, summary_status, summary_generated_at.
  - 2차 분석 정보: 정적 입력 기반 Agent 유형 분류 결과, Claims 대조(evidence mapping) 근거, Risk 후보 진단, analysis_status, analysis_started_at, analysis_completed_at, source_updated_at.
  - stale 상태 규칙 추가: "상세 화면은 요약/분석 결과가 어떤 snapshot 기준으로 생성되었는지 표시하며, GitHub updated_at이 분석/요약 시점 이후로 변경된 경우 'Stale Summary' 혹은 `reanalysis_needed` 상태로 표시한다."

  **수정 텍스트 (UC-07 처리 기능 및 기본 흐름)**:
  - 1단계(1차 요약 서비스): 수집 즉시 README, 메타데이터, shallow file tree를 토대로 요약을 동기/준실시간 생성하여 `repository_summaries`에 기록. (실패 시 `status=failed` 및 에러 사유 기록, 입력 부족 시 `status=insufficient_context`)
  - 2단계(2차 분석 에이전트): 요약 완료 후 백그라운드 큐를 구독하여 비동기 실행. 정적 파일/구조/설정 신호를 분석해 Claims 대조 및 Risk 후보 진단을 수행하여 `repository_analyses` 및 하위 테이블 기록. (실패 시 `status=failed` 기록 후 재시도 가능 상태 부여, 입력 부족 시 `status=insufficient_evidence`)

- [ ] **Step 2: Git diff 검증**

  Run: `git diff artifacts/current/유즈케이스.md`
  Expected: UC-03, UC-07 시나리오에 1차/2차 분리 및 상태값/stale 로직이 정상적으로 들어감.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/유즈케이스.md
  git commit -m "docs: split UC-03 and UC-07 use cases into summary and analysis stages"
  ```

---

### Task 4: 시스템설계서.md 수정

**Files:**
- Modify: `artifacts/current/시스템설계서.md`

- [ ] **Step 1: DB 스키마 ERD 및 테이블 정의, 시퀀스 수정**

  **수정 텍스트 (7.2 ERD)**:
  Mermaid ERD에 `REPOSITORY_SUMMARY` 엔티티 추가 및 `repository_snapshots` 관계 연결.
  `REPOSITORY_SUMMARY` 관계: `repository_snapshots ||--o{ repository_summaries`
  `REPOSITORY_ANALYSIS` 관계: `repository_snapshots ||--o{ repository_analyses`
  기존 `repository_analyses` 필드에서 `readme_summary` 제거.

  **수정 텍스트 (7.3 테이블 정의)**:
  - `repository_summaries` 테이블 추가:
    `summary_id (PK), repository_id (FK), snapshot_id (FK), status, one_line_summary, readme_summary, project_purpose, target_users (JSON), possible_agent_relevance (JSON), followup_hints (JSON), summary_limitations (JSON), generated_at, error_message`
  - `repository_analyses` 테이블 수정:
    `analysis_id (PK), repository_id (FK), snapshot_id (FK), status, agent_type (MVP 대표 유형, 향후 JSON 확장 대비 주석 기재), tech_stack_summary, follow_up_guide, analysis_started_at, analysis_completed_at, error_message`
    (기존 `readme_summary` 필드 제거)

  **수정 텍스트 (7.4 주요 데이터 흐름 및 시퀀스)**:
  - Mermaid 흐름도 및 시퀀스 다이어그램에서 Collector -> Snapshot 생성 -> Summary Service 동기 요약 실행 -> 백그라운드 큐 인입 -> Analysis Worker 비동기 분석 실행 흐름을 묘사.
  - Stale 상태 관리(Summary는 snapshot 비교 동적 판단, Analysis는 최신 snapshot 미보유 시 `reanalysis_needed` 마킹) 로직 명세 추가.

- [ ] **Step 2: Git diff 검증**

  Run: `git diff artifacts/current/시스템설계서.md`
  Expected: ERD, 스키마 정의 표, 시퀀스 변경 내용이 완벽하게 텍스트 및 Markdown 테이블로 묘사됨.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/시스템설계서.md
  git commit -m "docs: design database schemas and flowcharts for summary/analysis split"
  ```

---

### Task 5: 하네스 검증 실행 및 완료

**Files:**
- Create: `harness/runs/run_20260610_002/` (하네스 실행을 통한 생성)

- [ ] **Step 1: 신규 리뷰 패킷 생성 및 내부 리뷰 실행**

  Run:
  ```bash
  python3 harness.py prepare-review --run-id run_20260610_002
  ```
  Expected: `harness/runs/run_20260610_002/work/review_packet.md` 파일 정상 생성.
  
- [ ] **Step 2: 에이전트가 패킷을 읽어 내부 리뷰 수행 및 결과 기록**

  내부 리뷰를 수행한 결과를 json 및 md 파일로 생성하여 하네스에 기록한다.
  Run:
  ```bash
  python3 harness.py record-review --run-id run_20260610_002 --review-json PATH_TO_JSON --review-md PATH_TO_MD --fix-plan-md PATH_TO_FIX_PLAN
  ```
  Expected: `review_result.json` 및 관련 산출물이 runs 디렉토리 하위에 불변으로 영구 기록됨.

- [ ] **Step 3: Fix 실행 및 재검토(recheck)**

  `prepare-fix`를 통해 fix_packet을 생성하고, auto_fix 및 승인(approval) 후 `record-fix`를 기록한다.
  Run:
  ```bash
  python3 harness.py prepare-fix --run-id run_20260610_002
  python3 harness.py record-fix --run-id run_20260610_002 --fix-log-json PATH_TO_JSON --fix-log-md PATH_TO_MD
  python3 harness.py prepare-recheck --run-id run_20260610_002
  ```
  Expected: recheck 패킷이 정상적으로 생성되며 오류 제로 및 resolved 상태 도달.

- [ ] **Step 4: 최종 검증 확인**

  모든 변경 사항이 최종 `resolved`로 확정되고 하네스 장부에 이상 없음을 검증한다.
