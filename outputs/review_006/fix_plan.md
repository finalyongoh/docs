# 수정 제안서: review_006

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-05-29T14:27:00

이 문서는 `review_006`에서 식별된 문제점들을 해결하기 위한 구체적인 수정 가이드라인을 제공합니다. 원문의 의도를 보존하면서 최소한의 변경으로 문제를 해결할 수 있는 방향을 제시합니다.

## 수정 가이드라인 목록

### [fix_009] 최종 서비스명(AgentHub) 통일 및 확인 필요 해제
- **연결된 이슈 ID**: issue_009
- **대상 산출물**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%25B2%25AC%EC%84%9C.md) > 1. 문서 개요 & 18. 확인 필요 사항
- **수정 유형**: 명확화
- **제안하는 변경 방향**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%25B2%25AC%EC%84%9C.md)의 시스템 별칭 부분에서 최종 서비스명을 `AgentHub`로 확정 명시하고 18장의 1번 항목을 제거합니다.
- **수정 예시 (Diff)**:
```diff
=== [1. 문서 개요] 수정 내용 ===
- |시스템 별칭|유즈케이스 문서에는 `Agent Engineering Radar` 명칭이 함께 사용됨. 최종 서비스명 통일 필요: `[확인 필요]`|
+ |시스템 별칭|최종 서비스명칭은 `AgentHub`로 확정 및 통일하여 사용함.|

=== [18. 확인 필요 사항] 수정 내용 ===
- |1|최종 서비스명: AgentHub vs Agent Engineering Radar|문서 간 명칭 불일치 해소 필요|전체 문서, UI, API|높음|
+ (해당 1번 항목 행 삭제)
```
- **근거**: 서비스 브랜드 아이덴티티 및 설계서 전반의 용어 일관성을 맞추기 위함.
- **기대 효과**: 화면 설계 및 프레임워크 구현 시 명칭 혼선으로 인한 리팩토링 리스크 예방.
- **재검토 조건**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%25B2%25AC%EC%84%9C.md) 내에서 서비스명이 'AgentHub'로 최종 확정 명시되었는지 확인.

### [fix_010] OAuth Token 암호화 방식, JWT 세션 스펙 및 세분화된 회원 탈퇴 데이터 정책 명시
- **연결된 이슈 ID**: issue_010
- **대상 산출물**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) > 7.5 데이터 보관 정책 & 10.2 보안 설계
- **수정 유형**: 추가
- **제안하는 변경 방향**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md)의 데이터 보관 정책 테이블과 보안 설계 항목의 `[확인 필요]`를 해제하고, 구체적인 암호화 알고리즘(AES-256-GCM), 토큰 만료 스펙, 회원 탈퇴 시 계정 Soft Delete(30일 보관) 및 기여 내역 비식별화 보존 정책을 추가합니다.
- **수정 예시 (Diff)**:
```diff
=== [7.5 데이터 보관 정책] 수정 내용 ===
- |사용자 계정|탈퇴/삭제 정책 `[확인 필요]`|개인정보 처리방침 필요|
+ |사용자 계정|탈퇴 시 Soft Delete(논리 삭제) 처리 후, 오남용 방지 및 복구 지원을 위해 30일 유예 기간 보관 후 영구 삭제(Hard Delete)|개인정보보호법 준수|

- |GitHub OAuth Token|필요한 경우 암호화 저장, 저장 범위 `[확인 필요]`|NF05|
+ |GitHub OAuth Token|DB 저장 시 AES-256-GCM 알고리즘으로 양방향 암호화하여 저장하며, 암호화 키는 KMS(Key Management Service)를 사용해 관리함. 회원 탈퇴 시 즉시 물리적 삭제(Hard Delete) 처리함.|

- |JWT|클라이언트 저장 방식 및 만료 정책 `[확인 필요]`|보안 검토 필요|
+ |JWT|Access Token(만료 1시간, Client LocalStorage 저장), Refresh Token(만료 14일, DB 저장 및 Secure HttpOnly Cookie 제공)|

- |커뮤니티 콘텐츠|삭제/숨김 상태로 관리 `[추정]`|물리 삭제 기준 `[확인 필요]`|
+ |커뮤니티 콘텐츠|탈퇴 시 삭제하지 않고 작성자명을 '탈퇴 회원'으로 비식별화(Anonymize) 처리|데이터 무결성 유지|

=== [10.2 보안 설계] 수정 내용 ===
- |OAuth Token 보호|저장 시 암호화, 최소 Scope 사용|user_auth_tokens|암호화 방식 확인 필요|
+ |OAuth Token 보호|AES-256-GCM 양방향 암호화 적용 및 KMS 연동|user_auth_tokens|반영 완료|

- |JWT 관리|Access Token 만료, Refresh Token 정책 적용 `[추정]`|Auth 모듈|만료 시간 확인 필요|
+ |JWT 관리|Access Token(1시간) 및 Refresh Token(14일) 만료 및 재발급 정책 적용|Auth 모듈|반영 완료|
```
- **근거**: 민감 정보의 오남용을 방지하고 법적 보안 요건(암호화 강제) 및 사용자 데이터 보호 정책을 만족시키기 위함.
- **기대 효과**: 토큰 유출 시 복호화 위협 차단 및 세션 관리의 구체적 표준 아키텍처 제시.
- **재검토 조건**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md)에 AES-256-GCM 암호화 방식 및 JWT 만료 정책이 구체적으로 명시되었는지 확인.

### [fix_011] 외부 API 호출의 최대 재시도 임계값 명시
- **연결된 이슈 ID**: issue_011
- **대상 산출물**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%25B2%25AC%EC%84%9C.md) > 12.4 재시도 정책
- **수정 유형**: 명확화
- **제안하는 변경 방향**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%25B2%25AC%EC%84%9C.md) 12.4장 재시도 정책의 `[추정]` 기재 항목들을 구체적인 지수 백오프 시간 및 최대 재시도 횟수(최대 3회/2회)로 구체화합니다.
- **수정 예시 (Diff)**:
```diff
=== [12.4 재시도 정책] 수정 내용 ===
- |GitHub API|일시적 5xx, 네트워크 오류|exponential backoff `[추정]`|Rate Limit 또는 최대 횟수 초과|
+ |GitHub API|일시적 5xx, 네트워크 오류|최대 3회 지수 백오프 적용 (초기 2초 대기 후 배수 대기)|Rate Limit 감지 또는 최대 3회 실패 시 작업 이월|

- |AI API|timeout, 5xx, 응답 형식 오류|제한 재시도 `[추정]`|토큰 초과, 입력 부적합, 최대 횟수 초과|
+ |AI API|timeout, 5xx, 응답 형식 오류|최대 2회 재시도 (1회 실패 시 5초 대기 후 재시도)|입력 토큰 초과, 최대 2회 실패 시 '분석 실패' 상태 기록|
```
- **근거**: 일시적 네트워크 순단 시 자동 복구성을 부여하는 동시에 무한 재시도로 인한 리소스 낭비 및 시스템 중단을 방지하기 위함.
- **기대 효과**: 네트워크 및 모델 지연 상황에서도 배치 데몬의 동작 안정성과 장애 감내 용량 확보.
- **재검토 조건**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%25B2%25AC%EC%84%9C.md) 12.4장의 재시도 정책에 최대 재시도 횟수(최대 3회/2회) 및 대기 시간 공식이 명문화되었는지 확인.
