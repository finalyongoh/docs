# Core Decisions Reflection Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 4대 핵심 의사결정 사항(F04 목적별 5대 추천 버킷, F21 12시간 주기 증분 갱신 및 쿼터 제한, GPT-4o mini/GPT-4o/GPT-5.4 mini 하이브리드 모델 채택, 영어/한국어 다국어 동시 지원)을 4종 산출물 문서에 일관되게 반영하고 하네스로 검증을 완결한다.

**Architecture:** 
1. `시스템정의서.md` -> 랭킹/갱신/AI 모델/다국어 확정 정책 반영 및 확정하지 않은 항목 리스트 최적화.
2. `요구사항정의서.md` -> F04 요구사항 버킷 개정, F21 수집 주기 명시, 다국어(영어/한국어) UI 및 AI 요약본 다국어(i18n) 수집 요건 보강.
3. `유즈케이스.md` -> UC-01, UC-02, UC-03에 다국어 및 목적별 버킷 조회 시나리오 세부 적용.
4. `시스템설계서.md` -> 15.1.1 제약사항 표 개정, `repository_summaries` 내 다국어 데이터 적재(JSON 구조 `{"ko": "...", "en": "..."}`) 비고 컬럼 보강, F04 버킷 조회 API 파라미터 및 DB 정렬 기준 개정.
5. `하네스 검증` -> 신규 run(`run_20260610_003`) 검증 완료.

**Tech Stack:** Markdown, Git, Python3 (harness.py)

---

### Task 1: 시스템정의서.md 수정

**Files:**
- Modify: `artifacts/current/시스템정의서.md`

- [ ] **Step 1: 시스템정의서의 랭킹, 배치, AI 모델, 다국어 정책 개정**

  `8.3 메인 큐레이션 기본 원칙`을 5대 추천 버킷 정책으로 전면 개편하고, `10.4 데이터 갱신 원칙`, `10.5 AI 분석 비용 및 실패 통제 원칙`에 12시간 주기 수집 및 일일 최대 분석 쿼터 100개 정책을 반영한다. 또한 `13. 아직 확정하지 않는 항목`에서 결정된 사항들을 제거한다.

  **수정 텍스트 (8.3 메인 큐레이션 기본 원칙 개정)**:
  ```markdown
  ### 8.3 메인 큐레이션 기본 원칙 (F04 인기 레포지토리 추천)

  MVP 단계에서는 복합 트렌드 점수로 단일 랭킹을 매겨 줄 세우지 않는다. 지표의 단위가 달라 사용자 불일치가 발생할 수 있으므로, 목적별로 나뉜 **5대 추천 버킷** 방식을 준수하여 단일 정렬 기준으로 제공한다.

  1. **급상승 레포지토리**: 최근 7일 Star 증가량 기준 정렬 (`stars_7d DESC`).
     - 필터: `archived = false`, `fork = false`, `pushed_at >= now - 30 days`
  2. **활발히 개발 중인 레포지토리**: 최근 push 및 commit 활동 기준 정렬 (`pushed_at DESC`, `commits_30d DESC`).
     - 필터: `pushed_at >= now - 14 days` 또는 `commits_30d >= N`
  3. **새로 발견된 레포지토리**: 서비스 수집 시점 또는 GitHub 생성일 기준 정렬 (`first_seen_at DESC`).
     - 필터: 최소 Star 수 충족, README 존재 여부
  4. **검증된 인기 레포지토리**: 전체 Star 수 기준 정렬 (`stars_total DESC`).
     - 필터: 최근 90일 이내 활동 기록 존재
  5. **커뮤니티 검증 레포지토리**: 실행 보고, 북마크, 댓글 수 등 사용자 피드백 정렬 (`run_reports_count DESC`).
     - 필터: MVP 초기에는 데이터 누적 전까지 하단 배치 또는 비활성 처리
  
  복합 트렌드 점수는 MVP 이후 클릭, 북마크, 실행 보고 피드백 데이터가 충분히 쌓인 뒤 도입 여부를 재검토한다.
  ```

  **수정 텍스트 (10.4, 10.5 갱신 및 비용 통제 개정)**:
  - 수집 배치 주기는 **12시간 주기(하루 2회)**로 기동하며, 최근 `pushed_at`이 변경된 레포지토리만 증분 수집 및 스냅샷을 생성하도록 변경.
  - API 비용 제약을 위해 **일일 최대 분석 쿼터(일일 최대 100개)** 설정 및 2차 분석 백그라운드 큐 속도 조절(Rate Limiter)을 적용.
  - 1차 요약(Summary Service)에는 **GPT-4o mini**를 우선 적용하되 품질에 따라 상위 스케일업을 하고, 2차 분석(Analysis Agent)은 **GPT-4o** 및 **GPT-5.4 mini** 등급의 하이브리드 모델을 적용하여 시작하고 품질에 맞춰 조율을 진행함.
  - 다국어 지원: UI 리소스(i18n)를 구성하여 한국어와 영어를 선택/전환 가능하도록 구성하며, AI 요약/분석 결과도 영문과 국문 두 가지 버전을 동시에 수집 및 적재함.

- [ ] **Step 2: Git diff를 실행하여 변경 내용 검증**
  
  Run: `git diff artifacts/current/시스템정의서.md`
  Expected: 버킷 명세, 모델 명세, 12시간 갱신, 다국어 반영 및 확정하지 않은 항목 리스트 삭제가 확인됨.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/시스템정의서.md
  git commit -m "docs: define core decisions on ranking, scheduling, models, and l10n in system definition"
  ```

---

### Task 2: 요구사항정의서.md 수정

**Files:**
- Modify: `artifacts/current/요구사항정의서.md`

- [ ] **Step 1: 요구사항 정의서 표(F04, F21, NF09) 개정 및 다국어 요구사항 추가**

  **수정 텍스트**:
  - `F04` 요구사항명: "인기 레포지토리 추천 조회"
    - 상세: "단일 랭킹 산식이 아닌 5대 목적별 추천 버킷(급상승, 활발한 개발, 새로 발견, 검증된 인기, 커뮤니티 검증) 기준에 따른 인기 레포지토리 목록을 각각 단일 지표 정렬 정책으로 제공해야 한다."
  - `F21` 요구사항명: "데이터 갱신"
    - 상세: "12시간 주기의 증분 수집 배치를 통해 레포지토리 메타데이터 및 스냅샷을 갱신해야 한다."
  - `NF09` 요구사항명: "반응형 웹 및 다국어 지원"
    - 상세: "PC 및 모바일 환경을 모두 지원해야 하며, UI 플랫폼은 영어/한국어 다국어(i18n) 선택 지원을 제공하고 AI 요약본은 영문/국문 동시 제공 데이터쌍 구조를 갖추어야 한다."

- [ ] **Step 2: Git diff 검증**

  Run: `git diff artifacts/current/요구사항정의서.md`
  Expected: F04 버킷 명세, F21 주기, NF09 다국어 세부 요구사항이 포맷에 맞춰 출력됨.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/요구사항정의서.md
  git commit -m "docs: update F04, F21, and NF09 requirements for core decisions"
  ```

---

### Task 3: 유즈케이스.md 수정

**Files:**
- Modify: `artifacts/current/유즈케이스.md`

- [ ] **Step 1: UC-01, UC-02, UC-03에 5대 버킷 및 다국어 시나리오 반영**

  **수정 텍스트 (UC-01 기본 흐름 및 제공 정보)**:
  - 기본 흐름 3번 수정: "사용자는 급상승, 활발한 개발, 새로 발견, 검증된 인기, 커뮤니티 검증 등 5대 목적별 추천 버킷을 선택하여 확인한다."
  - 제공 정보 수정: 버킷별 정렬 기준(`stars_7d DESC`, `pushed_at DESC` 등) 명시. 영어 및 한국어 다국어 전환 가이드 반영.
  
  **수정 텍스트 (UC-02 기본 흐름 및 제공 정보)**:
  - 제공 정보 수정: 추천 버킷 유형 명시.

  **수정 텍스트 (UC-03 제공 정보)**:
  - 제공 정보 수정: `readme_summary`, `one_line_summary`, `follow_up_guide`가 사용자 선택 언어(영어/한국어)에 맞춤 전환 출력됨을 명시.

- [ ] **Step 2: Git diff 검증**

  Run: `git diff artifacts/current/유즈케이스.md`
  Expected: 유즈케이스 시나리오 흐름에 버킷 분류 탐색 및 다국어 전환 명세 반영 확인.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/유즈케이스.md
  git commit -m "docs: apply bucket classification and i18n workflows in usecases"
  ```

---

### Task 4: 시스템설계서.md 수정

**Files:**
- Modify: `artifacts/current/시스템설계서.md`

- [ ] **Step 1: DB 스키마 다국어 컬럼 주석 추가 및 제약사항 표, API 명세 업데이트**

  **수정 텍스트 (7.3 테이블 정의 - `repository_summaries` 및 `repository_analyses`)**:
  - `repository_summaries`의 `one_line_summary`, `readme_summary`, `project_purpose` 데이터타입 및 비고:
    "TEXT 또는 JSON. 다국어 지원을 위해 국문/영문 동시 적재 포맷을 준수함 (예: `{\"ko\": \"...\", \"en\": \"...\"}`)"
  - `repository_analyses`의 `follow_up_guide` 데이터타입 및 비고:
    "TEXT 또는 JSON. 다국어 지원을 위해 국문/영문 동시 적재 포맷을 준수함 (예: `{\"ko\": \"...\", \"en\": \"...\"}`)"
  - `repository_analyses`의 `agent_type` 컬럼 비고 개정:
    "MVP 단일 대표 유형. 복수 유형은 향후 agent_types JSON으로 확장. AI 모델은 GPT-4o / GPT-5.4 mini 하이브리드 조합하여 도출."

  **수정 텍스트 (6.2 API 설계 및 15.1.1 제약사항 표 개정)**:
  - F04 관련 API 엔드포인트 파라미터에 `bucket` 타입(급상승, 활발한 개발, 새로 발견, 검증된 인기, 커뮤니티 검증) 명세화.
  - 15.1.1 제약사항 및 전제조건 표의 `AI Model/API`에 **GPT-4o mini, GPT-4o, GPT-5.4 mini 하이브리드** 반영.
  - 15.1.1 `배치 주기와 API 예산`에 **12시간 증분 수집 및 일일 최대 분석 쿼터 100개 제한** 명시.
  - 15.1.1 `다국어 지원 범위`에 **영어 및 한국어 동시 지원 (i18n 리소스 및 AI 요약 국문/영문 쌍 보관)** 명시.
  - 15.1.1 `인기 랭킹 기준 수립`에 **단일 점수 폐지 및 5대 목적별 추천 버킷 개별 단일 지표 정렬 정책** 명시.

- [ ] **Step 2: Git diff 검증**

  Run: `git diff artifacts/current/시스템설계서.md`
  Expected: JSON 다국어 DDL 주석, API 명세의 버킷 파라미터, 제약사항 표 개정 항목 확인.

- [ ] **Step 3: Commit**

  Run:
  ```bash
  git add artifacts/current/시스템설계서.md
  git commit -m "docs: detail schemas, APIs, and constraints for core business decisions"
  ```

---

### Task 5: 하네스 검증 실행 및 완료

**Files:**
- Create: `harness/runs/run_20260610_003/` (하네스 실행을 통한 생성)

- [ ] **Step 1: 신규 리뷰 패킷 생성 및 내부 리뷰 실행**

  Run:
  ```bash
  python3 harness.py prepare-review --run-id run_20260610_003
  ```
  Expected: `harness/runs/run_20260610_003/work/review_packet.md` 정상 생성.
  
- [ ] **Step 2: 내부 리뷰 결과 기록**

  Run:
  ```bash
  python3 harness.py record-review --run-id run_20260610_003 --review-json PATH_TO_JSON --review-md PATH_TO_MD --fix-plan-md PATH_TO_FIX_PLAN
  ```
  Expected: `review_result.json` 및 `fix_plan.md` 기록 완료.

- [ ] **Step 3: Fix 실행 및 재검토(recheck)**

  `prepare-fix` 후 `record-fix` 기록 및 `prepare-recheck`를 수행한다.
  Run:
  ```bash
  python3 harness.py prepare-fix --run-id run_20260610_003
  python3 harness.py record-fix --run-id run_20260610_003 --fix-log-json PATH_TO_JSON --fix-log-md PATH_TO_MD
  python3 harness.py prepare-recheck --run-id run_20260610_003
  ```
  Expected: recheck 패킷 정상 생성 및 resolved 최종 종결.
