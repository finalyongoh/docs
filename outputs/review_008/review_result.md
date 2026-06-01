# 리뷰 결과: review_008

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-01T01:45:00

## 1. 요약
본 리뷰는 최신 평가 기준인 [criteria_v0.9.yaml](file:///home/rdpuser/Documents/AgentHub/docs/criteria/criteria_v0.9.yaml)을 바탕으로 4대 산출물([시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md), [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md), [유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md), [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md))에 대해 정합성 및 구현 가능성을 재검토한 결과입니다. 
이전 리뷰 7번(`review_007`)에서 지적되었던 사용자 제보 기능, 월간 리포트 배치 구동, 커뮤니티 게시글 분리 설계는 정상적으로 보완 완료되었습니다. 다만, 보완된 DB 테이블 분할에 수반되어야 할 **댓글(comments) 테이블의 데이터 무결성 구조(Major 1건)**와 여전히 확인 필요(TBD) 상태로 방치되어 있는 **비교 범위, 트렌드 산식, 알림 상세 정책(Minor 3건)** 등의 총 4건의 주요 이슈가 추가 식별되었습니다.

## 2. 입력 산출물 상태
- **[시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md)**: 무결함 (추가 변경 없음)
- **[요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md)**: 무결함 (사용자 제보 F25 정상 추가 완료)
- **[유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md)**: 무결함 (추가 변경 없음)
- **[시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)**: 미흡 (자유게시판/토론방 댓글 구조 오류 및 비교/랭킹/알림 TBD 방치)

## 3. 핵심 이슈

### [issue_015] 자유게시판 및 레포 토론방 댓글 DB 구조 불일치
- **심각도**: Major
- **관점**: 실행 가능성 / 구현 가능성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.3 테이블 정의 & 7.2 ERD
- **이유**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.3장 데이터 설계에서 게시글은 `free_posts`(자유게시판용)와 `repository_posts`(레포 토론방용)로 물리 분할되었으나, 댓글을 담당하는 `comments` 테이블 정의에서는 외래키 컬럼이 단일 `post_id`만 존재하고 어떤 게시판 글을 가리키는지 구분할 수 있는 관계 설계(예: `post_type` 등)가 누락되어 있습니다. 이로 인해 물리 DB 수준에서 참조 무결성을 맺을 수 없는 모순이 발생합니다.
- **영향**: 데이터베이스 구축 및 ORM/SQL 모델링 시 참조 제약조건(FK Constraints) 오류가 발생하여 댓글 연쇄 삭제(Cascade) 처리 및 게시판별 조회 성능 저하와 데이터 무결성 훼손으로 이어집니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.3장 `comments` 테이블 정의에 댓글이 참조하는 게시판 유형을 명시하는 컬럼(예: `post_type` 추가) 또는 게시판별 댓글 테이블 분할(예: `free_comments` / `repository_comments`) 명세가 확정 명시되었는지 확인.

---

## 4. 확인 질문
*현재 단계에서 정보가 불충분하여 판단을 보류했거나 추가 확인이 필요한 사항은 없습니다.*

---

## 5. 수정 권장 항목

### [issue_016] 레포지토리 비교 기능의 MVP 범위 모호성
- **심각도**: Minor
- **관점**: 명확성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 18. 확인 필요 사항 (32번) & [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) > F06 & [유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md) > UC-09
- **이유**: [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) F06에서 레포 비교는 '낮음' 우선순위로 명시되어 있고, [유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md) UC-09에서는 상세한 동작 방식(최대 3개 제한 등)이 기술되어 있으나, [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 32번에서는 여전히 "MVP 포함 시점 - 일정 조정 가능"으로 미확정(TBD) 상태로 남겨져 있습니다.
- **영향**: 기획 요건과 설계 상의 구현 범위 스코프가 불명확하여 개발 리소스를 불필요하게 낭비하거나 일정이 지연될 수 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 32번 항목이 해결 완료로 처리되어 비교 기능의 MVP 최종 포함 여부가 명확히 확정되었는지 확인.

### [issue_017] 트렌드 점수 공식의 구체성 누락
- **심각도**: Minor
- **관점**: 충분성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 18. 확인 필요 사항 (16번) & [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) > F04
- **이유**: [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) F04에서는 '트렌드 점수 기반 인기 레포 목록 제공'을 우선순위 '높음'으로 규정하고 있으나, [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 16번에서는 트렌드 점수 공식을 확인 필요 사항(TBD)으로 방치하고 있습니다.
- **영향**: 인기 레포 목록 랭킹 알고리즘 및 쿼리 구현이 불가능하여 개발 스코프에 병목이 발생합니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)에 트렌드 점수(예: 최근 커밋 주기, 스타 증가율 가중치 부여식 등)를 구체적으로 계산하는 산식이 명문화되었는지 확인.

### [issue_018] 관심 레포 변경 알림의 이벤트 기준 정책 누락
- **심각도**: Minor
- **관점**: 충분성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 18. 확인 필요 사항 (22번) & [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) > F12 & [유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md) > UC-04
- **이유**: 북마크한 레포지토리의 변동 알림을 발송해야 하나, [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 22번에서는 어떤 변경을 알림으로 보낼지에 대한 구체적인 정책과 기준이 여전히 미확정(TBD) 상태로 남겨져 있습니다.
- **영향**: 알림을 생성할 이벤트 트리거(예: 하루 스타 몇 개 증가, 새 릴리즈 태그 감지 등)의 백엔드 연동 범위가 불분명하여 알림 시스템 개발이 지연될 수 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 알림(Notification) 모듈이나 확인 필요 사항에 변경 알림이 생성되는 구체적인 변동 이벤트 트리거 기준이 명문화되었는지 확인.

---

## 6. 과잉 / 삭제 권장 항목
*리뷰 대상 산출물 중 과도하거나 중복 명세된 스펙은 식별되지 않았습니다.*

---

## 7. 재검토 조건 요약
1. `issue_015`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.3장 `comments` 테이블 정의에 댓글이 어느 게시판을 참조하는지 구분할 수 있는 관계 모델(`post_type` 등) 또는 테이블 분리가 확정 명시되었는지 여부.
2. `issue_016`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 32번 비교 기능 MVP 스코프 포함 여부가 해결로 조율되었는지 여부.
3. `issue_017`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 16번 인기 레포 트렌드 랭킹 점수 공식이 명문화되었는지 여부.
4. `issue_018`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 22번 변경 알림 생성의 변동 트리거 이벤트 기준이 확정되었는지 여부.

---

## 8. 기준 개선 후보
- **데이터베이스 참조 무결성 규칙 검증**: 설계서에서 엔티티/테이블 분할 시 이를 참조하는 종속 엔티티/테이블(예: 댓글 등)의 외래키 및 다형성 식별자가 함께 반영되었는지 검증하는 물리 설계 정합성 검증 강제를 Criteria에 제안합니다.
