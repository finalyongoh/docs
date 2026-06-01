# AgentHub 산출물 결함 수정 제안서 (Fix Plan)

본 문서는 `run_20260601_001` 세션의 문서 검토(Review) 단계에서 발굴된 7가지 주요 결함을 효과적으로 해결하고 산출물 간의 정합성을 확보하기 위한 구체적인 수정 설계안을 제시합니다.

---

## [fix_001] F25 사용자 repo 제보 요구사항의 설계 및 유즈케이스 누락 개선

### 1. 변경 방향
- `요구사항정의서.md`에 포함되어 있는 F25 요구사항을 `유즈케이스.md`와 `시스템설계서.md`의 기능 매핑 테이블, API 명세, DB 설계에 일관성 있게 추가합니다.
- `repository_proposals` 테이블을 신설하여 제보된 URL과 처리 상태를 관리하도록 설계합니다.

### 2. 구체적인 수정 전/후 마크다운 예시

#### [유즈케이스.md]
- **[수정 전]**:
  - `UC-06. 신고 및 수정 요청`에 제보 관련 명세가 혼합되어 있거나 없음.
- **[수정 후]**: (UC-10 사용자 제보 유즈케이스 신설)
  ```markdown
  ## UC-10. 사용자 레포지토리 제보 (F25 관련)
  ### 목적
  로그인 사용자는 수집 대상에 속하지 않은 새로운 Agent 관련 레포지토리 후보를 제보한다.
  ### 주요 사용자
  - 로그인 사용자
  ### 기본 흐름
  1. 사용자가 '레포 제보' 화면에 진입한다.
  2. 사용자가 대상 GitHub 레포지토리 URL을 입력하고 제보를 제출한다.
  3. 시스템은 URL의 형식 및 중복 여부를 1차 검증한 후 제보 정보를 저장한다.
  ```

#### [시스템설계서.md > 3.1 기능 요구사항 반영 현황]
- **[수정 전]**:
  ```markdown
  |F24|레포지토리 카드 관리|잘못된 카드 숨김 처리|5, 6, 8, 9장|반영|우선순위 높음|
  ```
- **[수정 후]**:
  ```markdown
  |F24|레포지토리 카드 관리|잘못된 카드 숨김 처리|5, 6, 8, 9장|반영|우선순위 높음|
  |F25|사용자 repo 제보|새로운 레포 후보 URL 제보|5, 6, 7장|반영|우선순위 중간|
  ```

#### [시스템설계서.md > 6.2 인터페이스 설계]
- **[수정 후 추가 명세]**:
  ```markdown
  #### 6.2.12 사용자 레포지토리 제보 API
  - Method: `POST`
  - Endpoint: `/api/repositories/proposals`
  - Description: 로그인 사용자가 새로운 Agent 관련 레포지토리 후보 URL을 제보한다.
  - Request:
    ```json
    {
      "repositoryUrl": "string",
      "reason": "string|null"
    }
    ```
  - Response:
    ```json
    {
      "proposalId": "string",
      "status": "RECEIVED"
    }
    ```
  ```

#### [시스템설계서.md > 7.3 테이블 정의]
- **[수정 후 추가 명세]**:
  ```markdown
  |repository_proposals|사용자 제보 레포지토리|proposal_id, user_id, repository_url, status, reason, created_at|proposal_id|user_id|로그인 사용자의 레포 제보 관리 전용 테이블|
  ```

### 3. 기대 효과
- 기획(정의서, 요구사항)과 설계(유즈케이스, 아키텍처, 데이터) 간의 유기적인 연결이 완성되며, 신규 레포지토리 정보의 사용자 기반 확장 기능 구현이 보장됩니다.

---

## [fix_002] 커뮤니티 게시글 및 댓글 관련 CRUD API 누락 보완

### 1. 변경 방향
- `시스템설계서.md` 6.2절 인터페이스 설계에 게시글 목록/상세 조회, 수정, 삭제 API와 댓글 CRUD API를 명확히 설계하여 프론트-백엔드 간 명세를 완성합니다.

### 2. 구체적인 수정 전/후 마크다운 예시
- **[수정 전]**:
  - `6.2.7 커뮤니티 게시글 작성 API`만 설계되어 있음.
- **[수정 후 추가 명세]**:
  ```markdown
  #### 6.2.7-1 커뮤니티 게시글 목록 조회 API
  - Method: `GET`
  - Endpoint: `/api/community/posts`
  - Query Parameters: `boardType=FREE|REPOSITORY`, `repositoryId=string`, `page=int`, `size=int`
  - Response:
    ```json
    {
      "posts": [
        { "postId": "string", "title": "string", "userId": "string", "createdAt": "datetime" }
      ],
      "totalCount": 100
    }
    ```

  #### 6.2.7-2 댓글 작성 API
  - Method: `POST`
  - Endpoint: `/api/community/comments`
  - Request:
    ```json
    {
      "postId": "string",
      "postType": "FREE|REPOSITORY",
      "body": "string"
    }
    ```
  - Response:
    ```json
    { "commentId": "string", "status": "CREATED" }
    ```
  ```

### 3. 기대 효과
- 개발 시 프론트엔드와 백엔드가 소통할 규격이 완비되어 커뮤니티 게시판과 토론방의 핵심 기능이 정상적으로 동작하게 됩니다.

---

## [fix_003] 관심 레포 변경 알림 조회 및 읽음 처리 API 누락 보완

### 1. 변경 방향
- 알림 관련 API를 설계서에 추가하여 사용자가 마이페이지나 상단 알림함에서 알림을 수신하고 지울 수 있게 합니다.

### 2. 구체적인 수정 전/후 마크다운 예시
- **[수정 전]**:
  - `6.2`절에 알림 관련 API 명세가 전혀 없음.
- **[수정 후 추가 명세]**:
  ```markdown
  #### 6.2.10 알림 목록 조회 API
  - Method: `GET`
  - Endpoint: `/api/users/me/notifications`
  - Response:
    ```json
    {
      "notifications": [
        { "notificationId": "string", "title": "string", "body": "string", "readAt": "datetime|null" }
      ]
    }
    ```

  #### 6.2.11 알림 읽음 처리 API
  - Method: `PATCH`
  - Endpoint: `/api/users/me/notifications/{notificationId}/read`
  - Response:
    ```json
    { "notificationId": "string", "read": true }
    ```
  ```

### 3. 기대 효과
- 사이트 내 변경 알림 흐름의 프론트-백 연동이 가능해져 실시간에 준하는 관심 레포 변동 전파가 사용자 경험에 온전히 도달합니다.

---

## [fix_004] 읽음 처리 기능의 요구사항 누락 및 API 보완

### 1. 변경 방향
- `요구사항정의서.md`에 F26 읽음 처리 기능 요구사항을 추가하고, `시스템설계서.md`에 읽음 상태 업데이트 API를 설계하여 정합성을 완성합니다.

### 2. 구체적인 수정 전/후 마크다운 예시

#### [요구사항정의서.md > 2. 기능적 요구사항]
- **[수정 전]**:
  - F25로 테이블 종료.
- **[수정 후]**:
  ```markdown
  | F26 | 관심 관리 | 읽음 처리 | 사용자는 관심 레포에 대한 읽음/안읽음 상태를 표시하고 관리할 수 있어야 한다. | 높음 |
  ```

#### [시스템설계서.md > 6.2 인터페이스 설계]
- **[수정 후 추가 명세]**:
  ```markdown
  #### 6.2.6-1 읽음 상태 변경 API
  - Method: `POST`
  - Endpoint: `/api/users/me/read-statuses`
  - Request:
    ```json
    {
      "repositoryId": "string",
      "status": "READ|UNREAD"
    }
    ```
  - Response:
    ```json
    { "repositoryId": "string", "status": "READ" }
    ```
  ```

### 3. 기대 효과
- 기획상에 널리 퍼져 있던 읽음 처리 기능의 요구사항 기준이 성립되어, 테스트 검증과 실제 API 구현의 미싱링크를 차단합니다.

---

## [fix_005] 관리자용 커뮤니티 통제 및 카드 숨김 API 누락 보완

### 1. 변경 방향
- 어뷰징 댓글/게시글 삭제 API 및 분석 오류를 수반한 레포 카드를 제어하기 위해 관리자 권한을 요하는 카드 숨김 API 스펙을 추가합니다.

### 2. 구체적인 수정 전/후 마크다운 예시
- **[수정 전]**:
  - `6.2.9 관리자 재분석 요청 API`만 존재.
- **[수정 후 추가 명세]**:
  ```markdown
  #### 6.2.9-1 관리자 커뮤니티 게시글 강제 삭제 API
  - Method: `DELETE`
  - Endpoint: `/api/admin/community/posts/{postId}`
  - Error Code: `AUTH_403 (관리자 권한 필요)`

  #### 6.2.9-2 관리자 레포지토리 카드 노출 설정 API
  - Method: `PATCH`
  - Endpoint: `/api/admin/repositories/{repositoryId}/visibility`
  - Request:
    ```json
    { "visible": false, "reason": "string" }
    ```
  ```

### 3. 기대 효과
- 기획상의 관리자 권한과 통제 기능이 아키텍처 상으로 완전하게 보장되어, 서비스의 데이터 품질 유지 및 신속한 운영 대응이 가능합니다.

---

## [fix_006] 품질 지표 기준의 부정적 서술형 표현(Negative definition) 개선

### 1. 변경 방향
- 시스템의 역할과 구성을 보다 직관적이고 목적 지향적으로 인지할 수 있도록, 부정문을 긍정문 및 능동문으로 재구성합니다.

### 2. 구체적인 수정 전/후 마크다운 예시

#### [시스템정의서.md > 10.1 GitHub API의 역할]
- **[수정 전]**:
  ```markdown
  GitHub API는 사용자 요청을 실시간으로 처리하기 위한 API가 아니다. GitHub API는 Agent Explore Dataset을 만들기 위한 데이터 수집원으로 사용한다.
  ```
- **[수정 후]**:
  ```markdown
  GitHub API는 내부 Agent Explore Dataset의 백그라운드 구축을 위한 데이터 수집 용도로 제한하여 사용한다.
  ```

#### [시스템설계서.md > 4.1 전체 아키텍처 설명]
- **[수정 전]**:
  ```markdown
  AgentHub는 사용자 요청마다 GitHub API를 직접 호출하지 않고, GitHub API에서 수집한 데이터를 내부 Explore Dataset에 저장한 뒤 분석 결과와 커뮤니티 데이터를 사용자에게 제공하는 구조를 따른다.
  ```
- **[수정 후]**:
  ```markdown
  AgentHub는 GitHub API에서 수집한 데이터를 내부 Explore Dataset에 저장하고, 이를 통해 분석 결과와 커뮤니티 데이터를 제공하여 API 호출을 최적화하는 구조를 따른다.
  ```

### 3. 기대 효과
- 시스템이 제공하는 본질적인 역할과 성능상 이점이 긍정적이고 명료하게 전달되며, 품질 검증의 기준에 부합하게 됩니다.

---

## [fix_007] comments 테이블의 다형성 외래키 구조 개선

### 1. 변경 방향
- 다형성 외래키 구조로 인한 정합성 손실 우려를 불식시키기 위해 `comments` 테이블을 자유게시판 전용과 레포 토론방 전용 댓글 테이블로 분리합니다.

### 2. 구체적인 수정 전/후 마크다운 예시

#### [시스템설계서.md > 7.3 테이블 정의]
- **[수정 전]**:
  ```markdown
  |comments|댓글|comment_id, post_id, post_type, user_id, body, status, created_at|comment_id|post_id, user_id|post_type 컬럼('FREE' 또는 'REPOSITORY')을 추가하여 다형성 외래키 구조의 식별성 보완|
  ```
- **[수정 후]**:
  ```markdown
  |free_comments|자유게시판 댓글|comment_id, post_id, user_id, body, status, created_at|comment_id|post_id, user_id|free_posts와 1:N 물리 외래키 연결|
  |repository_comments|레포 토론방 댓글|comment_id, post_id, user_id, body, status, created_at|comment_id|post_id, user_id|repository_posts와 1:N 물리 외래키 연결|
  ```

### 3. 기대 효과
- 데이터베이스 수준에서 강한 무결성 제약조건(FK)을 활용할 수 있게 되어 고아 데이터 생성을 예방하고 애플리케이션 레벨의 ORM 매핑 복잡성이 해소됩니다.
