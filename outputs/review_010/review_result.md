# 리뷰 결과: review_010

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-01T02:20:00

## 1. 요약
본 리뷰는 최신 평가 기준인 [criteria_v0.9.yaml](file:///home/rdpuser/Documents/AgentHub/docs/criteria/criteria_v0.9.yaml)을 바탕으로 [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 파일 자체를 면밀히 Deep-Dive 검증한 결과입니다. 
분석 결과, 시스템설계서 자체의 완성도를 저해하는 **JWT Access Token의 브라우저 보관 방식 취약점(Major 1건)**과 **ERD 다이어그램과 테이블 정의 간의 불일치(Minor 1건)**, 그리고 **성능 만족을 위한 검색 인덱싱 기술 미비(Minor 1건)** 등의 주요 결함 3건이 추가 식별되었습니다.

## 2. 입력 산출물 상태
- **[시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md)**: 무결함 (추가 변경 없음)
- **[요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md)**: 무결함 (추가 변경 없음)
- **[유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md)**: 무결함 (추가 변경 없음)
- **[시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)**: 미흡 (JWT XSS 취약점 노출, ERD 엔티티 정합성 불일치 및 검색 기술 모호성 방치)

## 3. 핵심 이슈

### [issue_021] LocalStorage에 JWT Access Token 보관에 따른 XSS 보안 취약점
- **심각도**: Major
- **관점**: 보안 설계 / 실행 가능성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.5 데이터 보관 정책 (JWT)
- **이유**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장의 JWT 보관 정책에 따르면, Access Token을 브라우저의 **`Client LocalStorage`**에 저장하도록 설계하고 있습니다. 브라우저의 LocalStorage는 JavaScript 코드를 통해 직접 읽고 쓸 수 있는 공간으로, 웹 사이트에 악성 스크립트가 유입되는 XSS(크로스 사이트 스크립팅) 공격 발생 시 사용자의 인증 토큰이 무단으로 탈취될 치명적인 보안 리스크를 안고 있습니다.
- **영향**: 악의적인 공격자에 의해 사용자 세션이 완전히 탈취되어 개인정보 유출 및 어뷰징 게시글 작성 등의 2차 피해를 보장할 수 없게 되며, 보안 품질 통과가 불가능해집니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장의 Access Token 보관 방식을 LocalStorage가 아닌, 브라우저가 스크립트로 접근할 수 없도록 `Secure`, `HttpOnly`, `SameSite` 쿠키(Cookie)에 보관하는 방식 또는 인메모리(In-Memory) 보관 방식을 채택하는 설계로 전환 명시되었는지 확인.

---

## 4. 확인 질문
*현재 단계에서 정보가 불충분하여 판단을 보류했거나 추가 확인이 필요한 사항은 없습니다.*

---

## 5. 수정 권장 항목

### [issue_022] ERD 다이어그램과 테이블 정의 간의 엔티티 매핑 불일치
- **심각도**: Minor
- **관점**: 정합성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.2 ERD & 7.3 테이블 정의
- **이유**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.3장 테이블 정의에는 자유게시글(`free_posts`)과 레포별 토론방(`repository_posts`) 테이블이 명확히 쪼개져 있습니다. 그러나 7.2장 ERD 다이어그램 관계도를 보면, 이전 통합 설계의 형태인 단일 **`COMMUNITY_POST`** 엔티티로만 표현되어 있어 실제 분할 테이블 목록과 다이어그램이 불일치합니다.
- **영향**: 백엔드 개발자 및 DB 설계자가 테이블 정의서와 ERD 다이어그램을 대조하며 모델링 작업을 수행할 때, 엔티티 관계에 대한 구조적 혼선과 설계서의 대외적 신뢰성 하락을 유발합니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.2절 ERD 다이어그램 관계도에서 `COMMUNITY_POST` 엔티티가 `free_posts`와 `repository_posts`로 명확히 분리 매핑되도록 업데이트되었는지 확인.

### [issue_023] 검색 성능(3초 이내)을 만족시킬 구체적인 검색 엔진/캐시 기술 정의 미비
- **심각도**: Minor
- **관점**: 충분성 & 성능 설계
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 11.1 성능 목표 & 14장 기술 스택 & 18. 확인 필요 사항 (5번)
- **이유**: 레포지토리 검색 응답 시간 3초 이내 달성(NF01)을 요구하고 있으나, 검색/필터링 인덱스 구축을 위한 수단이 `[추정] 검색 인덱스 도구`로만 기재되어 있고, RDBMS 전문 검색을 쓸 것인지 Elasticsearch 등 전용 툴을 도입할지 확정하지 못하고 TBD 상태로 방치되어 있습니다.
- **영향**: 대량의 레포 메타데이터 및 README 텍스트 데이터 축적 시, 일반 SQL 검색 연산만으로는 3초 이내의 조회 성능 보장이 어려워 서비스 가용 성능에 결함이 발생할 위험이 큽니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 14장 기술 스택 및 18장 5번에 성능 확보를 위한 검색 엔진 및 인덱싱 도구(예: Elasticsearch 도입 또는 RDBMS Full-Text Index 활용)가 공식 확정 명시되었는지 확인.

---

## 6. 과잉 / 삭제 권장 항목
*리뷰 대상 산출물 중 과도하거나 중복 명세된 스펙은 식별되지 않았습니다.*

---

## 7. 재검토 조건 요약
1. `issue_021`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장의 Access Token 보관 정책이 LocalStorage에서 XSS에 안전한 HttpOnly 쿠키 또는 In-Memory 보관 방식으로 수정되었는지 여부.
2. `issue_022`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.2장 ERD 다이어그램에 `free_posts` 및 `repository_posts` 엔티티가 분리 반영되었는지 여부.
3. `issue_023`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 14장 기술 스택 및 18장 5번에 3초 이내 검색을 달성하기 위한 구체적인 인덱싱/검색 기술 방식이 확정 명시되었는지 여부.

---

## 8. 기준 개선 후보
- **JWT 저장 보안 규칙 검증**: 설계서에서 웹/앱의 JWT 저장 위치 지정 시 LocalStorage나 SessionStorage와 같이 XSS 취약점을 안고 있는 영역에 Access Token을 직접 저장하도록 구성된 구조를 차단하고 HttpOnly 쿠키 저장을 의무화하도록 Criteria에 보안 체크리스트를 제안합니다.
