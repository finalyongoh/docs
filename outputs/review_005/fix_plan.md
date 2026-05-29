# 수정 제안서: review_005

- **평가 기준 버전**: 0.8
- **수행 일시**: 2026-05-29T13:54:00

이 문서는 `review_005`에서 식별된 문제점들을 해결하기 위한 구체적인 수정 가이드라인을 제공합니다. 원문의 의도를 보존하면서 최소한의 변경으로 문제를 해결할 수 있는 방향을 제시합니다.

## 수정 가이드라인 목록

### [fix_006] 관심 레포 변경 알림의 '실시간' 요건을 시스템 갱신 주기 동기화 요건으로 명확화
- **연결된 이슈 ID**: issue_006
- **대상 산출물**: [요구사항정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md) > F12
- **수정 유형**: 명확화
- **제안하는 변경 방향**: [요구사항정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md) F12의 알림 방식을 '실시간 알림'이 아닌 '시스템 데이터 갱신 배치 주기 연동'으로 변경하여 문맥을 맞춥니다.
- **수정 예시**:
```markdown
[수정 전]
| F12 | 관심 관리 | 관심 레포 변경 알림 | 북마크한 레포의 주요 변화 감지 시, 로그인한 사용자에게 웹 사이트 내 알림창(인앱 알림)을 통해 실시간 알림을 제공해야 한다. (이메일 및 SMS/푸시 발송은 제외) | 중간 |

[수정 후]
| F12 | 관심 관리 | 관심 레포 변경 알림 | 북마크한 레포의 주요 변화 감지 시(시스템 데이터 갱신 배치 주기 연동), 로그인한 사용자에게 웹 사이트 내 알림창(인앱 알림)을 통해 변경 알림을 제공해야 한다. (이메일 및 SMS/푸시 발송은 제외) | 중간 |
```
- **근거**: 시스템의 배치 수집 원칙 및 API Limit 제약 사항과 기능 요건의 정합성을 일치시키기 위함.
- **기대 효과**: 실시간 통신 인프라 요구사항을 배제함으로써 개발 일정 단축 및 리소스 절약.
- **재검토 조건**: [요구사항정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md) F12에서 실시간 알림 표현이 갱신 주기 연동으로 구체화되었는지 확인.

### [fix_007] 레포지토리 비교 기능의 최대 대상 개수 제약 추가
- **연결된 이슈 ID**: issue_007
- **대상 산출물**: [요구사항정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md) > F06 & [유즈케이스.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md) > UC-09
- **수정 유형**: 명확화
- **제안하는 변경 방향**: [요구사항정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md) F06 및 [유즈케이스.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md) UC-09 기본 흐름에 '최대 3개' 개수 제약 스펙을 명시적으로 서술합니다.
- **수정 예시**:
```markdown
[요구사항정의서.md F06 수정 후]
| F06 | Repository | Repository 비교 | 동시에 최대 3개까지의 레포지토리를 선택하여 비교 분석할 수 있어야 한다. | 낮음 |

[유즈케이스.md UC-09 기본 흐름 수정 후]
2. 사용자가 비교 대상이 될 다른 레포지토리를 검색하여 추가한다. (동시 비교는 최대 3개로 제한된다.)
```
- **근거**: UI 레이아웃 및 렌더링 한계를 사전에 명시하여 기획 명확성을 높이고 화면 깨짐 리스크를 예방하기 위함.
- **기대 효과**: 디자인 및 프론트엔드 개발 시 비교 화면 그리드 레이아웃(최대 3열) 설계 경계가 명확해짐.
- **재검토 조건**: [요구사항정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%EC%A0%95%EC%9D%98%EC%84%9C.md) F06과 [유즈케이스.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md) UC-09에 동시 비교 가능 개수가 최대 3개로 제약되었는지 확인.

### [fix_008] UC-05 커뮤니티 참여 유즈케이스의 주요 사용자 및 조회 권한 정합성 보완
- **연결된 이슈 ID**: issue_008
- **대상 산출물**: [유즈케이스.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md) > UC-05
- **수정 유형**: 재구성
- **제안하는 변경 방향**: [유즈케이스.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md) UC-05의 주요 사용자에 비로그인 사용자를 등재하고, 작성에 관한 권한 분기를 기본 흐름에 추가합니다.
- **수정 예시**:
```markdown
[수정 후]
## UC-05. 커뮤니티 참여

### 주요 사용자
- 로그인 사용자
- 비로그인 사용자 (조회만 가능)

### 기본 흐름
1. 사용자가 레포지토리 상세 화면에서 커뮤니티 영역을 확인한다.
2. 사용자는 다른 개발자의 댓글, 후기, 실행 경험을 읽는다.
3. 로그인 사용자는 댓글이나 후기를 작성한다. (비로그인 사용자는 작성 기능이 제한된다.)
...
```
- **근거**: [시스템정의서.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%A0%95%EC%9D%98%EC%84%9C.md)에 명시된 비로그인 사용자의 조회 범위(공개 커뮤니티 피드백 조회 가능)와 유즈케이스 시나리오를 일치시키기 위함.
- **기대 효과**: 사용자 등급별 권한 처리가 유즈케이스에 명확히 반영되어 개발 시 권한 예외 처리가 수월해짐.
- **재검토 조건**: [유즈케이스.md](file:///mnt/c/Users/SSAFY/workspace/AgentHub/docs/%EC%9C%A0%EC%A6%88%EC%BC%80%EC%9D%B4%EC%8A%A4.md) UC-05의 주요 사용자에 비로그인 사용자가 포함되고, 작성 권한 분기 흐름이 기본 흐름에 기술되었는지 확인.
