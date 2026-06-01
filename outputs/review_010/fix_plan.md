# 수정 제안서: review_010

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-01T02:20:00

이 문서는 `review_010`에서 식별된 문제점들을 해결하기 위한 구체적인 수정 가이드라인을 제공합니다. 원문의 의도를 보존하면서 최소한의 변경으로 문제를 해결할 수 있는 방향을 제시합니다.

## 수정 가이드라인 목록

### [fix_021] JWT Access Token의 HttpOnly Cookie 저장 변경
- **연결된 이슈 ID**: issue_021
- **대상 산출물**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.5 데이터 보관 정책 (JWT)
- **수정 유형**: 보완
- **제안하는 변경 방향**: XSS 공격을 통한 Access Token 유출 및 세션 탈취를 방지하기 위해, Access Token의 브라우저 보관 방식을 LocalStorage에서 `Secure, HttpOnly, SameSite` 속성을 포함한 쿠키(Cookie) 저장 또는 클라이언트 인메모리(In-Memory) 보관 방식으로 전환합니다.
- **수정 예시 (Diff)**:
```diff
=== [시스템설계서.md > 7.5 데이터 보관 정책] 수정 내용 ===
- |JWT|Access Token(만료 1시간, Client LocalStorage 저장), Refresh Token(만료 14일, DB 저장 및 Secure HttpOnly Cookie 제공)|보안 강화|
+ |JWT|Access Token(만료 1시간, Secure HttpOnly Cookie 및 Client In-Memory 보관), Refresh Token(만료 14일, DB 저장 및 Secure HttpOnly Cookie 제공)|XSS 탈취 방지 및 보안 강화|
```
- **근거**: 브라우저 보안 규격 상 JavaScript 스크립트를 통한 토큰 강제 탐색 경로를 차단하여, 토큰 유출을 원천적으로 차단하기 위함입니다.
- **기대 효과**: 외부 XSS 주입 공격 시나리오에서도 토큰 유출에 따른 사용자 권한 도용이 방지되어 정보 보안 무결성을 보장할 수 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장에 Access Token의 HttpOnly 쿠키 저장이 명문화되었는지 확인.

---

### [fix_022] ERD 엔티티 분리 및 다이어그램 동기화
- **연결된 이슈 ID**: issue_022
- **대상 산출물**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.2 ERD
- **수정 유형**: 재구성
- **제안하는 변경 방향**: 7.3장의 분리된 테이블 목록(`free_posts`, `repository_posts`)에 발맞춰 7.2장 ERD 다이어그램의 `COMMUNITY_POST` 단일 관계 모델을 독립된 두 개의 엔티티(`FREE_POST`, `REPOSITORY_POST`)로 격리 갱신합니다.
- **수정 예시 (Diff)**:
```diff
=== [시스템설계서.md > 7.2 ERD] 수정 내용 ===
-     USER ||--o{ COMMUNITY_POST : writes
-     REPOSITORY ||--o{ COMMUNITY_POST : discussed
-     COMMUNITY_POST ||--o{ COMMENT : has
-     COMMUNITY_POST ||--o{ REACTION : has
-     COMMENT ||--o{ REACTION : has
+     USER ||--o{ FREE_POST : writes
+     USER ||--o{ REPOSITORY_POST : writes
+     REPOSITORY ||--o{ REPOSITORY_POST : discussed
+     FREE_POST ||--o{ COMMENT : has
+     REPOSITORY_POST ||--o{ COMMENT : has
+     COMMENT ||--o{ REACTION : has
```
- **근거**: 데이터 모델링의 ERD와 물리 테이블 정의서 간의 추적 정합성(Traceability)을 확보하기 위함입니다.
- **기대 효과**: 엔티티 간 관계가 가시적으로 일치하여 논리/물리 데이터베이스 구축 시 혼선이 사라집니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.2장 ERD에 `FREE_POST`와 `REPOSITORY_POST`가 분리 정의되었는지 확인.

---

### [fix_023] 3초 이내 검색을 위한 기술 스택 및 캐싱 확정
- **연결된 이슈 ID**: issue_023
- **대상 산출물**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 14장 기술 스택 & 18. 확인 필요 사항
- **수정 유형**: 추가
- **제안하는 변경 방향**: 3초 이내 검색 성능(NF01)을 만족하기 위해, 검색 기술 스택으로 PostgreSQL Full-Text Search 인덱스 활용 및 Redis 검색 쿼리 결과 캐싱을 결합 적용할 것을 명시하고 18장 5번을 해결 완료 처리합니다.
- **수정 예시 (Diff)**:
```diff
=== [시스템설계서.md > 14장 기술 스택] 수정 내용 ===
- |Search Engine|`[추정] 검색 인덱스 도구`|레포 검색 3초 이내 응답|검색/필터 성능 확보|필터|
+ |Search Engine|PostgreSQL Full-Text Search 및 GIN Index|레포 검색 3초 이내 응답 보장|RDBMS 기본 기능을 활용한 텍스트 인덱싱 성능 최적화|완료|
- |Cache|`[추정] Redis 등`|검색 결과, 세션 보조, Rate Limit 관리|성능 개선|필터|
+ |Cache|Redis|검색 쿼리 결과 캐싱, 세션 관리 및 Rate Limit 관리|인메모리 캐싱을 통한 API 검색 레이턴시 단축|완료|

=== [시스템설계서.md > 18. 확인 필요 사항] 수정 내용 ===
- |5|Search Index 도입 여부|레포 검색 3초 이내 달성 필요|성능, 기술 스택|높음|
+ |5|Search Index 도입 여부|해결 완료: PostgreSQL Full-Text Search GIN 인덱스 및 Redis 캐싱을 통한 3초 이내 검색 성능 보장|성능, 기술 스택|높음|
```
- **근거**: 아키텍처 비기능 요건(NF01)의 타당성을 기술 스택 및 캐싱 아키텍처 설계를 통해 증명하기 위함입니다.
- **기대 효과**: 백엔드 성능 최적화의 기술 스펙이 사전에 고정되어 3초 이내 응답 속도를 안전하게 만족할 수 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 14장에 PostgreSQL Full-Text Search 및 Redis 캐싱 결합 적용이 확정 명시되었는지 확인.
