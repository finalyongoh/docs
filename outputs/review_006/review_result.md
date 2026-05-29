# 리뷰 결과: review_006

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-05-29T14:27:00

## 1. 요약
본 리뷰는 `AgentHub` 프로젝트의 새로운 산출물인 [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md)를 대상으로, `criteria_v0.9.yaml` 설계 검사 기준(17대 필수 요건)을 적용해 상세 검토를 수행하였습니다.
설계서는 전반적으로 아키텍처 다이어그램 및 흐름이 잘 구조화되어 있으나, **최종 서비스명의 일관성 결여, 사용자 민감 정보 암호화 및 보관 정책의 미비, 외부 API 연동 시 장애 임계값(재시도 제한 수치) 누락** 등 실질적인 개발 단계 진입 시 오류나 보안 리스크를 유발할 수 있는 Major/Minor 이슈들이 식별되었습니다.

## 2. 입력 산출물 상태
검토된 산출물 목록과 각 문서의 상태는 다음과 같습니다:
- **[시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md)**: 보완 필요 (기존 기획의 명칭 및 보안 요건이 설계에 구체화되지 않고 추정/확인 필요로 방치되어 있어 구현성 보완이 요구됨)

## 3. 핵심 이슈
다음 단계 진행에 실질적인 지장을 주는 Critical/Major 등급의 이슈입니다:

### [issue_010] 민감 정보(OAuth Token/JWT) 보호 및 데이터 보관/파기 정책 설계 누락
- **심각도**: Major
- **관점**: 보안성
- **위치**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) > 7.5 데이터 보관 정책 & 10.2 보안 설계
- **이유**: 비기능 요구사항 NF05(OAuth 토큰 및 JWT 암호화)에서 민감 정보의 안전한 보호를 정의하고 있으나, 설계서 7.5장 데이터 보관 정책과 10.2장 보안 설계에서는 토큰 보관 여부, 암호화 알고리즘, 세션 만료 주기, 탈퇴 시 데이터 파기 방침 등이 모두 `[확인 필요]` 또는 `[추정]`으로 남아 실질적인 보안 설계가 누락되었습니다.
- **영향**: 구현 단계에서 개발자 임의로 보안 수준이 낮거나 표준화되지 않은 방식으로 암호화하여 사용자 토큰 유출 사고 시 책임을 면하기 어렵고, 법적 개인정보 보호 요건을 미충족할 위험이 큽니다.
- **재검토 조건**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 7.5장 및 10장에 OAuth Token의 암호화 방식(AES-256)과 세션 만료 주기 등 구체적인 보안 설계 방침이 명문화되었는지 확인.

### [issue_011] 외부 API 장애 및 배치 처리 실패 시 구체적 재시도 임계값 누락
- **심각도**: Major
- **관점**: 장애 대응성
- **위치**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) > 12.4 재시도 정책
- **이유**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 12.4장 재시도 정책에서 GitHub 및 AI API 연동 실패 시의 재시도 조건이 '지수 백오프 `[추정]`', '제한 재시도 `[추정]`'로만 기술되어 있으며 구체적인 대기 시간(Backoff Time)이나 최대 재시도 제한 횟수(Max Retries)가 명세되지 않았습니다.
- **영향**: 외부 서비스 장애 발생 시 배치 워커가 비정상적인 무한 호출로 GitHub Rate Limit을 과도하게 소모하거나, 시스템 스레드 차단으로 전체 수집 파이프라인이 정지되는 심각한 장애로 이어질 수 있습니다.
- **재검토 조건**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 12.4장에 지수 백오프 및 최대 재시도 횟수(예: 최대 3회) 등의 구체적인 장애 복구 수치가 정의되었는지 확인.

## 4. 확인 질문
정보가 불충분하여 판단을 보류했거나 사용자의 의도 확인이 필요한 질문들입니다:
- (없음)

## 5. 수정 권장 항목
품질 개선을 위해 수정을 적극 권장하는 Minor/Suggestion 등급의 이슈들입니다:

### [issue_009] 최종 서비스명(AgentHub) 통일 불일치 및 확인 필요 방치
- **심각도**: Minor
- **관점**: 일관성
- **위치**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) > 1. 문서 개요 & 18. 확인 필요 사항 (1번)
- **이유**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 1장 문서 개요의 '대상 시스템'과 '시스템 별칭' 항목 및 18장 확인 필요 사항 1번 항목에서 최종 서비스명칭(AgentHub vs Agent Engineering Radar)이 조율되지 않고 `[확인 필요]` 상태로 유지되고 있습니다.
- **영향**: 개발 및 화면 설계 시 서비스 로고, UI 텍스트, 코드 네임스페이스 명명에 혼선이 발생하며 개발 완료 단계에서 명칭 변경으로 인한 리팩토링 리스크가 발생합니다.
- **재검토 조건**: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 내에서 서비스명이 'AgentHub'로 완전히 통일되고 관련 `[확인 필요]` 표시가 해제되었는지 확인.

## 6. 과잉 / 삭제 권장 항목
- (없음)

## 7. 재검토 조건 요약
1. `issue_009`: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 내에서 서비스명이 'AgentHub'로 완전히 통일되고 관련 `[확인 필요]` 표시가 해제되었는지 확인.
2. `issue_010`: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 7.5장 및 10장에 OAuth Token의 암호화 방식(AES-256)과 세션 만료 주기 등 구체적인 보안 설계 방침이 명문화되었는지 확인.
3. `issue_011`: [시스템설계서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84%EC%84%9C.md) 12.4장에 지수 백오프 및 최대 재시도 횟수(예: 최대 3회) 등의 구체적인 장애 복구 수치가 정의되었는지 확인.

## 8. 기준 개선 후보
- 외부 API 차단 및 Rate Limit 한계에 대응하여 지수 백오프와 자동 복구 재시도(Failover Threshold) 한계가 모든 비동기 수집 인터페이스에 구체화되었는지 검사하는 항목을 `criteria_v1.0.yaml`에 보완 반영할 것을 제안합니다.
