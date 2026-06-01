# 리뷰 결과: review_009

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-01T02:10:00

## 1. 요약
본 리뷰는 최신 평가 기준인 [criteria_v0.9.yaml](file:///home/rdpuser/Documents/AgentHub/docs/criteria/criteria_v0.9.yaml)을 바탕으로 4대 산출물([시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md), [요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md), [유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md), [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md))에 대해 전체 통합 시스템 점검을 수행한 결과입니다. 
전체적인 비즈니스 기능 및 데이터 아키텍처 정합성은 이전 수정 반영을 통해 고도화되었으나, **사용자 회원 탈퇴 시 발생하는 커뮤니티 데이터 참조 무결성 충돌(Major 1건)**과 **수집 파일 스냅샷의 저작권 및 저장 예산 정책 누락(Minor 1건)** 등의 잠재적 결함이 추가 식별되었습니다.

## 2. 입력 산출물 상태
- **[시스템정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템정의서.md)**: 무결함 (추가 변경 없음)
- **[요구사항정의서.md](file:///home/rdpuser/Documents/AgentHub/docs/요구사항정의서.md)**: 무결함 (추가 변경 없음)
- **[유즈케이스.md](file:///home/rdpuser/Documents/AgentHub/docs/유즈케이스.md)**: 무결함 (추가 변경 없음)
- **[시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)**: 미흡 (회원 탈퇴 처리 시 외래키 무결성 충돌 및 파일 Snapshot 저작권 미정)

## 3. 핵심 이슈

### [issue_019] 사용자 탈퇴 시 커뮤니티 데이터 참조 무결성 및 물리 삭제 충돌
- **심각도**: Major
- **관점**: 실행 가능성 / 구현 가능성 & 정합성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.5 데이터 보관 정책
- **이유**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장의 보관 정책에 따르면, 사용자 계정 탈퇴 시 "30일 유예 기간 보관 후 영구 삭제(Hard Delete)"를 수행하도록 설계되어 있습니다. 반면, 커뮤니티 콘텐츠(게시글/댓글)의 보관 정책에서는 "탈퇴 시 삭제하지 않고 작성자명을 '탈퇴 회원'으로 비식별화하여 데이터 무결성을 유지"한다고 명시하고 있습니다. 물리 데이터베이스 테이블에서 사용자(`users`) 레코드가 Hard Delete되면, 해당 사용자가 작성했던 게시글 및 댓글의 외래키(`user_id`) 참조 무결성이 깨지거나 외래키 제약조건에 의해 탈퇴 처리 자체가 차단되는 오류가 발생합니다.
- **영향**: 회원 탈퇴 배치 및 탈퇴 프로세스 개발 시 외래키 제약조건 위배 에러(Foreign Key Constraint Violation)가 발생하며, 이를 피하기 위해 제약조건을 해제할 경우 데이터베이스 참조 무결성이 무너져 유령 데이터가 누적됩니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장에 회원 탈퇴 시 영구 삭제 방식을 논리적 삭제(Soft Delete, 예: `status = 'WITHDRAWN'` 상태 유지)로 통일하거나, Hard Delete 수행 시 관련 게시글/댓글의 `user_id`를 시스템 기본 비식별 계정 ID(예: `anonymous_user_id`)로 일괄 전환(UPDATE)하는 구체적인 예외 처리 스펙이 명시되었는지 확인.

---

## 4. 확인 질문
*현재 단계에서 정보가 불충분하여 판단을 보류했거나 사용자의 의도 확인이 필요한 질문들입니다.*

---

## 5. 수정 권장 항목

### [issue_020] README 및 주요 파일 스냅샷 저장 범위와 저작권 정책 누락
- **심각도**: Minor
- **관점**: 충분성
- **위치**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) > 7.3 테이블 정의 (`repository_files`) & 7.5 데이터 보관 정책 & 18. 확인 필요 사항 (21번)
- **이유**: 오픈소스 레포지토리의 README 및 주요 설정 파일 스냅샷을 원문 그대로 DB나 스토리지에 지속해서 보관하고자 하나, 설계서에서는 "원문 저장 범위 [확인 필요]" 및 18장 21번의 "저장 비용, 저작권, 분석 재현성 검토 필요"로 방치되어 있어 법적 리스크 및 스토리지 예산 산정이 누락되어 있습니다.
- **영향**: 타인의 오픈소스 코드를 무단 복제하여 보관 및 노출할 때 발생할 수 있는 오픈소스 라이선스/저작권 침해 분쟁 소지가 있으며, 대량의 스냅샷 데이터 누적으로 인프라 저장 비용이 통제되지 않을 리스크가 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md)에 수집 파일 스냅샷의 저장 범위를 텍스트 요약본이나 일부 정적 신호 메타데이터로 제한하는 등 법적 저작권 문제를 방지하고 스토리지 비용을 관리할 수 있는 구체적인 저장 원칙이 수립되었는지 확인.

---

## 6. 과잉 / 삭제 권장 항목
*리뷰 대상 산출물 중 과도하거나 중복 명세된 스펙은 식별되지 않았습니다.*

---

## 7. 재검토 조건 요약
1. `issue_019`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.5장 사용자 계정 및 커뮤니티 데이터 탈퇴 처리 보관 정책에 Hard Delete 시 무결성 에러를 방지할 구체적인 스키마/프로세스 스펙(예: 비식별 시스템 계정 ID로의 FK 일괄 갱신 또는Soft Delete 유지)이 명시되었는지 여부.
2. `issue_020`: [시스템설계서.md](file:///home/rdpuser/Documents/AgentHub/docs/시스템설계서.md) 7.3장 및 7.5장에 수집 파일 snapshot 저장 범위를 제한하거나 라이선스 상의 리스크를 방지할 수 있는 구체적인 보관 예산 및 가이드가 확정되었는지 여부.

---

## 8. 기준 개선 후보
- **회원 탈퇴 개인정보 파기 및 데이터 보존 상충 검증**: 산출물 기획/설계 단계에서 개인정보 파기(탈퇴 계정 삭제) 요건과 커뮤니티 게시물 영구 보존 요건이 충돌할 경우, DB 수준에서의 참조 무결성 및 비식별화 연동 설계를 강제하도록 검증 규칙을 Criteria에 추가할 것을 제안합니다.
