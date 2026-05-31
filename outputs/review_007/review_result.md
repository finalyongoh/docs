# 리뷰 결과: review_007

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-01T00:37:00

## 1. 요약
본 리뷰는 최신 평가 기준인 [criteria_v0.9.yaml](file:///home/rdpuser/Documents/AgentHub/docs/criteria/criteria_v0.9.yaml)을 기반으로, 4대 산출물([시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md), [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md), [유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md), [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md))을 대상으로 수행된 통합 정합성 및 구현 가능성 검토입니다. 
분석 결과, 상위 시스템정의서의 수집 요건 범위와 하위 요구사항정의서/설계서 간의 갭(Gap)이 발견되었으며, 시스템설계서 내부에서 확인 필요(TBD) 상태로 남겨져 백엔드 아키텍처/데이터 설계의 구체적 완결성을 저해하는 3건의 주요 이슈(Major 1건, Minor 2건)가 식별되었습니다.

## 2. 입력 산출물 상태
- **[시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md)**: 무결함 (기존 부정 서술 보완 및 제약사항 추가가 완료된 최신 상태)
- **[요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md)**: 미흡 (사용자 제보 요건 누락)
- **[유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md)**: 무결함 (비교 제약 및 권한 구분이 명세된 최신 상태)
- **[시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)**: 미흡 (월간 리포트 생성 스펙 부재, 자유게시판/토론방 DB 구조 불일치 및 TBD 방치)

## 3. 핵심 이슈

### [issue_014] 자유게시판과 레포 토론방의 정보 구조 및 DB 설계 불명확
- **심각도**: Major
- **관점**: 실행 가능성 / 구현 가능성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.3 테이블 정의 & 18. 확인 필요 사항 (33번)
- **이유**: 설계서 7장 데이터 설계에서는 `community_posts` 테이블 하나로 통합 설계(repository_id nullable)하여 자유게시글과 토론방 글을 단일 구조로 처리하도록 제시하고 있으나, 정작 18장 33번 확인 필요 사항에서는 정보 구조 구정을 미확정(TBD) 상태로 열어두어 두 개의 서비스 모델의 데이터 정합성과 물리 설계가 완전히 매듭지어지지 않았습니다.
- **영향**: 물리 데이터베이스 설계 및 프론트/백엔드 API 컨트롤러 구현 시, 자유게시판의 글목록과 레포지토리별 토론방 글목록의 쿼리 튜닝, 인덱싱 설계(특히 repository_id 복합인덱스 필요성 등) 및 UI 매핑에 오버헤드와 재작업 비용이 발생할 수 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.3장 데이터 테이블 설계에 자유게시판과 레포 토론방의 데이터 분리 명세 또는 인덱스(INDEX) 설계 방침이 확정 명시되었는지 확인.

---

## 4. 확인 질문
*현재 단계에서 정보가 불충분하여 판단을 보류했거나 추가 확인이 필요한 사항은 없습니다.*

---

## 5. 수정 권장 항목

### [issue_012] 사용자 제보 repo URL 등록 기능의 요구사항 스코프 누락
- **심각도**: Minor
- **관점**: 정합성
- **위치**: [시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md) > 10.3 초기 수집 대상 발견 원칙 & [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 18. 확인 필요 사항 (34번)
- **이유**: [시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md) 10.3장에는 초기 수집 대상 발견 원칙 중 하나로 '로그인 사용자의 repo URL 제보'가 명문화되어 있으나, [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) 기능 요구사항 목록에는 이에 해당하는 기능 정의가 빠져 있으며, [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 34번 확인 필요 사항으로 방치되어 있습니다.
- **영향**: 정의서 상의 수집 범위(Scope)와 실제 개발 기능 요건이 일치하지 않아 구현 단계에서 사용자 제보 처리 로직 및 UI 개발 범위가 혼선에 빠질 위험이 있습니다.
- **재검토 조건**: [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md)에 로그인 사용자의 repo 제보 요구사항이 명시되고, [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 18장 34번 항목이 해결됨으로 조율되었는지 확인.

### [issue_013] 월간 리포트(Monthly Report) 생성 스펙 및 집계 아키텍처 누락
- **심각도**: Minor
- **관점**: 정합성
- **위치**: [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) > F02 & [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 18. 확인 필요 사항 (35번)
- **이유**: [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md) F02에서는 주간 및 '월간' 트렌드 리포트 조회를 명세하고 있으나, 시스템정의서와 시스템설계서 4장/5장/9장 등에서는 Report Worker의 주요 대상 및 리포트 기본 단위를 주간(Period/Weekly) 리포트 위주로만 설계하고 월간 리포트 집계 범위는 18장 35번 확인 필요 사항으로 미확정 방치했습니다.
- **영향**: 데이터 집계 배치 설계 시 월간 리포트의 기간 집계 범위, 생성 트리거(스케줄) 및 DB 저장 구조가 누락되어 월간 리포트 조회 시 실시간 무거운 쿼리가 돌거나 아예 동작하지 않을 리스크가 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)에 월간 리포트 집계 주기(예: 매월 1일 자정 생성) 및 데이터 생성 스펙이 명시되었는지 확인.

---

## 6. 과잉 / 삭제 권장 항목
*리뷰 대상 산출물 중 과도하거나 중복 명세된 스펙은 식별되지 않았습니다.*

---

## 7. 재검토 조건 요약
1. `issue_012`: [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md)에 사용자 repo 제보 요건이 F25로 추가되고, [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)의 확인 필요 사항 34번이 해결 완료되었는지 여부.
2. `issue_013`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) Report Worker 및 확인 필요 사항 35번에서 월간 리포트의 구체적 생성 주기와 집계 아키텍처가 동기화 명시되었는지 여부.
3. `issue_014`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)의 데이터 설계 테이블이 자유게시글(`free_posts`)과 토론글(`repository_posts`)로 분리 또는 인덱스(INDEX) 튜닝 가이드가 추가되고 확인 필요 사항 33번이 완결되었는지 여부.

---

## 8. 기준 개선 후보
- **기능 스코프 검증 규칙**: 상위 문서(정의서/기획서)에서 '사용 가능 기능'으로 예시된 부분이 하위 기능 요건 목록(PRD)에서 완전히 무시된 경우가 있는지 교차 정합성 평가 강제를 Criteria에 수립할 것을 제안합니다.
