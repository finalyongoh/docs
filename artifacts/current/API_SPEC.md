# AgentHub API 계약 명세 초안 (확정 명세)

## 1. 문서 목적

본 문서는 AgentHub의 프론트엔드, 백엔드, 배치, AI 분석 서비스 간 API 계약을 명확히 하기 위한 명세서이다. 2차 Analysis Agent의 목적이 Claim 검증에서 **Repository 기술 분석 보고서 생성 및 8대 공통 영역 구조화**로 개편됨에 따라, 분석 요청, 비동기 상태 Polling, 구조화 JSON 결과 조회, 언어별 Markdown 보고서 조회와 관련된 API를 목표 설계에 부합하도록 정비한다. 본 API Endpoint 및 경로는 AI 분석 스펙 문서의 목표 설계에 부합하도록 표준 계약으로 확정한다.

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

## 5. Endpoint 상세 명세

### 5.1 Endpoint

- **Method**: `DELETE`
- **Endpoint**: `/api/posts/{postId}`

### 5.2 Endpoint

- **Method**: `DELETE`
- **Endpoint**: `/api/repositories/{repositoryId}/bookmark`

### 5.3 Endpoint

- **Method**: `DELETE`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions/{discussionId}`

### 5.4 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/admin/github/sync-logs`

### 5.5 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/bookmarks`

### 5.6 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/images/{filename:.+}`

### 5.7 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/notifications/unread-count`

### 5.8 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/notifications`

### 5.9 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/posts/{postId}/comments`

### 5.10 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/posts/{postId}/like`

### 5.11 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/posts`

### 5.12 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/repositories/{repositoryId}/bookmark`

### 5.13 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions/{discussionId}/comments`

### 5.14 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions/{discussionId}/like`

### 5.15 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions`

### 5.16 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/repositories/{repositoryId}`

### 5.17 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/repositories`

### 5.18 Endpoint

- **Method**: `GET`
- **Endpoint**: `/api/trend-reports`

### 5.19 Endpoint

- **Method**: `GET`
- **Endpoint**: `/latest`

### 5.20 Endpoint

- **Method**: `GET`
- **Endpoint**: `/me`

### 5.21 Endpoint

- **Method**: `PATCH`
- **Endpoint**: `/me/password`

### 5.22 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/admin/github/sync-agent-repositories`

### 5.23 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/notifications/read-all`

### 5.24 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/notifications/{notificationId}/read`

### 5.25 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/posts/{postId}/comments`

### 5.26 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/posts/{postId}/like`

### 5.27 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/posts`

### 5.28 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/reports`

### 5.29 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/repositories/{repositoryId}/analysis`

### 5.30 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/repositories/{repositoryId}/bookmark`

### 5.31 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions/{discussionId}/comments`

### 5.32 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions/{discussionId}/like`

### 5.33 Endpoint

- **Method**: `POST`
- **Endpoint**: `/api/repositories/{repositoryId}/discussions`

### 5.34 Endpoint

- **Method**: `POST`
- **Endpoint**: `/callback`

### 5.35 Endpoint

- **Method**: `POST`
- **Endpoint**: `/generate`

### 5.36 Endpoint

- **Method**: `POST`
- **Endpoint**: `/login`

### 5.37 Endpoint

- **Method**: `POST`
- **Endpoint**: `/logout`

### 5.38 Endpoint

- **Method**: `POST`
- **Endpoint**: `/me/profile-image`

### 5.39 Endpoint

- **Method**: `POST`
- **Endpoint**: `/signup`


## 6. DTO 명세

### RepositoryDetailResponse
| 필드명 | 타입 | 설명 |
|---|---|---|
| visibilityStatus | enum | EXCLUDED, HIDDEN, VISIBLE |

### UserResponse
| 필드명 | 타입 | 설명 |
|---|---|---|
| status | enum | ACTIVE, SUSPENDED, WITHDRAWN |

### CommentResponse
| 필드명 | 타입 | 설명 |
|---|---|---|
| status | enum | DELETED, HIDDEN, PUBLISHED |

### ReadStatusResponse
| 필드명 | 타입 | 설명 |
|---|---|---|
| status | enum | FOLLOW_UP, READ, UNREAD |
