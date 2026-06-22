# AgentHub API 계약 명세 초안 (예시 경로 및 후보 명세) [확인 필요]

## 1. 문서 목적

본 문서는 AgentHub의 프론트엔드, 백엔드, 배치, AI 분석 서비스 간 API 계약을 명확히 하기 위한 명세서이다. 2차 Analysis Agent의 목적이 Claim 검증에서 **Repository 기술 분석 보고서 생성 및 8대 공통 영역 구조화**로 개편됨에 따라, 분석 요청, 비동기 상태 Polling, 구조화 JSON 결과 조회, 언어별 Markdown 보고서 조회와 관련된 API를 목표 설계에 부합하도록 정비한다. 본 API Endpoint 및 경로는 초안이며 기존 Backend 규칙 확인 후 최종 확정할 예정이다. `[확인 필요]`

---

## 2. API 설계 원칙

| 원칙 | 내용 |
|---|---|
| REST 기반 | 리소스 중심 URI와 HTTP Method 사용 |
| JSON 요청/응답 | 요청/응답 본문은 JSON 사용 |
| 내부 Explore Dataset 기반 조회 | 사용자 조회 요청은 내부 DB/Search Index 조회 |
| 2차 분석 비동기 처리 | 2차 분석은 사용자 요청 시 비동기 Job으로 실행하며, 클라이언트는 Polling 방식으로 상태를 확인한다. |
| 기존 결과 재사용 및 중복 방지 | 동일한 Snapshot/commit 및 Analysis Version에 대한 분석이 이미 완료되어 있으면 기존 결과를 재사용하고, 이미 실행 중이면 새로운 Job을 만들지 않고 기존 Job에 연결한다. |
| 구조화 결과와 보고서 분리 | 구조화된 JSON 데이터 조회 API와 최종 렌더링된 Markdown 보고서 조회 API를 구분한다. 다국어 처리는 번역/렌더링된 별도 보고서 조회를 활용한다. |

---

## 3. 인증/권한 정책

| 역할 | 설명 | 가능 작업 |
|---|---|---|
| GUEST | 비로그인 사용자 | 레포지토리 목록/상세/요약/분석 조회, 트렌드/리포트 조회, 커뮤니티 조회 |
| USER | 로그인 사용자 | 2차 상세 분석 요청, 북마크, 읽음 처리, 제보, 게시글/댓글 작성, 반응, 신고, 알림 조회 |
| ADMIN | 관리자 | 신고 처리, 관리자 재분석 강제 요청, 카드 숨김, 배치 상태 조회, 배치 재시도 |

---

## 4. 공통 요청/응답 규칙

- Prefix: `/api`
- Content-Type: `application/json; charset=utf-8`
- DateTime: ISO-8601 포맷 사용
- 언어 정책: 1차 요약 텍스트 및 2차 분석 구조화 결과(AreaFindings 등)는 한국어 단일 문자열로 반환한다. 다른 언어(영어 등)는 `/report` 엔드포인트를 통해 Markdown 기술 분석 보고서를 번역 렌더링하여 제공한다.

---

## 5. Endpoint 상세 명세 (예시 경로 초안) [확인 필요]

### 5.1 2차 Analysis 상세 분석 요청

- **Method**: `POST`
- **Endpoint**: `/api/v1/repositories/{repositoryId}/analysis` (예시 경로 초안) `[확인 필요]`
- **권한**: USER
- **설명**: 특정 레포지토리에 대한 2차 기술 분석을 비동기 작업으로 요청한다.
  - **결과 재사용**: 동일한 Snapshot(commit_sha 고정)과 Analysis Version에 대한 분석 결과가 `completed` 또는 `completed_with_limitations` 상태로 이미 데이터베이스에 존재하면, 비동기 Job을 새로 생성하지 않고 즉시 기존 `analysis_id`와 함께 완료 상태(`is_cached: true`, `job_id: null`)를 반환한다.
  - **실행 중 작업 연결**: 동일한 분석이 이미 `queued` 혹은 `running` 상태로 실행 중인 경우, 중복 작업을 생성하지 않고 기존 작업 식별자(`job_id`) 및 연결 정보(`is_cached: false`, `analysis_id: null`)를 반환하여 클라이언트가 Polling하도록 유도한다.
- **Request Path Parameters**:
  - `repositoryId` (UUID) : 대상 레포지토리 식별자
- **Response Body**:
  - *신규 비동기 분석 작업 생성 또는 기존 실행 중 작업 연결 시 (is_cached: false)*:
    ```json
    {
      "job_id": "8fa25d64-5717-4562-b3fc-2c963f66af23",
      "analysis_id": null,
      "status": "queued",
      "is_cached": false,
      "requested_at": "2026-06-22T15:00:00Z"
    }
    ```
  - *기존 완료 분석 재사용 시 (is_cached: true)*:
    ```json
    {
      "job_id": null,
      "analysis_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
      "status": "completed",
      "is_cached": true,
      "requested_at": "2026-06-22T15:00:00Z"
    }
    ```
  *※ status 값: `queued`, `running`, `completed`, `completed_with_limitations`*

### 5.2 2차 Analysis 상태 조회

- **Method**: `GET`
- **Endpoint**: `/api/v1/repositories/{repositoryId}/analysis/status` (예시 경로 초안) `[확인 필요]`
- **권한**: GUEST
- **설명**: `job_id`를 기반으로 2차 Analysis Agent 작업의 현재 실행 단계를 조회한다. (실행 작업 식별자와 완료 결과 식별자 분리)
- **Request Path Parameters**:
  - `repositoryId` (UUID) : 대상 레포지토리 식별자
- **Request Query Parameters**:
  - `jobId` (UUID) : 조회할 비동기 작업 식별자
- **Response Body**:
  - *비동기 작업 진행 중인 경우*:
    ```json
    {
      "job_id": "8fa25d64-5717-4562-b3fc-2c963f66af23",
      "analysis_id": null,
      "status": "running",
      "error_message": null,
      "updated_at": "2026-06-22T15:01:23Z"
    }
    ```
  - *비동기 작업이 완료된 경우*:
    ```json
    {
      "job_id": "8fa25d64-5717-4562-b3fc-2c963f66af23",
      "analysis_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
      "status": "completed",
      "error_message": null,
      "updated_at": "2026-06-22T15:02:00Z"
    }
    ```
  *※ status 값: `queued`, `running`, `completed`, `completed_with_limitations`, `failed`* (실패 시 `error_message`에 내용 기록, `analysis_id`는 null)

### 5.3 2차 Analysis 구조화 결과 조회

- **Method**: `GET`
- **Endpoint**: `/api/v1/repositories/{repositoryId}/analysis` (예시 경로 초안) `[확인 필요]`
- **권한**: GUEST
- **설명**: 분석 완료된 2차 Analysis Agent의 구조화 JSON 결과를 조회한다. (한국어 단일 텍스트 구조)
- **Request Path Parameters**:
  - `repositoryId` (UUID) : 대상 레포지토리 식별자
- **Request Query Parameters**:
  - `analysisId` (UUID, optional) : 특정 분석 ID 지정 조회 시 사용
- **Response Body**: `RepositoryAnalysisResponse` (아래 DTO 명세 참조)
- **Error Response**:
  - `404 Not Found` : 분석 결과가 아직 생성되지 않았거나 실패한 경우
  - `409 Conflict` : 분석 작업이 현재 `running` 또는 `queued` 상태여서 완료 결과가 없는 경우

### 5.4 2차 Analysis 렌더러 보고서 조회

- **Method**: `GET`
- **Endpoint**: `/api/v1/repositories/{repositoryId}/analysis/report` (예시 경로 초안) `[확인 필요]`
- **권한**: GUEST
- **설명**: 구조화 분석 결과를 기반으로 Markdown Renderer가 생성한 11대 섹션 기술 분석 보고서를 조회한다. 타 언어(영어 등) 요청 시 번역 및 렌더링된 보고서를 반환한다.
- **Request Path Parameters**:
  - `repositoryId` (UUID) : 대상 레포지토리 식별자
- **Request Query Parameters**:
  - `lang` (string, optional) : 보고서 언어 (기본값: `ko`, 지원: `ko`, `en` 등)
- **Response Body**:
  ```json
  {
    "analysis_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "lang": "ko",
    "title": "AgentTrace 기술 분석 보고서",
    "body_markdown": "# 1. 핵심 요약과 추천 독자\n...\n# 4. 전체 동작 방식\n```mermaid\n...\n```",
    "generated_at": "2026-06-22T15:02:10Z"
  }
  ```

---

## 6. 주요 DTO 명세 (Analysis 관련 개편 및 동기화)

### RepositoryAnalysisResponse

2차 분석의 핵심 구조화 JSON 응답 데이터이다.

| 필드명 | 타입 | Nullable | 설명 |
|---|---|---|---|
| `analysisId` | string(UUID) | false | 분석 결과 고유 식별자 |
| `repositoryId` | string(UUID) | false | 레포지토리 식별자 |
| `snapshotId` | string(UUID) | false | 분석 대상 스냅샷 식별자 |
| `analysisVersion` | string | false | 분석 버전 식별자 (예: `analysis-v2`) |
| `status` | string | false | 분석 성공 등급 (`completed`, `completed_with_limitations`만 허용) |
| `agentType` | string | true | 대표 Agent 유형 후보 (`MCP`, `Skill`, `Eval`, `ToolUse` 등) |
| `techStackSummary` | object | false | 기술 스택 요약 |
| `areaFindings` | AreaFindingDto[] | false | 8대 공통 영역별 정적 분석 findings 리스트 |
| `evidenceRefs` | EvidenceRefDto[] | false | AreaFinding이 근거로 연결한 실제 코드 참조 명세 리스트 |
| `reportSections` | ReportSectionDto[] | false | 11대 보고서 구조화 섹션 리스트 (Markdown Renderer의 기초 데이터) |
| `analysisLimitations` | object | false | 분석 제한 사실 및 한계 |
| `analysisCompletedAt` | string(datetime) | false | 분석 완료 시각 |

### AreaFindingDto
```json
{
  "areaId": "execution-flow",
  "areaName": "진입점과 핵심 실행 흐름",
  "status": "confirmed",
  "summary": "FastAPI 엔드포인트를 통해 요청을 수신하고 실행 흐름을 통제합니다.",
  "findings": [
    {
      "content": "trigger_analysis 엔드포인트에서 분석 요청을 비동기로 접수합니다.",
      "type": "fact",
      "evidenceRefs": ["ref-exec-01"]
    }
  ],
  "limitations": [],
  "unresolvedQuestions": []
}
```

### EvidenceRefDto

AI 분석 스펙 및 DB 물리 컬럼과 완전 동기화된 위치 정보 및 발췌/해시 필드를 포함한다. (10개 필드 고정 계약)

```json
{
  "id": "ref-exec-01",
  "sourceType": "code",
  "path": "src/agenttrace/api/analysis.py",
  "symbol": "trigger_analysis",
  "description": "FastAPI 분석 요청을 수신하는 컨트롤러 함수",
  "chunkId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "lineStart": 12,
  "lineEnd": 28,
  "contentExcerpt": "async def trigger_analysis(...):",
  "contentHash": "sha256:d8a2..."
}
```

### ReportSectionDto

Report Synthesizer가 생성하고 Markdown Renderer로 전달되는 보고서의 구조화된 개별 섹션 데이터 규격이다.

```json
{
  "sectionId": 1,
  "sectionName": "핵심 요약과 추천 독자",
  "status": "confirmed",
  "title": "1. 핵심 요약과 추천 독자",
  "bodyMarkdown": "프로젝트 개요 및 추천 분석 대상 개발자에 대한 서술...",
  "mermaidDiagram": null
}
```

---

## 7. 기타 기존 API 목록 (유지)

- `GET /api/auth/github/login` (GUEST)
- `GET /api/auth/github/callback` (GUEST)
- `POST /api/auth/logout` (USER)
- `GET /api/users/me` (USER)
- `GET /api/repositories` (GUEST)
- `GET /api/repositories/{repositoryId}` (GUEST)
- `POST /api/repositories/compare` (GUEST)
- `GET /api/explore/trends` (GUEST)
- `GET /api/explore/reports` (GUEST)
- `GET /api/explore/reports/{reportId}` (GUEST)
- `GET /api/repositories/{repositoryId}/summary` (GUEST)
- `POST /api/users/me/bookmarks` (USER)
- `DELETE /api/users/me/bookmarks/{repositoryId}` (USER)
- `GET /api/community/posts` (GUEST)
- `POST /api/community/posts` (USER)
- `POST /api/reports` (USER)
- `PATCH /api/admin/reports/{reportId}` (ADMIN)
- `POST /api/admin/repositories/{repositoryId}/reanalyze` (ADMIN)
