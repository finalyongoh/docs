# AgentHub Analysis MVP Design Specification

## 1. 개요 및 목적 (Overview & Goals)

본 문서는 AgentHub의 2차 정밀 분석 기능(`agenttrace`)을 최소 기능 제품(MVP) 수준으로 신속하고 견고하게 구축하기 위한 통합 설계 명세서입니다. 

기존의 복잡한 실시간 인간 개입(Human-in-the-loop) 상태 제어 및 영속화 보일러플레이트를 과감히 제거하여 구현 복잡도를 낮추는 한편, AI의 구현체 분석 완주성 및 결과 불확실성 시각화를 보장하도록 설계되었습니다.

---

## 2. MVP 구현 아키텍처 및 복구 구조

### 2.1 단방향 비동기 완주 흐름
*   사용자의 요청에 의해 분석이 온디맨드로 작동하면, 분석 파이프라인은 정적 샌드박스 중단 없이 완수(`COMPLETED`) 또는 예외 실패(`FAILED`) 상태로 무조건 끝까지 실행됩니다.
*   분석 중 LLM이 근거의 모호함을 감지하더라도 일시 중단되지 않으며, 결과 JSON 내부의 개별 Claim 신뢰 등급 및 한계점(Limitations)에 그 불확실성을 가득 담아 최종 완료 리포트를 전송합니다.

### 2.2 중복 실행 방지
*   **인메모리 락 제어**: FastAPI 내부적으로 `active_analyses: set[str]` 스레드-세이프 해시 집합을 관리하여, 이미 기동 중인 `analysis_id`에 대해 중복 요청이 유입되는 것을 즉각 차단(HTTP 409 Conflict 반환)합니다.

### 2.3 실패 복구 정책
*   **체크포인트 복구(PostgresSaver) vs 처음부터 재실행(Full Re-run) 비교**:
    *   *체크포인트 복구*: 중간 상태 저장하므로 장애 발생 시 중단된 노드 이후의 LLM 비용 절감에는 유리하지만 DB 마이그레이션 스펙 관리 및 세션 바인딩에 따른 프레임워크 수준의 오버헤드가 발생합니다.
    *   *처음부터 재실행*: 단일 에이전트 인스턴스 환경에서 별도의 인프라 비용 없이 예외 복구가 가능하며, 분석 파이프라인의 빠른 실행 특성상 전체 재시도 비용이 크지 않습니다.
    *   *결정*: MVP 구현 단순화와 개발 속도 확보를 위해 **PostgresSaver를 전면 배제하고, 분석 실패 시 처음부터 다시 실행하는 방안을 구현**합니다.

---

## 3. 추후 운영 단계에서 추가할 구조 (v1.0+ 백로그)

*   **Heartbeat 및 정체 작업 감지 스케줄러**: 다중 서버 환경에서 실행 지연 및 좀비 분석 프로세스 감지를 위한 주기적 안부 확인 및 백엔드 청소 배치 도입.
*   **PostgresSaver 기반 체크포인트 복구**: 대규모 저장소 분석에 따른 토큰 비용 방어 목적의 영속화 체크포인트 저장 및 복구 기능.
*   **PostgreSQL 분산 락**: 스케일아웃 호스트 간 동기화를 위한 DB Advisory Lock 또는 Redis 락 도입.
*   **사후 품질 검토 및 평가 테이블 (`human_review_tasks`)**: 사용자의 실시간 분석 차단 목적이 아닌, 관리자가 사후 분석 정확도를 태깅하고 평가 데이터셋을 만들기 위한 백오피스 이력 관리 전용 테이블 신설.

---

## 4. `repository_analyses` 테이블 최종 물리 스키마

백엔드(`agenthub-backend`)가 소유하며, 상태 추적 및 최종 분석 결과(JSONB)를 보관합니다.

```sql
CREATE TABLE repository_analyses (
    analysis_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id     UUID NOT NULL REFERENCES repositories(repository_id),
    snapshot_id       UUID NOT NULL REFERENCES repository_snapshots(snapshot_id),
    status            VARCHAR(40) NOT NULL DEFAULT 'QUEUED', -- QUEUED, RUNNING, COMPLETED, FAILED
    result_json       JSONB, -- AI 분석 최종 구조 데이터
    error_message     TEXT,  -- FAILED 시의 에러 요약 및 스택트레이스 일부
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 빠른 상태 조회 및 외래키 인덱스
CREATE INDEX idx_analyses_repo_completed ON repository_analyses (repository_id, status);
CREATE INDEX idx_analyses_status ON repository_analyses (status);
```

---

## 5. 분석 결과 `result_json` 내부 구조 스키마

AI 분석 중 획득한 각 Claim별 검증 척도, 전체 한계점, 사용자용 추천 탐색 질문 리스트를 `result_json` 필드 내에 구조화하여 저장합니다.

```json
{
  "agent_type": "Framework | MCP | Skill | ToolUse | Unknown",
  "tech_stack_summary": {
    "frameworks": ["LangGraph", "FastAPI"],
    "dependencies": []
  },
  "claims": [
    {
      "claim_text": "README에 기술된 샌드박스 보안 실행 환경 지원 여부",
      "evidence_status": "VERIFIED",        // VERIFIED | PARTIALLY_VERIFIED | INSUFFICIENT_EVIDENCE
      "confidence_level": "HIGH",           // HIGH | MEDIUM | LOW
      "supporting_evidence": "src/sandbox.py 경로에서 Docker 기반 가상화 클래스 식별됨.",
      "limitation": null
    },
    {
      "claim_text": "로컬 파일을 직접 변형 및 복원하는 기능 지원 여부",
      "evidence_status": "INSUFFICIENT_EVIDENCE",
      "confidence_level": "LOW",
      "supporting_evidence": null,
      "limitation": "file_tree 스캔 결과, 파일 쓰기 및 복원 관련 전용 API나 Python 모듈을 발견하지 못함."
    }
  ],
  "limitations": [
    "gitingest가 제공하는 소스 코드 크기 제한으로 인해 대용량 바이너리 모듈은 분석에서 제외되었습니다."
  ],
  "missing_evidence": [
    "로컬 파일 롤백 기능을 암시하는 파일 복구 유틸 모듈이 소스 트리 내에 부재합니다."
  ],
  "followup_questions": [
    "이 프로젝트의 실제 실행 진입점(Entrypoint)은 어디인가?",
    "LangGraph의 인메모리 상태 저장(State Saving)은 어떤 방식으로 구현되어 있는가?",
    "README의 보안 샌드박스 설명과 실제 Dockerfile 구현 사이에 모순점이 존재하는가?"
  ]
}
```

*   **동기화 제한 사양**: gitingest 연동 시 `commit_sha` 파라미터를 넘겨 시점을 일치시키도록 지원하지만, 만약 외부 API 혹은 gitingest 자체의 버전 제약으로 인해 특정 커밋 코드 조회가 지원되지 않을 경우, "분석 시점과 1차 스냅샷 데이터(README 등) 간의 코드 최신성 버전 불일치가 발생할 수 있다"는 한계를 `limitations`에 자동 기록해야 합니다.

---

## 6. Backend와 AgentTrace 사이의 최소 API

### 6.1 분석 요청 API (`agenttrace` 측 제공)
*   **엔드포인트**: `POST /api/v1/analysis`
*   **Request Body**:
    ```json
    {
      "analysis_id": "UUID",
      "repository_id": "UUID",
      "snapshot_id": "UUID",
      "commit_sha": "string",     // 분석 시점 코드를 매칭시키기 위한 커밋 해시값
      "github_url": "string"      // gitingest 스캔 타겟 URL
    }
    ```
*   **Response (HTTP 202 Accepted)**:
    ```json
    {
      "status": "queued",
      "message": "Analysis started asynchronously."
    }
    ```
*   **Response (HTTP 409 Conflict)**:
    ```json
    {
      "status": "conflict",
      "message": "Analysis already in progress for this analysis_id."
    }
    ```

### 6.2 상태 및 결과 콜백 API (`agenthub-backend` 측 제공)
*   **엔드포인트**: 고정된 백엔드 콜백 엔드포인트 (AgentTrace 내부 설정 파일/환경 변수 `AGENTS_CALLBACK_URL`에 상수로 기록 관리)
*   **Request Body**:
    ```json
    {
      "analysis_id": "UUID",
      "status": "RUNNING" | "COMPLETED" | "FAILED",
      "result_json": { ... },         // status가 COMPLETED일 때만 포함 (위의 스키마 참조)
      "error_message": "string"       // status가 FAILED일 때만 포함
    }
    ```
