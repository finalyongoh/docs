# AgentHub API 계약 명세 초안

## 1. 문서 목적

본 문서는 AgentHub의 프론트엔드, 백엔드, 배치, AI 분석 서비스 간 API 계약을 명확히 하기 위한 초안 문서이다. 기존 시스템설계서의 API 예시를 구체적인 계약 명세로 확장한다. 본 문서는 구현 코드가 아니라 API 계약과 OpenAPI 초안을 정리하기 위한 산출물이다.

---

## 2. API 설계 원칙

| 원칙 | 내용 |
|---|---|
| REST 기반 | 리소스 중심 URI와 HTTP Method 사용 |
| JSON 요청/응답 | 요청/응답 본문은 JSON 사용 |
| 내부 Explore Dataset 기반 조회 | 사용자 조회 요청은 내부 DB/Search Index 조회 |
| GitHub API 직접 호출 지양 | GitHub API 호출은 Batch/Collector/Admin 운영 흐름으로 제한 |
| 공개/로그인 API 분리 | 조회는 GUEST 가능, 작성/관심/신고는 USER 필요 |
| 관리자 API 분리 | `/api/admin/**` 사용 |
| 공통 에러 응답 | `ErrorResponse` 사용 |
| pagination 기본 적용 | `page`, `size`, `sort` 사용 |
| sort/filter 명시 | 허용 정렬과 필터를 API별 명시 |
| 저장된 AI 결과 조회 | Summary/Analysis 조회 API는 실시간 생성하지 않음 |
| 2차 분석 상태 조회 | Analysis는 비동기 상태 기반으로 조회 |
| 자동 분석과 커뮤니티 분리 | `summary`, `analysis`, `communitySummary` 분리 |

---

## 3. 인증/권한 정책

| 역할 | 설명 | 가능 작업 |
|---|---|---|
| GUEST | 비로그인 사용자 | 레포지토리 목록/상세/요약/분석 조회, 트렌드/리포트 조회, 커뮤니티 조회 |
| USER | 로그인 사용자 | 북마크, 읽음 처리, 제보, 게시글/댓글 작성, 반응, 신고, 알림 조회 |
| ADMIN | 관리자 | 신고 처리, 재분석 요청, 카드 숨김, 배치 상태 조회, 배치 재시도 |

인증 방식은 GitHub OAuth 기반을 우선 후보로 둔다. 세션 전달 방식은 `[확인 필요]`이다.

---

## 4. 공통 요청/응답 규칙

| 항목 | 규칙 |
|---|---|
| Base URL | Local: `http://localhost:8080` `[추정]`, Prod: `[확인 필요]` |
| Prefix | `/api` |
| Content-Type | `application/json; charset=utf-8` |
| DateTime | ISO-8601 |
| 다국어 필드 | `one_line_summary`, `readme_summary`, `project_purpose` 등 Summary 텍스트는 한국어 단일 문자열로 저장. 다국어 지원이 필요한 필드(title, body 등)는 `{ ko: string, en: string }` 형태의 `LocalizedText` 후보 |
| nullable | 모르는 값은 `null`, 빈 목록은 `[]` |

### Pagination

| Query Parameter | 타입 | 기본값 | 설명 |
|---|---:|---:|---|
| `page` | integer | 0 | 0-base page index |
| `size` | integer | 20 | 최대 100 `[추정]` |
| `sort` | string | API별 기본값 | 예: `stars7d,desc` |

### Error Response

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": {}
  }
}
```

---

## 5. API 그룹 목록

| 그룹 | Prefix | 설명 | 기본 권한 | MVP |
|---|---|---|---|---|
| Auth API | `/api/auth` | GitHub OAuth 로그인/로그아웃 | GUEST/USER | 포함 |
| User API | `/api/users` | 내 정보 | USER | 포함 |
| Repository API | `/api/repositories` | 목록/상세/비교/제보 | GUEST/USER | 일부 포함 |
| Explore/Trend API | `/api/explore` | 추천 버킷/리포트 | GUEST | 포함 |
| Summary API | `/api/repositories/{id}/summary` | 1차 Summary 조회 | GUEST | 포함 |
| Analysis API | `/api/repositories/{id}/analysis` | 2차 Analysis 조회 | GUEST | 포함 |
| Interest API | `/api/users/me/bookmarks` | 북마크/읽음 | USER | 포함 |
| Notification API | `/api/notifications` | 알림 | USER | 후속 또는 MVP 일부 |
| Community API | `/api/community` | 게시글/댓글/반응 | GUEST/USER | 포함 |
| Report API | `/api/reports` | 신고/오류 제보 | USER | 포함 |
| Admin API | `/api/admin` | 운영 관리 | ADMIN | 포함 |
| Batch Management API | `/api/admin/batch` | 배치 관리 | ADMIN | MVP 일부 |

---

## 6. Endpoint 상세 명세

### Auth

#### GitHub OAuth 로그인 시작
- Method: `GET`
- Endpoint: `/api/auth/github/login`
- 권한: GUEST
- MVP 여부: MVP
- 설명: GitHub OAuth 인증 시작 정보를 반환한다.
- Request Path Parameters: 없음
- Request Query Parameters: `redirectUri?: string`
- Request Body: 없음
- Response Body: `{ authorizationUrl, state }`
- Error Codes: `AUTH_001`, `AUTH_002`
- 관련 요구사항: F01, NF04, NF05
- 관련 유즈케이스: UC-01, UC-04
- 비고: 실제 redirect 방식은 `[확인 필요]`.

#### GitHub OAuth Callback
- Method: `GET`
- Endpoint: `/api/auth/github/callback`
- 권한: GUEST
- MVP 여부: MVP
- 설명: OAuth code/state 검증 후 내부 사용자 세션을 생성한다.
- Request Path Parameters: 없음
- Request Query Parameters: `code`, `state`
- Request Body: 없음
- Response Body: `AuthSessionResponse`
- Error Codes: `AUTH_101`, `AUTH_102`, `AUTH_103`
- 관련 요구사항: F01, NF04, NF05
- 관련 유즈케이스: UC-04, UC-05
- 비고: 세션 전달 방식은 `[확인 필요]`.

#### 로그아웃
- Method: `POST`
- Endpoint: `/api/auth/logout`
- 권한: USER
- MVP 여부: MVP
- 설명: 현재 세션을 종료한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`
- 관련 요구사항: F01
- 관련 유즈케이스: UC-04
- 비고: 세션 무효화 정책은 `[확인 필요]`.

#### 내 정보 조회
- Method: `GET`
- Endpoint: `/api/users/me`
- 권한: USER
- MVP 여부: MVP
- 설명: 현재 로그인한 사용자 정보를 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `UserResponse`
- Error Codes: `AUTH_401`
- 관련 요구사항: F01
- 관련 유즈케이스: UC-04
- 비고: 관리자 화면 진입은 `role` 기준.

### Repository

#### 레포지토리 목록/검색 조회
- Method: `GET`
- Endpoint: `/api/repositories`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 내부 Explore Dataset에서 레포지토리 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `keyword`, `language`, `topic`, `agentType`, `bucket`, `period`, `from`, `to`, `summaryStatus`, `analysisStatus`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<RepositoryListItem>`
- Error Codes: `REPO_001`, `REPO_002`
- 관련 요구사항: F03, F04, F05, NF01
- 관련 유즈케이스: UC-01, UC-02
- 비고: 사용자 요청마다 GitHub API를 직접 호출하지 않는다.

#### 레포지토리 상세 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 레포지토리 기본 정보, 최신 스냅샷, Summary/Analysis 요약, 커뮤니티 요약을 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `include?` `[추정]`
- Request Body: 없음
- Response Body: `RepositoryDetailResponse`
- Error Codes: `REPO_101`, `REPO_102`
- 관련 요구사항: F05, F07, F08, F09, F10
- 관련 유즈케이스: UC-02, UC-03
- 비고: 전체 Summary/Analysis는 별도 API로 조회한다.

#### 레포지토리 비교
- Method: `POST`
- Endpoint: `/api/repositories/compare`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 최대 2개 레포지토리를 비교한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `RepositoryCompareRequest`
- Response Body: `RepositoryCompareResponse`
- Error Codes: `REPO_201`, `REPO_202`
- 관련 요구사항: F06
- 관련 유즈케이스: UC-09
- 비고: MVP는 핵심 지표 중심.

#### 레포지토리 제보
- Method: `POST`
- Endpoint: `/api/repositories/suggest`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 후반
- 설명: 사용자가 새로운 Agent 관련 GitHub 레포지토리 URL을 수집 후보로 제보한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `RepositorySuggestRequest`
- Response Body: `RepositorySuggestResponse`
- Error Codes: `AUTH_401`, `SUGGEST_400`, `SUGGEST_409`
- 관련 요구사항: F25
- 관련 유즈케이스: UC-06, UC-07
- 비고: 제보 즉시 외부 API를 동기 호출하지 않는다.

### Explore/Trend

#### 트렌드 버킷 조회
- Method: `GET`
- Endpoint: `/api/explore/trends`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 급상승, 활발한 개발, 새로 발견, 검증된 인기, 커뮤니티 검증 버킷을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `period`, `bucket`, `agentType`, `language`, `limit`
- Request Body: 없음
- Response Body: `TrendBucketsResponse`
- Error Codes: `EXPLORE_001`, `EXPLORE_002`
- 관련 요구사항: F02, F03, F04
- 관련 유즈케이스: UC-01, UC-02
- 비고: 버킷별 단일 정렬 기준을 우선한다.

#### 탐색 리포트 목록 조회
- Method: `GET`
- Endpoint: `/api/explore/reports`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 주간/월간 탐색 리포트 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `periodType`, `status`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<ReportDocumentResponse>`
- Error Codes: `REPORT_DOC_001`
- 관련 요구사항: F02
- 관련 유즈케이스: UC-01
- 비고: 리포트는 사전 생성된다.

#### 탐색 리포트 상세 조회
- Method: `GET`
- Endpoint: `/api/explore/reports/{reportId}`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 탐색 리포트 상세를 조회한다.
- Request Path Parameters: `reportId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `ReportDocumentResponse`
- Error Codes: `REPORT_DOC_404`
- 관련 요구사항: F02
- 관련 유즈케이스: UC-01
- 비고: 자동 분석과 커뮤니티 신호를 분리한다.

### Summary

#### 레포지토리 1차 Summary 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}/summary`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 저장된 1차 Summary Service 결과를 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `snapshotId`, `lang` `[확인 필요]`
- Request Body: 없음
- Response Body: `RepositorySummaryResponse`
- Error Codes: `REPO_101`, `SUMMARY_404`, `SUMMARY_409`
- 관련 요구사항: F07, F18, NF10
- 관련 유즈케이스: UC-03
- 비고: 요청 시 새 Summary를 생성하지 않는다.

### Analysis

#### 레포지토리 2차 Analysis 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}/analysis`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 저장된 2차 Analysis Agent 결과를 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `analysisId`, `snapshotId`, `lang` `[확인 필요]`
- Request Body: 없음
- Response Body: `RepositoryAnalysisResponse`
- Error Codes: `REPO_101`, `ANALYSIS_404`, `ANALYSIS_409`
- 관련 요구사항: F08, F09, F10, F20, NF10
- 관련 유즈케이스: UC-03
- 비고: MVP는 정적 신호 기반 대조/후보 진단 수준.

#### 레포지토리 2차 Analysis 상태 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}/analysis/status`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 2차 Analysis Agent의 최신 상태를 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `AnalysisStatusResponse`
- Error Codes: `REPO_101`, `ANALYSIS_404`
- 관련 요구사항: F08, F20, NF10
- 관련 유즈케이스: UC-03
- 비고: 프론트엔드는 비동기 진행 상태를 표시한다.

### Interest

#### 북마크 생성
- Method: `POST`
- Endpoint: `/api/users/me/bookmarks`
- 권한: USER
- MVP 여부: MVP
- 설명: 관심 레포지토리를 북마크한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateBookmarkRequest`
- Response Body: `BookmarkResponse`
- Error Codes: `AUTH_401`, `REPO_101`, `BOOKMARK_409`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: 중복 처리 방식은 `[확인 필요]`.

#### 북마크 삭제
- Method: `DELETE`
- Endpoint: `/api/users/me/bookmarks/{repositoryId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 북마크를 삭제한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`, `BOOKMARK_404`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: 없음.

#### 내 북마크 목록 조회
- Method: `GET`
- Endpoint: `/api/users/me/bookmarks`
- 권한: USER
- MVP 여부: MVP
- 설명: 내 북마크 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<BookmarkResponse>`
- Error Codes: `AUTH_401`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: RepositoryListItem 포함 후보.

#### 읽음 상태 저장
- Method: `POST`
- Endpoint: `/api/users/me/read-status`
- 권한: USER
- MVP 여부: MVP
- 설명: 레포지토리 읽음 상태를 저장한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `UpdateReadStatusRequest`
- Response Body: `ReadStatusResponse`
- Error Codes: `AUTH_401`, `REPO_101`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: 상태 값은 `[확인 필요]`.

### Notification

#### 알림 목록 조회
- Method: `GET`
- Endpoint: `/api/notifications`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 일부
- 설명: 변경 알림을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `unreadOnly`, `page`, `size`
- Request Body: 없음
- Response Body: `PageResponse<NotificationResponse>`
- Error Codes: `AUTH_401`
- 관련 요구사항: F12
- 관련 유즈케이스: UC-04
- 비고: MVP 알림 조건은 새 Release, Star 급증으로 제한한다.

#### 알림 읽음 처리
- Method: `PATCH`
- Endpoint: `/api/notifications/{notificationId}/read`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 일부
- 설명: 단일 알림을 읽음 처리한다.
- Request Path Parameters: `notificationId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `NotificationResponse`
- Error Codes: `AUTH_401`, `NOTIFICATION_404`
- 관련 요구사항: F12
- 관련 유즈케이스: UC-04
- 비고: 본인 알림만 수정 가능.

#### 모든 알림 읽음 처리
- Method: `PATCH`
- Endpoint: `/api/notifications/read-all`
- 권한: USER
- MVP 여부: 후속 확장
- 설명: 모든 알림을 읽음 처리한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `{ updatedCount }`
- Error Codes: `AUTH_401`
- 관련 요구사항: F12
- 관련 유즈케이스: UC-04
- 비고: 대량 업데이트 제한 정책은 `[확인 필요]`.

### Community

#### 게시글 목록 조회
- Method: `GET`
- Endpoint: `/api/community/posts`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 커뮤니티 게시글 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `boardType`, `repositoryId`, `keyword`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<CommunityPostResponse>`
- Error Codes: `COMMUNITY_001`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: 숨김/삭제 게시글 제외.

#### 게시글 작성
- Method: `POST`
- Endpoint: `/api/community/posts`
- 권한: USER
- MVP 여부: MVP
- 설명: 자유게시판 또는 레포지토리별 토론방 게시글을 작성한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateCommunityPostRequest`
- Response Body: `CommunityPostResponse`
- Error Codes: `AUTH_401`, `COMMUNITY_101`, `COMMUNITY_102`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: 자유게시판이면 repositoryId는 null 가능.

#### 게시글 상세 조회
- Method: `GET`
- Endpoint: `/api/community/posts/{postId}`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 게시글 상세와 댓글 목록을 조회한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `CommunityPostResponse`
- Error Codes: `COMMUNITY_404`, `COMMUNITY_403`
- 관련 요구사항: F13, F14, F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: 댓글 pagination은 `[확인 필요]`.

#### 게시글 수정
- Method: `PATCH`
- Endpoint: `/api/community/posts/{postId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 게시글을 수정한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: `UpdateCommunityPostRequest`
- Response Body: `CommunityPostResponse`
- Error Codes: `AUTH_401`, `COMMUNITY_403`, `COMMUNITY_404`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: 부분 수정.

#### 게시글 삭제
- Method: `DELETE`
- Endpoint: `/api/community/posts/{postId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 게시글을 삭제한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`, `COMMUNITY_403`, `COMMUNITY_404`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: soft delete 여부 `[확인 필요]`.

#### 레포지토리별 게시글 목록 조회
- Method: `GET`
- Endpoint: `/api/community/repositories/{repositoryId}/posts`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 특정 레포지토리의 토론 게시글을 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<CommunityPostResponse>`
- Error Codes: `REPO_101`
- 관련 요구사항: F14
- 관련 유즈케이스: UC-03, UC-05
- 비고: 중복 endpoint 정리 필요 `[확인 필요]`.

#### 댓글 작성
- Method: `POST`
- Endpoint: `/api/community/posts/{postId}/comments`
- 권한: USER
- MVP 여부: MVP
- 설명: 게시글에 댓글을 작성한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: `CreateCommentRequest`
- Response Body: `CommentResponse`
- Error Codes: `AUTH_401`, `COMMUNITY_404`, `COMMENT_101`
- 관련 요구사항: F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: 대댓글은 후속 확장.

#### 댓글 수정
- Method: `PATCH`
- Endpoint: `/api/community/comments/{commentId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 댓글을 수정한다.
- Request Path Parameters: `commentId`
- Request Query Parameters: 없음
- Request Body: `UpdateCommentRequest`
- Response Body: `CommentResponse`
- Error Codes: `AUTH_401`, `COMMENT_403`, `COMMENT_404`
- 관련 요구사항: F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: 수정 이력은 `[확인 필요]`.

#### 댓글 삭제
- Method: `DELETE`
- Endpoint: `/api/community/comments/{commentId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 댓글을 삭제한다.
- Request Path Parameters: `commentId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`, `COMMENT_403`, `COMMENT_404`
- 관련 요구사항: F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: soft delete 권장.

#### 반응 생성
- Method: `POST`
- Endpoint: `/api/community/reactions`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 일부
- 설명: 게시글 또는 댓글에 반응을 남긴다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateReactionRequest`
- Response Body: `ReactionResponse`
- Error Codes: `AUTH_401`, `REACTION_400`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05
- 비고: 취소 방식은 `[확인 필요]`.

### Report

#### 신고/오류 제보 생성
- Method: `POST`
- Endpoint: `/api/reports`
- 권한: USER
- MVP 여부: MVP
- 설명: 게시글, 댓글, 분석 오류, 레포지토리 카드 오류, 구현 근거 보완 제안을 제출한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateReportRequest`
- Response Body: `ReportResponse`
- Error Codes: `AUTH_401`, `REPORT_001`, `REPORT_002`, `REPORT_003`
- 관련 요구사항: F16
- 관련 유즈케이스: UC-06
- 비고: 신고와 분석 오류 제보는 reasonType으로 구분한다.

### Admin

#### 관리자 신고 목록 조회
- Method: `GET`
- Endpoint: `/api/admin/reports`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 신고/제보 목록을 관리자가 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `status`, `targetType`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<AdminReportResponse>`
- Error Codes: `AUTH_401`, `AUTH_403`
- 관련 요구사항: F16, F22
- 관련 유즈케이스: UC-10
- 비고: 신고자 정보 노출 범위는 `[확인 필요]`.

#### 관리자 신고 처리
- Method: `PATCH`
- Endpoint: `/api/admin/reports/{reportId}`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 신고 상태를 변경하고 조치 결과를 기록한다.
- Request Path Parameters: `reportId`
- Request Query Parameters: 없음
- Request Body: `UpdateAdminReportRequest`
- Response Body: `AdminReportResponse`
- Error Codes: `AUTH_403`, `REPORT_404`, `REPORT_409`
- 관련 요구사항: F22
- 관련 유즈케이스: UC-10
- 비고: 감사 로그 저장 권장 `[추정]`.

#### 관리자 재분석 요청
- Method: `POST`
- Endpoint: `/api/admin/repositories/{repositoryId}/reanalyze`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 특정 레포지토리의 Summary 또는 Analysis 재생성을 비동기 작업으로 요청한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: `ReanalyzeRequest`
- Response Body: `BatchJobResponse`
- Error Codes: `AUTH_403`, `REPO_101`, `JOB_001`
- 관련 요구사항: F23
- 관련 유즈케이스: UC-11, UC-12
- 비고: 조회 API와 재분석 요청 API는 분리한다.

#### 레포지토리 카드 표시/숨김 처리
- Method: `PATCH`
- Endpoint: `/api/admin/repositories/{repositoryId}/visibility`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 잘못된 레포지토리 카드를 숨김 또는 표시 상태로 변경한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: `UpdateRepositoryVisibilityRequest`
- Response Body: `RepositoryDetailResponse`
- Error Codes: `AUTH_403`, `REPO_101`, `REPO_409`
- 관련 요구사항: F24
- 관련 유즈케이스: UC-11
- 비고: 사용자 조회 목록에서는 공개 상태만 노출한다.

#### 배치 Job 목록 조회
- Method: `GET`
- Endpoint: `/api/admin/batch/jobs`
- 권한: ADMIN
- MVP 여부: MVP 일부
- 설명: 수집, 요약, 분석, 리포트 생성 배치 작업 상태를 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `jobType`, `status`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<BatchJobResponse>`
- Error Codes: `AUTH_403`
- 관련 요구사항: F17, F18, F20, F21
- 관련 유즈케이스: UC-12
- 비고: Spring Batch JobExecution 매핑은 `[확인 필요]`.

#### 배치 Job 재시도
- Method: `POST`
- Endpoint: `/api/admin/batch/jobs/{jobId}/retry`
- 권한: ADMIN
- MVP 여부: MVP 일부
- 설명: 실패한 배치 또는 분석 작업을 재시도한다.
- Request Path Parameters: `jobId`
- Request Query Parameters: 없음
- Request Body: `RetryBatchJobRequest`
- Response Body: `BatchJobResponse`
- Error Codes: `AUTH_403`, `JOB_404`, `JOB_409`
- 관련 요구사항: F17, F18, F20, F21
- 관련 유즈케이스: UC-12
- 비고: 실행 중 Job은 재시도할 수 없다.

---

## 7. 주요 DTO 정의

### UserResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `userId` | string | false | 내부 사용자 ID | |
| `githubId` | string | true | GitHub 사용자 ID | 노출 필요성 `[확인 필요]` |
| `githubLogin` | string | false | GitHub login | |
| `displayName` | string | true | 표시명 | |
| `avatarUrl` | string | true | 프로필 이미지 URL | |
| `role` | enum | false | GUEST, USER, ADMIN | |
| `status` | enum | false | ACTIVE, WITHDRAWN, SUSPENDED | |
| `createdAt` | datetime | false | 가입 시각 | |

### RepositoryListItem
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | 내부 Repository ID | |
| `fullName` | string | false | owner/repo | |
| `githubUrl` | string | false | GitHub 원본 URL | |
| `description` | string | true | 설명 | |
| `primaryLanguage` | string | true | 주요 언어 | |
| `topics` | string[] | false | topic 목록 | |
| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
| `starsTotal` | integer | false | 전체 star 수 | |
| `forksTotal` | integer | false | 전체 fork 수 | |
| `stars7d` | integer | true | 최근 7일 star 증가량 | `[추정]` |
| `commits30d` | integer | true | 최근 30일 commit 수 | `[추정]` |
| `pushedAt` | datetime | true | GitHub pushed_at | |
| `firstSeenAt` | datetime | false | 최초 수집 시각 | |
| `summaryStatus` | enum | true | Summary 상태 | |
| `analysisStatus` | enum | true | Analysis 상태 | |
| `oneLineSummary` | string | true | 한 줄 요약. 한국어 단일 문자열 | 언어 정책: 한국어만 |
| `riskLevel` | enum | true | Risk 레벨 | `[추정]` |
| `communitySummary` | object | false | 커뮤니티 요약 | 자동 분석과 분리 |

### RepositoryDetailResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | 내부 Repository ID | |
| `githubRepoId` | string | true | GitHub Repo ID | |
| `fullName` | string | false | owner/repo | |
| `githubUrl` | string | false | GitHub URL | |
| `description` | string | true | 설명 | |
| `primaryLanguage` | string | true | 주요 언어 | |
| `topics` | string[] | false | topic 목록 | |
| `visibilityStatus` | enum | false | VISIBLE, HIDDEN, EXCLUDED | |
| `latestSnapshot` | object | true | 최신 메트릭 snapshot | |
| `summary` | RepositorySummaryResponse | true | 최신 Summary | include 정책 `[확인 필요]` |
| `analysis` | RepositoryAnalysisResponse | true | 최신 Analysis | include 정책 `[확인 필요]` |
| `communitySummary` | object | false | 커뮤니티 요약 | |
| `userState` | object | true | 로그인 사용자의 관심 상태 | GUEST면 null |
| `firstCollectedAt` | datetime | false | 최초 수집 시각 | |
| `lastCollectedAt` | datetime | true | 마지막 수집 시각 | |

### RepositorySummaryResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `summaryId` | string | false | Summary ID | |
| `repositoryId` | string | false | Repository ID | |
| `snapshotId` | string | false | 기준 snapshot ID | |
| `status` | enum | false | completed, insufficient_context, failed | |
| `statusReason` | string | true | 상태 이유 | |
| `oneLineSummary` | string | true | 한 줄 요약. 한국어 단일 문자열 | 언어 정책: 한국어만 |
| `readmeSummary` | string | true | README 요약. 한국어 단일 문자열 | 언어 정책: 한국어만 |
| `projectPurpose` | string | true | 프로젝트 목적. 한국어 단일 문자열 | 언어 정책: 한국어만 |
| `targetUsers` | string[] | false | 대상 사용자 | |
| `possibleAgentRelevance` | object | true | AgentHub 연관성 임시 힌트 (최종 분류/점수가 아닌 임시 힌트) | |
| `followupHints` | object | true | 후속 확인 힌트 | |
| `summaryLimitations` | object | true | 요약 한계. `missing_inputs`, `truncated_inputs`, `notes`를 구분하는 구조화 객체 | |
| `generatedAt` | datetime | true | 생성 완료 시각 | |
| `stale` | boolean | false | 오래된 결과 여부 | |

### RepositoryAnalysisResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `analysisId` | string | false | Analysis ID | |
| `repositoryId` | string | false | Repository ID | |
| `snapshotId` | string | false | 기준 snapshot ID | |
| `status` | enum | false | queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed | |
| `statusReason` | string | true | 상태 이유 | |
| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
| `techStackSummary` | LocalizedText | true | 기술 스택 요약 | |
| `claims` | AnalysisClaimDto[] | false | README Claim 목록 | |
| `evidenceSignals` | EvidenceSignalDto[] | false | 구현 근거 신호 | |
| `riskSignals` | RiskSignalDto[] | false | Risk 후보 신호 | |
| `followUpGuide` | LocalizedText | true | 팔로우업 가이드 | |
| `analysisStartedAt` | datetime | true | 분석 시작 시각 | |
| `analysisCompletedAt` | datetime | true | 분석 완료 시각 | |
| `stale` | boolean | false | 재분석 필요 여부 | |

### AnalysisClaimDto
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `claimId` | string | false | Claim ID | |
| `claimText` | LocalizedText | false | README에서 추출한 주장 | |
| `claimType` | enum | true | FEATURE, ARCHITECTURE, INTEGRATION, PERFORMANCE, OTHER | `[추정]` |
| `confidence` | number | true | 추출 신뢰도 | 0~1 |
| `evidenceStatus` | enum | true | supported, partially_supported, unsupported, unknown | `[추정]` |

### EvidenceSignalDto
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `evidenceId` | string | false | Evidence ID | |
| `signalType` | enum | false | FILE, DIRECTORY, CONFIG, DEPENDENCY, DOC, TEST | `[추정]` |
| `path` | string | true | 근거 파일/디렉토리 경로 | |
| `summary` | LocalizedText | false | 근거 요약 | |
| `confidence` | number | true | 신뢰도 | 0~1 |
| `relatedClaimIds` | string[] | false | 연결된 Claim ID 목록 | |

### RiskSignalDto
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `riskId` | string | false | Risk ID | |
| `riskType` | enum | false | MAINTENANCE, DEPRECATED, LOW_ACTIVITY, MISSING_README, UNCLEAR_LICENSE, OTHER | `[추정]` |
| `severity` | enum | false | Critical, Major, Minor, Suggestion | |
| `summary` | LocalizedText | false | Risk 후보 요약 | |
| `evidencePath` | string | true | 근거 경로 | |
| `confidence` | number | true | 신뢰도 | 0~1 |

### RepositoryCompareRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryIds` | string[] | false | 비교 대상 Repository ID 목록 (최대 2개) | |

### RepositoryCompareResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `items` | RepositoryCompareItem[] | false | 비교 대상 레포지토리들의 정보 목록 | |

### RepositoryCompareItem
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | 내부 Repository ID | |
| `fullName` | string | false | owner/repo | |
| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
| `claims` | string[] | false | README Claim 목록 | |
| `evidenceSignals` | string[] | false | 구현 근거 신호 목록 | |
| `riskSignals` | string[] | false | Risk 후보 신호 목록 | |
| `communitySummary` | string | true | 커뮤니티 피드백 요약 | |

### TrendBucketResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `period` | string | false | 기간 | |
| `bucket` | enum | false | trending, active, new, popular, community | |
| `title` | LocalizedText | false | 버킷명 | |
| `description` | LocalizedText | false | 버킷 설명 | |
| `sort` | string | false | 적용 정렬 | |
| `items` | RepositoryListItem[] | false | 레포지토리 목록 | |

### ReportDocumentResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `reportId` | string | false | 리포트 ID | |
| `periodType` | enum | false | weekly, monthly | |
| `periodStart` | date | false | 기간 시작 | |
| `periodEnd` | date | false | 기간 종료 | |
| `title` | LocalizedText | false | 제목 | |
| `body` | LocalizedText | false | 본문 | |
| `highlightRepositories` | RepositoryListItem[] | false | 주요 레포지토리 | |
| `trendKeywords` | string[] | false | 키워드 | |
| `generatedAt` | datetime | true | 생성 시각 | |
| `publishedAt` | datetime | true | 게시 시각 | |
| `status` | enum | false | draft, published, archived | |

### BookmarkResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `bookmarkId` | string | false | 북마크 ID | |
| `repositoryId` | string | false | Repository ID | |
| `repository` | RepositoryListItem | true | 레포지토리 카드 | 목록 조회 시 포함 |
| `bookmarked` | boolean | false | 북마크 여부 | |
| `createdAt` | datetime | false | 생성 시각 | |

### CreateBookmarkRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | Repository ID | |

### UpdateReadStatusRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | Repository ID | |
| `status` | enum | false | UNREAD, READ, FOLLOW_UP | |

### ReadStatusResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | Repository ID | |
| `status` | enum | false | UNREAD, READ, FOLLOW_UP | |
| `readAt` | datetime | true | 읽음 완료 시각 | |

### NotificationResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `notificationId` | string | false | 알림 ID | |
| `repositoryId` | string | true | 관련 Repository ID | |
| `type` | enum | false | RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM | `[추정]` |
| `title` | LocalizedText | false | 제목 | |
| `body` | LocalizedText | false | 본문 | |
| `readAt` | datetime | true | 읽음 시각 | |
| `createdAt` | datetime | false | 생성 시각 | |

### CommunityPostResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `postId` | string | false | 게시글 ID | |
| `boardType` | enum | false | FREE, REPOSITORY | |
| `repositoryId` | string | true | 연결 Repository ID | |
| `title` | string | false | 제목 | 사용자 작성 원문 |
| `body` | string | false | 본문 | |
| `author` | UserResponse | false | 작성자 | 민감 정보 제외 |
| `status` | enum | false | PUBLISHED, HIDDEN, DELETED | |
| `comments` | CommentResponse[] | false | 댓글 목록 | 상세 조회 시 포함 |
| `commentsCount` | integer | false | 댓글 수 | |
| `createdAt` | datetime | false | 작성 시각 | |
| `updatedAt` | datetime | true | 수정 시각 | |

### CreateCommunityPostRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `boardType` | enum | false | FREE, REPOSITORY | |
| `repositoryId` | string | true | 연결 Repository ID | |
| `title` | string | false | 게시글 제목 | |
| `body` | string | false | 게시글 본문 | |

### UpdateCommunityPostRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `title` | string | true | 수정 게시글 제목 | |
| `body` | string | true | 수정 게시글 본문 | |

### CreateCommentRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `body` | string | false | 댓글 본문 | |

### UpdateCommentRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `body` | string | false | 수정 댓글 본문 | |

### CommentResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `commentId` | string | false | 댓글 ID | |
| `postId` | string | false | 게시글 ID | |
| `body` | string | false | 댓글 본문 | |
| `author` | UserResponse | false | 작성자 | |
| `status` | enum | false | PUBLISHED, HIDDEN, DELETED | |
| `createdAt` | datetime | false | 작성 시각 | |
| `updatedAt` | datetime | true | 수정 시각 | |

### CreateReactionRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `targetType` | enum | false | FREE_POST, REPOSITORY_POST, COMMENT | |
| `targetId` | string | false | 대상 ID | |
| `reactionType` | enum | false | LIKE, HELPFUL, TRIED, INSIGHTFUL | |

### ReactionResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `targetType` | enum | false | FREE_POST, REPOSITORY_POST, COMMENT | |
| `targetId` | string | false | 대상 ID | |
| `reactionType` | enum | false | LIKE, HELPFUL, TRIED, INSIGHTFUL | |
| `active` | boolean | false | 반응 활성화 여부 | |

### ReportResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `reportId` | string | false | 신고 ID | |
| `targetType` | enum | false | POST, COMMENT, ANALYSIS, REPOSITORY_CARD | |
| `targetId` | string | false | 대상 ID | |
| `reasonType` | enum | false | ABUSE, SPAM, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER | |
| `description` | string | true | 상세 설명 | |
| `createdAt` | datetime | false | 신고 시각 | |

### CreateReportRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `targetType` | enum | false | POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | |
| `targetId` | string | false | 대상 ID | |
| `reasonType` | enum | false | ABUSE, SPAM, OFF_TOPIC, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER | |
| `description` | string | true | 상세 신고 설명 | |

### AdminReportResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `reportId` | string | false | 신고 ID | |
| `reporter` | UserResponse | true | 신고자 | 노출 범위 `[확인 필요]` |
| `targetType` | enum | false | 대상 유형 | |
| `targetId` | string | false | 대상 ID | |
| `reasonType` | enum | false | 신고 유형 | |
| `description` | string | true | 신고 내용 | |
| `status` | enum | false | 처리 상태 | |
| `actionType` | enum | true | 처리 조치 | |
| `adminMemo` | string | true | 관리자 메모 | |
| `createdAt` | datetime | false | 신고 시각 | |
| `resolvedAt` | datetime | true | 처리 시각 | |

### BatchJobResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `jobId` | string | false | Job ID | |
| `jobType` | enum | false | COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS | |
| `targetId` | string | true | 대상 Repository/Report ID | |
| `status` | enum | false | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | |
| `requestedBy` | string | true | 요청 사용자/Admin ID | |
| `reason` | string | true | 요청 사유 | |
| `startedAt` | datetime | true | 시작 시각 | |
| `completedAt` | datetime | true | 완료 시각 | |
| `errorMessage` | string | true | 실패 메시지 | 내부 메시지 노출 주의 |

### ReanalyzeRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `target` | enum | false | SUMMARY, ANALYSIS, ALL | |
| `reason` | string | false | 재분석 요청 사유 | |
| `force` | boolean | false | 강제 재분석 실행 여부 | |

### ErrorResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `error.code` | string | false | 에러 코드 | |
| `error.message` | string | false | 에러 메시지 | |
| `error.details` | object | true | 상세 정보 | validation errors 등 |

### PageResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `items` | array | false | 현재 page 데이터 | |
| `page` | integer | false | 0-base page index | |
| `size` | integer | false | page size | |
| `totalElements` | integer | false | 전체 데이터 수 | |
| `totalPages` | integer | false | 전체 page 수 | |
| `hasNext` | boolean | false | 다음 page 존재 여부 | |

---

## 8. 상태 코드 정책

| Status | 사용 상황 |
|---|---|
| 200 | 조회/수정 성공 |
| 201 | 생성 성공 |
| 204 | 삭제 성공 |
| 400 | 잘못된 요청 |
| 401 | 인증 필요 |
| 403 | 권한 없음 |
| 404 | 리소스 없음 |
| 409 | 중복/상태 충돌 |
| 422 | 유효성 검증 실패 |
| 429 | Rate Limit |
| 500 | 서버 오류 |
| 503 | 외부 API/AI 서비스 장애 |

---

## 9. MVP API와 후속 API 구분

| API | MVP 포함 여부 | 이유 | 후속 확장 |
|---|---|---|---|
| Auth/User API | 포함 | 로그인과 권한 판단 필요 | 세션 방식 고도화 |
| Repository 목록/상세 | 포함 | 핵심 탐색 기능 | 검색 인덱스/고급 필터 |
| Repository 비교 | 포함 | MVP 요구사항 반영 | 상세 비교/차트 |
| Repository 제보 | 후속 또는 MVP 후반 | 중간 우선순위 | 후보 검수 워크플로우 |
| Explore/Trend | 포함 | 5대 버킷 핵심 | 개인화 추천 |
| Explore Reports | 포함 | 주간/월간 리포트 | topic별 리포트 |
| Summary 조회 | 포함 | 1차 요약 핵심 | 이력 조회 |
| Analysis 조회/상태 | 포함 | 2차 분석 핵심 | 버전 비교/SSE |
| Interest API | 포함 | 북마크/읽음 핵심 | 컬렉션/태그 |
| Notification API | MVP 일부 또는 후속 | F12 중간 우선순위 | 이메일/푸시 |
| Community API | 포함 | 커뮤니티 필수 | 대댓글/첨부 |
| Report API | 포함 | 신고/오류 제보 | evidence suggestion workflow |
| Admin API | 포함 | 신고 처리/재분석/숨김 | 세부 권한 분리 |
| Batch Management API | MVP 일부 | 운영 확인 필요 | StepExecution 상세 |

---

## 10. OpenAPI 작성 기준

- OpenAPI 3.0.3 기준으로 작성한다.
- 핵심 MVP endpoint는 request/response schema까지 작성한다.
- 후속 API는 path와 간단한 schema 수준으로 작성 가능하다.
- `components.schemas`에 주요 DTO를 정의한다.
- `components.responses`에 공통 에러 응답을 정의한다.
- `components.securitySchemes`에 인증 방식 후보를 정의한다.
- 인증 방식이 미정이면 주석으로 `[확인 필요]` 표시한다.
- YAML 문법이 깨지지 않게 작성한다.

---

## 11. 후속 확인 필요 사항

| 항목 | 확인 필요 내용 | 영향 |
|---|---|---|
| 세션 전달 방식 | Header 방식 vs Cookie 방식 | 인증/CSRF/CORS/OpenAPI security |
| pagination 방식 | page 방식 vs cursor 방식 | 목록 API 응답 구조 |
| 다국어 응답 방식 | LocalizedText 전체 반환 vs `lang` 단일 반환 | DTO 크기, 프론트 처리 |
| 관리자 API 세부 권한 | ADMIN 단일 권한 vs MODERATOR/ADMIN 분리 | 권한 모델 |
| Rate Limit 정책 | 사용자 API, Admin API, 제보/신고 API 제한값 | 429 응답, Abuse 방지 |
| API versioning | `/api/v1` 도입 여부 | 장기 호환성 |
| OpenAPI 자동 생성 여부 | Springdoc 기반 자동 생성 vs 수동 계약 우선 | 문서 유지보수 |
| 프론트엔드 기술 스택 | SPA/SSR, OAuth Callback 처리 방식 | 인증 플로우 |
| Repository ID 정책 | 내부 UUID vs GitHub repo id 기반 | URL 안정성 |
| Summary/Analysis history | 최신 결과만 조회 vs 이력 조회 | API 확장 |
| Batch Job ID 매핑 | Spring Batch JobExecution ID 노출 여부 | 운영 API 설계 |
| 숨김/삭제 정책 | soft delete 기준, 관리자 복구 가능 여부 | 커뮤니티/Admin API |
| 알림 MVP 포함 범위 | 사이트 내 알림만 MVP 포함할지 | Notification API 우선순위 |
| 사용자 재분석 요청 | ADMIN 전용 유지 vs USER 제한적 요청 허용 | 비용/운영 정책 |
