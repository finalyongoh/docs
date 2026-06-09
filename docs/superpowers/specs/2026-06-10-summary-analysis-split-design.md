# Design Spec: Summary and Analysis Component Split

- **작성일**: 2026-06-10
- **상태**: Draft (User Review Pending)
- **작성자**: Antigravity (AI Coding Assistant)

---

## 1. 개요 및 배경

AgentHub 시스템의 기존 설계에서는 `repository_analyses` 테이블 하나에 README 요약, 핵심 구조 분석, 위험 신호 등을 함께 담고 있었습니다. 하지만 이로 인해 다음과 같은 한계가 발생했습니다.

1. **역할의 혼선**: 1차적인 경량 요약(Summary)과 2차적인 비동기 심화 분석(Analysis)의 주체 및 책임이 불분명했습니다.
2. **성능 및 리소스 낭비**: 메인 카드나 팝업 등에서 가벼운 요약만 표시하고 싶을 때도 대용량의 Claims 대조 및 Risks 분석 결과가 포함된 테이블을 무겁게 조회해야 했습니다.
3. **사용자 신뢰 경계 모호**: README에 기반한 단순 요약 내용과, 파일/디렉토리 구조의 정적 신호를 대조한 분석 결과가 명확히 분리되지 않아 정보의 확신도를 파악하기 어려웠습니다.

본 설계 스펙은 1차 요약(Summary Service)과 2차 심화 분석(Analysis Agent)의 책임을 물리적으로 완전히 분리하고, 스냅샷(`repository_snapshots`) 기반의 이력 추적 및 Stale 상태 관리, 유연한 JSON 스키마를 제공하는 데이터베이스 재설계를 목표로 합니다.

---

## 2. 아키텍처 및 컴포넌트 역할 정의

### 2.1 1차 요약 계층 (Summary Service)
- **성격**: LLM 기반의 Repository Summary Chain / Summary Service (자율 에이전트 루프가 아님).
- **입력**: `repository_snapshots`에 연계된 README, 저장소 메타데이터, topics, primary language, shallow file tree.
- **출력**: 한 줄 요약, README 요약, 프로젝트 목적, 대상 사용자 목록, 연관성 힌트, 후속 행동 힌트, 요약 상태/한계.
- **원칙**: 
  - shallow file tree는 요약 보강 및 후속 행동 힌트 생성에만 참고하며, 구현 검증 근거로 확정하지 않습니다.
  - 1차 요약 결과는 2차 정밀 분석에 앞서 신속히(동기식 또는 준실시간) 생성되어야 합니다.

### 2.2 2차 분석 계층 (Analysis Agent)
- **성격**: 백그라운드 비동기 분석 워커 (Analysis Worker / Agent).
- **입력**: `repository_snapshots`, 정적 파일/디렉토리 구조 신호, 설정 파일(package.json, pyproject.toml 등).
- **출력**: 정적 입력 기반 Agent 유형 분류 결과(복수 유형 고려), 기술 스택 분석 요약, 팔로우업 시작 가이드, Claims 대조(evidence mapping) 및 Risk 후보 진단 테이블 기록.
- **원칙**:
  - 1차 요약이 완료된 레포지토리를 대상으로 백그라운드 큐를 통해 비동기 처리합니다.
  - "정밀 코드 분석", "코드 기반 검증", "위험 확정 진단"과 같은 검증 보장을 암시하는 용어를 철저히 배제하고, 객관적인 대조 신호와 후보 진단으로 한정합니다.

---

## 3. 데이터베이스 스키마 재설계

기존 `repository_analyses` 테이블의 역할을 쪼개어 `repository_summaries` 테이블을 신설하고, 이력 관리를 위해 스냅샷 외래키(`snapshot_id`)를 연결합니다.

```mermaid
erDiagram
    repositories ||--o{ repository_snapshots : "captures"
    repository_snapshots ||--o{ repository_summaries : "generates"
    repository_snapshots ||--o{ repository_analyses : "generates"
    repository_analyses ||--o{ analysis_claims : "extracts"
    repository_analyses ||--o{ evidence_signals : "maps"
    repository_analyses ||--o{ risk_signals : "detects"
```

### 3.1 `repository_summaries` 테이블 (신설)
```sql
CREATE TABLE repository_summaries (
    summary_id VARCHAR(36) PRIMARY KEY,
    repository_id VARCHAR(36) NOT NULL,
    snapshot_id VARCHAR(36) NOT NULL,
    status VARCHAR(50) NOT NULL, -- completed, insufficient_context, failed
    one_line_summary VARCHAR(255),
    readme_summary TEXT,
    project_purpose TEXT,
    target_users JSON, -- 예: ["beginner", "mcp-developer"]
    possible_agent_relevance JSON, -- 고정 스키마 포맷 적용
    followup_hints JSON, -- 예: {"readme_sections": [], "files": [], "directories": [], "questions": []}
    summary_limitations JSON, -- 예: ["README content was not provided."]
    generated_at DATETIME NOT NULL,
    error_message TEXT,
    FOREIGN KEY (repository_id) REFERENCES repositories(repository_id),
    FOREIGN KEY (snapshot_id) REFERENCES repository_snapshots(snapshot_id)
);
```

#### 💡 `possible_agent_relevance` JSON Schema 고정
```json
{
  "level": "high | medium | low | unknown",
  "reason": "README/metadata 기준 AgentHub 연관성 힌트 (최종 판정이 아닌 2차 Analysis 전의 임시 관심도 힌트)"
}
```

### 3.2 `repository_analyses` 테이블 (수정)
```sql
CREATE TABLE repository_analyses (
    analysis_id VARCHAR(36) PRIMARY KEY,
    repository_id VARCHAR(36) NOT NULL,
    snapshot_id VARCHAR(36) NOT NULL,
    status VARCHAR(50) NOT NULL, -- not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed
    agent_type VARCHAR(100), -- MVP 단일 대표 유형. 복수 유형은 향후 agent_types JSON으로 확장
    tech_stack_summary TEXT,
    follow_up_guide TEXT,
    analysis_started_at DATETIME,
    analysis_completed_at DATETIME, -- 기존 analyzed_at에서 명칭 구체화
    error_message TEXT,
    FOREIGN KEY (repository_id) REFERENCES repositories(repository_id),
    FOREIGN KEY (snapshot_id) REFERENCES repository_snapshots(snapshot_id)
);
```

---

## 4. 데이터 파이프라인 및 Stale 상태 관리

### 4.1 비동기 파이프라인 흐름
1. **Collector Worker**: GitHub API에서 레포지토리 정보 수집 후 `repository_snapshots` 레코드 생성 (스냅샷 캡처 시각 `captured_at`).
2. **Summary Service**: 스냅샷 생성을 트리거로 작동하여 README, shallow file tree 등을 입력받아 즉시 `repository_summaries` 레코드 작성.
3. **Analysis Agent**: 1차 요약 완료 후, 해당 스냅샷을 백그라운드 분석 큐에 인입하여 비동기 실행. `repository_analyses` 생성 및 하위 `analysis_claims`, `evidence_signals`, `risk_signals`에 분석 결과 보관.

### 4.2 Stale(만료) 상태 감지 규칙
- **Summary Stale 판단**:
  - 1차 요약은 항상 특정 스냅샷 기준입니다.
  - 레포지토리에 최신 `repository_snapshots`가 추가되어 조회 대상 스냅샷과 불일치할 경우, 해당 요약은 애플리케이션 조회 시점에 **Stale Summary**로 동적 판단하여 화면에 "새 업데이트 이후 미요약" 표시를 유도합니다.
- **Analysis Stale 판단**:
  - 최신 `repository_snapshots` 기준의 분석이 없는 경우, 기존 `repository_analyses` 레코드의 `status`를 `reanalysis_needed`로 설정하고 화면에 경고 문구를 노출합니다.

---

## 5. 용어 및 표현 수위 가이드라인

모든 문서와 화면상에서 AI 분석에 대한 신뢰성 한계를 보장하기 위해 단정적 표현을 절대 피하고 다음 용어로 통일합니다.

- **권장 표현**:
  - 정적 파일/디렉토리 신호 분석
  - README Claims 대조 (Claims 대조 근거)
  - Risk 후보 진단 (위험 요소 후보)
- **금지 표현 (검증 보장 암시)**:
  - 정밀/실체 코드 검증
  - 코드 기반 검증 완료
  - 위험 확정 진단
  - 분석 실패를 일반 실패로 표기 (입력 데이터 부족 시에는 `insufficient_context` / `insufficient_evidence` 상태로 명확히 구분)

---

## 6. 산출물 문서(4종) 변경 명세

본 설계에 합의가 완료되면, 실제 작업 영역인 `artifacts/current/` 하위의 다음 파일들을 수정합니다.

1. **[시스템정의서.md](file:///Users/wolyong/workspace/AgentHub/docs/artifacts/current/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%A0%95%EC%9D%98%EC%84%9C.md)**: 1차 요약 서비스와 2차 분석 에이전트의 책임 구분 정의 명세.
2. **[요구사항정의서.md](file:///Users/wolyong/workspace/AgentHub/docs/artifacts/current/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md)**: F07, F08, F18, F20 요구사항에 요약 필드(`target_users` 등), 분석 단계 분리 및 한계 처리(NF10)를 보강하여 상세화.
3. **[유즈케이스.md](file:///Users/wolyong/workspace/AgentHub/docs/artifacts/current/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md)**: `UC-03. 레포지토리 분석 보기` 및 `UC-07. 레포지토리 수집·분석·갱신` 유즈케이스 시나리오 분리 기술.
4. **[시스템설계서.md](file:///Users/wolyong/workspace/AgentHub/docs/artifacts/current/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md)**: `repository_summaries` 신설 스키마 및 `repository_analyses` 수정 스키마 반영, DB 명세서 업데이트.
