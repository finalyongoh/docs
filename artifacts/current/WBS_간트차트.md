# WBS & 간트 차트

본 문서는 AgentHub MVP 프로젝트의 구축 일정을 도출하고 관리하기 위한 작업 분할 구조(WBS) 및 간트 차트이다. 총 8주의 개발 및 안정화 기간을 가정하여 작성되었다.

## 1. WBS (Work Breakdown Structure)

| 대분류 | 중분류 | 작업 내용 (Task) | 기간 (공수) | 산출물 |
| :--- | :--- | :--- | :--- | :--- |
| **1. 기획 및 설계** | 1.1 요구사항 정의 | 기능 및 비기능 요구사항 정의서 확정 | 1~3일 | 요구사항정의서.md |
| | 1.2 아키텍처 설계 | 시스템 정의 및 DB/API 구조 설계, 다이어그램 구축 | 4~7일 | 시스템설계서.md, DB_SCHEMA.md |
| **2. 인프라 & 인증** | 2.1 개발 환경 구성 | Spring Boot, DB 연동 및 기본 뼈대 코드 생성 | Week 2 (초기) | 소스 코드 Repository |
| | 2.2 인증 & 세션 관리 | GitHub OAuth 소셜 로그인 및 JWT 발급/검증 구현 | Week 2 (말기) | SecurityConfig, JWT 필터 |
| **3. 데이터 수집** | 3.1 GitHub API 연동 | 레포지토리 메타데이터 및 README 수집 Client 개발 | Week 3 (초기) | GitHubApiClient |
| | 3.2 수집 배치 구축 | Spring Batch 기반 12시간 주기 수집 (Collector Step) 개발 | Week 3 (말기) | RepositoryBatchJob |
| **4. AI 요약 & 분석**| 4.1 1차 요약 파이프라인 | GPT-4o mini 연동 요약 비동기 파이프라인 개발 | Week 4 | SummaryService |
| | 4.2 2차 분석 에이전트 | 백그라운드 큐, ReAct 기반 Repository Map 탐색 에이전트 개발 | Week 5 | AnalysisAgent |
| **5. 커뮤니티 개발** | 5.1 관심 관리 & 알림 | 북마크, 읽음 상태 저장 및 관심 변경 시 알림 API 개발 | Week 6 (초기) | ReadStatus & Noti API |
| | 5.2 자유게시판 & 댓글 | 게시판/토론방 작성, 수정, 삭제 및 댓글/반응 API 개발 | Week 6 (말기) | Community API |
| **6. 관리자 & 다국어**| 6.1 관리자 제어 기능 | 부적절 콘텐츠 숨김/삭제 및 강제 재분석 API 개발 | Week 7 (초기) | Admin API |
| | 6.2 다국어 지원 (i18n)| ko/en 다국어 다이어그램/리소스 다국어 처리 구현 | Week 7 (말기) | i18n 리소스 팩 |
| **7. 검증 및 출시** | 7.1 통합 및 성능 테스트 | API/Batch 성능 진단, Rate Limit 대응 상태 검증 | Week 8 (초기) | 테스트 시나리오 & 결과 |
| | 7.2 안정화 & 배포 | 검증 완료된 패키지 빌드 및 클라우드 인프라 배포 | Week 8 (말기) | 운영 배포 완료 |

## 2. 간트 차트 (Mermaid)

```mermaid
gantt
    title AgentHub MVP 개발 및 구축 일정 (8주)
    dateFormat  YYYY-MM-DD
    axisFormat  W%V (W%W)

    section 1. 기획 및 설계
    요구사항 정의 & 아키텍처 설계     :active, des1, 2026-06-22, 7d

    section 2. 인프라 & 인증
    개발 환경 및 DB 구축          : des2, after des1, 3d
    GitHub OAuth & JWT 인증 구현  : des3, after des2, 4d

    section 3. 데이터 수집 파이프라인
    GitHub API 연동 Client 개발  : des4, after des3, 3d
    Spring Batch 수집 배치 구축     : des5, after des4, 4d

    section 4. AI 분석 파이프라인
    1차 요약 비동기 파이프라인 개발   : des6, after des5, 7d
    2차 ReAct 기반 Repository Map 탐색 에이전트 개발  : des7, after des6, 7d

    section 5. 커뮤니티 & 알림 API
    북마크 및 관심 변경 알림 구현    : des8, after des7, 3d
    자유게시판 및 댓글 API 개발      : des9, after des8, 4d

    section 6. 관리자 기능 및 i18n
    콘텐츠 제어 및 수동 재분석 API    : des10, after des9, 3d
    i18n 다국어 적용 및 다이어그램 전환 : des11, after des10, 4d

    section 7. 검증 및 출시
    종합 통합 테스트 및 성능 튜닝     : des12, after des11, 4d
    인프라 안정화 및 MVP 공식 배포    : des13, after des12, 3d
```

## 3. 핵심 마일스톤

- **M1 (2주차 종료일)**: 사용자 인증 및 기본 DB 구조가 정상 동작하는 최초 백엔드 빌드 완성.
- **M2 (4주차 종료일)**: GitHub API 주기적 수집 배치와 GPT-4o mini 기반 1차 요약 메타데이터 생성 자동화 완성.
- **M3 (5주차 종료일)**: ReAct 기반 Repository Map 탐색 에이전트 연동 완료 (AI 핵심 분석 파이프라인 완료).
- **M4 (6주차 종료일)**: 커뮤니티 및 알림 API 개발 및 전체 비즈니스 로직 연동 완료.
- **M5 (8주차 종료일)**: 종합 성능 검증(Rate Limit 대응 등) 및 다국어 지원 적용 완료 후 클라우드 스테이징 배포.
