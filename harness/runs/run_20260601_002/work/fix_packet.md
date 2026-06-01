# Fix Packet: run_20260601_002

## Agent Task
Apply auto_fix suggestions to artifacts/current/*.md. Do not apply approval_required or question_required changes; write proposals/questions for them. Work only in `artifacts/current/`. Do not edit root docs, criteria, prompts, or harness rules. Do not mark issues resolved.

## Mode
auto-and-proposal

## Current Artifact Hashes
```json
[
  {
    "name": "시스템정의서.md",
    "path": "artifacts/current/시스템정의서.md",
    "sha256": "d917d33b4ff56667a43823aef6d3a54deecb97d64418fc5beff3ed1ca04b35a4"
  },
  {
    "name": "요구사항정의서.md",
    "path": "artifacts/current/요구사항정의서.md",
    "sha256": "12133ba5e41fdfc9948993f5e126b5afb9c65ab63acc71e5ec2eaecde70ba9f3"
  },
  {
    "name": "유즈케이스.md",
    "path": "artifacts/current/유즈케이스.md",
    "sha256": "804fb558ce895268d043ae4a9a1dd2248f8a9b815fde4a4a08d3cbd92125e5a1"
  },
  {
    "name": "시스템설계서.md",
    "path": "artifacts/current/시스템설계서.md",
    "sha256": "f44ecc2fbb2a0372dd557ffa4b59b07864799cfc99c6cada0aa1046a8d4ca409"
  }
]
```

## Fix Plan
# Fix Plan: run_20260601_002

본 수정 계획서는 리뷰 과정을 통해 도출된 총 6건의 이슈를 효율적으로 해결하기 위해 원본 문서의 기획 의도를 보존하는 **최소 변경 수정안**을 제안합니다.

---

## 1. 수정 제안 요약 목록

| 제안 ID | 연관 이슈 ID | 대상 산출물 > 섹션 | 변경 유형 | 위험도 (Risk) | 승인 필요 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fix_001` | `issue_001` | 유즈케이스.md > 전체 | 재구성 | `auto_fix` | No |
| `fix_002` | `issue_002` | 시스템설계서.md > 3.1 & 6장 | 추가 | `auto_fix` | No |
| `fix_003` | `issue_003` | 시스템설계서.md > 14장 & 11.2 | 명확화 | `auto_fix` | No |
| `fix_004` | `issue_004` | 시스템정의서.md > 여러 섹션 | 명확화 | `auto_fix` | No |
| `fix_005` | `issue_005` | 시스템설계서.md > 18장 | 재구성 | `auto_fix` | No |
| `fix_006` | `issue_006` | 요구사항정의서.md > F06 | 명확화 | `approval_required` | Yes |

---

## 2. 제안별 상세 내역 및 수정 전/후 예시

### [fix_001] 유즈케이스 다이어그램과 본문 시나리오 정합성 정렬 및 누락 추가
*   **대상 산출물**: `유즈케이스.md`
*   **변경 유형**: 재구성
*   **변경 방향**: 유즈케이스 다이어그램의 UC 식별자(UC1~14)를 본문의 UC-01~09 체계와 정합하게 일치시키고, 다이어그램에 존재하는 관리자/시스템 액터 관련 기능의 세부 시나리오를 본문에 추가합니다.
*   **수정 전/후 예시**:
    ```markdown
    [수정 전]
    유즈케이스.md 다이어그램의 노드 목록(UC1~UC14)과 본문의 상세 명세 목록(UC-01~UC-09) 불일치.

    [수정 후]
    - 다이어그램의 UC 노드 표기 방식을 본문 식별자 구조에 맞추어 UC-01 ~ UC-09로 재정의.
    - 관리자 및 시스템 액터의 상세 시나리오 추가 기술:
    ---
    ## UC-07. 레포지토리 수집·분석·갱신 (시스템 / 관리자)
    ...
    ## UC-10. 커뮤니티 관리 (관리자)
    ### 목적
    관리자는 부적절한 게시글 및 댓글을 숨김 또는 삭제 처리한다.
    ...
    ```
*   **재검토 조건**: 다이어그램의 모든 노드가 본문 상세 명세에 동일 ID 및 명칭으로 존재하고, 관리자/시스템 세부 시나리오가 채워져 있을 것.

---

### [fix_002] F25(사용자 repo 제보) 요구사항의 설계 반영 및 API 추가
*   **대상 산출물**: `시스템설계서.md` > 3.1 & 6장
*   **변경 유형**: 추가
*   **변경 방향**: 요구사항 F25에 대한 설계 추적성을 완성하기 위해, 3.1 반영 현황 표에 F25를 추가하고 6장 인터페이스 설계에 제보 등록용 API 규격을 반영합니다.
*   **수정 전/후 예시**:
    ```markdown
    [수정 전]
    - 3.1 표 및 6.1 API 목록에 F25 누락.

    [수정 후]
    - 3.1 기능 요구사항 반영 현황 표에 행 추가:
    | F25 | 커뮤니티 | 사용자 repo 제보 | 로그인 사용자는 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보할 수 있어야 한다. | 5, 6, 7장 | 반영 | - |

    - 6.1 인터페이스 목록에 행 추가:
    | Repository Suggest API | 내부 | Web UI | API 서버 | HTTPS/REST [추정] | repo_url | suggest status | 401, 400 |

    - 6.2.10 레포지토리 제보 API 명세 신설:
    #### 6.2.10 레포지토리 제보 API
    - Method: POST
    - Endpoint: /api/repositories/suggest
    - Description: 로그인 사용자가 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보한다.
    - Request: { "repositoryUrl": "string" }
    - Response: { "suggestId": "string", "status": "SUBMITTED" }
    ```
*   **재검토 조건**: 3.1 요구사항 반영 현황 표와 6장 API 설계 목록에 F25 제보 관련 행과 API 명세가 정상 포함될 것.

---

### [fix_003] Database 미정 상태에 따른 기술 의존성 표현 조율
*   **대상 산출물**: `시스템설계서.md` > 14장 & 11.2
*   **변경 유형**: 명확화
*   **변경 방향**: Database 종류가 미확정 상태이므로, PostgreSQL 및 GIN 인덱스를 기정사실화한 표현을 DBMS 확정 전까지 일반 텍스트 인덱싱 기법으로 변경하거나 의존 관계 표시([확인 필요])를 추가합니다.
*   **수정 전/후 예시**:
    ```markdown
    [수정 전]
    2725: |Search Engine|PostgreSQL Full-Text Search 및 GIN Index|레포 검색 3초 이내 응답 보장|...
    2821: |5|Search Index 도입 여부|해결 완료: PostgreSQL Full-Text Search GIN 인덱스...|

    [수정 후]
    2725: |Search Engine|[확인 필요] (DBMS 확정 후 결정. PostgreSQL 채택 시 Full-Text Search GIN 인덱스 검토)|레포 검색 3초 이내 응답 보장|...
    2821: |5|Search Index 도입 여부|[확인 필요] (DBMS 확정 결과에 따라 적합한 Full-Text 검색 인덱스 적용 예정)|...
    ```
*   **재검토 조건**: 14장 기술 스택 표와 18장 확인 필요 사항의 특정 DB 종속 표현이 완화 또는 [확인 필요] 상태로 일치해 있을 것.

---

### [fix_004] 시스템정의서 내 부정적 서술형 표현(Negative definition) 교정
*   **대상 산출물**: `시스템정의서.md` > 여러 섹션
*   **변경 유형**: 명확화
*   **변경 방향**: Clear 품질 기준을 충족하기 위해, 정의서의 여러 파트에 흩어진 `~가 아니라 ~이다`, `~하지 않는다` 구절을 긍정 선언문 구조로 변경합니다.
*   **수정 전/후 예시**:
    ```markdown
    [수정 전]
    - 이 시스템은 특정 repo 하나를 깊게 감사하는 도구가 아니라, Agent Engineering 생태계에서 어떤 repo와 기술 흐름이 나타나고 있는지 빠르게 파악하게 해주는 기술 탐색이다.
    - GitHub API는 사용자 요청을 실시간으로 처리하기 위한 API가 아니다.

    [수정 후]
    - 이 시스템은 Agent Engineering 생태계에서 새로운 repo 및 기술 흐름을 신속히 파악할 수 있도록 구조화된 정보를 제공하는 기술 탐색 서비스이다.
    - GitHub API는 내부 Dataset 구축 및 갱신 목적의 백그라운드 수집 정보원으로 사용한다.
    ```
*   **재검토 조건**: 시스템정의서의 대상 부정형 문장들이 긍정형 문장으로 모두 변경되어 있을 것.

---

### [fix_005] 확인 필요 사항 테이블 마크다운 깨짐 정정 및 리스크 번호 순서 일치
*   **대상 산출물**: `시스템설계서.md` > 18장
*   **변경 유형**: 재구성
*   **변경 방향**: 테이블 마크다운 포맷팅 오류(공백 줄)를 제거하여 표를 복구하고, 누락된 일련번호(1, 9, 10번)를 연속 정렬합니다.
*   **수정 전/후 예시**:
    ```markdown
    [수정 전]
    2815: |번호|확인 필요 항목|필요한 이유|관련 설계 영역|우선순위|
    2816: |---|---|---|---|---|
    2817: 
    2818: |2|Frontend 기술 스택|화면 구현 및 배포 방식 결정 필요|기술 스택, 운영|높음|

    [수정 후]
    |번호|확인 필요 항목|필요한 이유|관련 설계 영역|우선순위|
    |---|---|---|---|---|
    |1|Frontend 기술 스택|화면 구현 및 배포 방식 결정 필요|기술 스택, 운영|높음|
    ... (2~33번까지 빠진 번호 없이 순차 정렬)
    ```
*   **재검토 조건**: 18장 확인 필요 사항의 표가 정상적으로 표시되고 일련번호 순서가 1번부터 시작할 것.

---

### [fix_006] 요구사항 F06(Repository 비교) 우선순위 조정
*   **대상 산출물**: `요구사항정의서.md` > F06
*   **변경 유형**: 명확화
*   **위험도**: `approval_required` (기획/설계 및 일정 리소스 변경 영향으로 사람의 승인 필요)
*   **변경 방향**: F06 요구사항의 우선순위를 '낮음'에서 '중간'으로 상향 조절하여 MVP 범위(MVP 포함)와 우선순위 지정 간의 논리적 동기를 일치시킵니다.
*   **수정 전/후 예시**:
    ```markdown
    [수정 전]
    | F06 | Repository | Repository 비교 | 동시에 최대 3개 레포지토리를 선택하여 핵심 지표(Star, Fork, 업데이트 등) 위주로 단순 비교할 수 있어야 한다. (MVP 포함) | 낮음 |

    [수정 후]
    | F06 | Repository | Repository 비교 | 동시에 최대 3개 레포지토리를 선택하여 핵심 지표(Star, Fork, 업데이트 등) 위주로 단순 비교할 수 있어야 한다. (MVP 포함) | 중간 |
    ```
*   **재검토 조건**: F06의 우선순위가 '중간'으로 수정 완료되어 있을 것.


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "유즈케이스.md > 전체",
    "change_type": "재구성",
    "proposed_change": "유즈케이스 다이어그램의 UC 노드 번호를 본문의 UC-01~UC-09 및 신규 명세 추가에 부합하도록 일치시키고, 관리자 및 시스템 액터의 세부 유즈케이스 명세를 유즈케이스.md에 추가합니다.",
    "example": "[수정 전]\n- 유즈케이스 다이어그램과 본문의 번호/이름이 일치하지 않고, 본문 상세에 관리자/시스템 기능 설명이 누락됨.\n\n[수정 후]\n- 유즈케이스 다이어그램 노드 명칭 수정 (UC-01 ~ UC-09 일치)\n- 관리자/시스템 유즈케이스 상세 시나리오 추가:\n### UC-10. 커뮤니티 관리 (관리자)\n#### 목적\n관리자는 부적절한 게시글 및 댓글을 숨김 또는 삭제 처리하여 서비스 신뢰성을 유지한다.\n...",
    "rationale": "다이어그램과 명세서 간의 정합성을 확보하여 개발자와 테스트 기준을 동기화합니다.",
    "expected_effect": "유즈케이스 시나리오의 오해로 인한 구현 누락 및 검증 실패를 예방합니다.",
    "recheck_condition": "유즈케이스 다이어그램의 모든 UC가 본문 명세서에 1대1 일치하여 존재할 것",
    "change_risk": "auto_fix",
    "change_group_id": "group_usecase_alignment",
    "risk_reason": "설계 및 기획 의도를 보존하면서 번호 및 누락 서술을 일치시키는 정합성 수정에 해당합니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "시스템설계서.md > 3.1 기능 요구사항 반영 현황 및 6. 인터페이스 설계",
    "change_type": "추가",
    "proposed_change": "요구사항 반영 현황 표에 F25를 반영 상태로 기재하고, 6.1 인터페이스 목록 및 6.2 API 상세에 로그인 사용자의 repo 제보 API 규격을 추가 기술합니다.",
    "example": "[수정 전]\n- 3.1 표 및 6장 API 목록에 F25 누락.\n\n[수정 후]\n- 3.1 반영 현황 표 추가:\n| F25 | 커뮤니티 | 사용자 repo 제보 | 로그인 사용자는 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보할 수 있어야 한다. | 5, 6, 7장 | 반영 | -\n- 6.1 인터페이스 목록 추가:\n| Repository Suggest API | 내부 | Web UI | API 서버 | HTTPS/REST [추정] | repo_url | suggest status | 401, 400 |",
    "rationale": "상위 요구사항 F25에 대한 하위 설계 매핑 및 구현 기준(API)을 설계서에 명시함으로써 추적성을 만족시킵니다.",
    "expected_effect": "기획 요소를 누락 없이 설계서에 바인딩하여 MVP 범위가 안전하게 구현되도록 유도합니다.",
    "recheck_condition": "시스템설계서 3.1 반영 현황 표 및 6.2 API 상세 명세에 F25와 대응 API 정보가 각각 존재할 것",
    "change_risk": "auto_fix",
    "change_group_id": "group_f25_implementation_plan",
    "risk_reason": "정의된 요구사항 F25를 설계서에 매핑하는 추적성(Traceability) 목적의 수정입니다.",
    "affected_areas": [
      "system_design",
      "api"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "시스템설계서.md > 14. 기술 스택 및 11.2 캐싱 전략",
    "change_type": "명확화",
    "proposed_change": "데이터베이스 종류 미정 상태에 부합하도록, PostgreSQL 및 GIN 인덱스 확정 표기를 데이터베이스 종류 확정 후 검토될 대상([확인 필요])으로 조정하여 명기합니다.",
    "example": "[수정 전]\n- 2725: |Search Engine|PostgreSQL Full-Text Search 및 GIN Index|...\n- 2821: |5|Search Index 도입 여부|해결 완료: PostgreSQL...\n\n[수정 후]\n- 2725: |Search Engine|[확인 필요] (DBMS 확정 후 결정. PostgreSQL 채택 시 GIN 인덱스 검토)|...\n- 2821: |5|Search Index 도입 여부|[확인 필요] (DBMS 확정 결과에 따라 적합한 Full-Text 검색 인덱스 적용 예정)|...",
    "rationale": "선행 결정사항(Database 종류)과 후행 상세 기술(GIN 인덱스)의 논리적 종속성을 올바르게 설계서에 나타냅니다.",
    "expected_effect": "최종 DB 기술 선정 단계에서 발생할 수 있는 설계적 모순 및 전면 수정 리스크를 줄입니다.",
    "recheck_condition": "특정 DB(PostgreSQL) 의존 서술이 DB 미확정 상태에 어울리게 조율되거나 DB가 먼저 확정될 것",
    "change_risk": "auto_fix",
    "change_group_id": "group_db_spec_alignment",
    "risk_reason": "설계적 선후관계 모순을 바로잡고 문서의 서술을 논리적으로 조정하는 작업입니다.",
    "affected_areas": [
      "system_design"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "시스템정의서.md > 5.1, 7.1.1, 10.1, 10.4 등",
    "change_type": "명확화",
    "proposed_change": "시스템정의서의 부정적 대비 표현을 Clear 품질 기준을 준수하는 긍정 선언문(Positive definition)으로 전면 교정합니다.",
    "example": "[수정 전]\n- 이 시스템은 특정 repo 하나를 깊게 감사하는 도구가 아니라, Agent Engineering 생태계에서 어떤 repo와 기술 흐름이 나타나고 있는지 빠르게 파악하게 해주는 기술 탐색이다.\n- GitHub API는 사용자 요청을 실시간으로 처리하기 위한 API가 아니다.\n\n[수정 후]\n- 이 시스템은 Agent Engineering 생태계에서 새로운 repo 및 기술 동향을 신속히 파악할 수 있도록 구조화된 정보를 제공하는 기술 탐색 서비스이다.\n- GitHub API는 내부 Dataset 구축 및 갱신 목적의 백그라운드 수집 정보원으로 사용한다.",
    "rationale": "Clear 기준에 명시된 부정적 표현 배제 가이드를 적용하여 문서의 명료성과 일관된 품질을 확보합니다.",
    "expected_effect": "시스템 설계 원칙과 수집 데이터 흐름에 대한 사용자와 개발자의 오해 여지를 차단합니다.",
    "recheck_condition": "지적된 부정적 표현(Negative definition)들이 긍정 서술 형태로 교정되어 있을 것",
    "change_risk": "auto_fix",
    "change_group_id": "group_clear_writing_style",
    "risk_reason": "기획 사양의 변경 없이 문맥의 가독성과 서술 스타일을 개선하는 문서 다듬기입니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_005",
    "linked_issue_id": "issue_005",
    "target_artifact": "시스템설계서.md > 18. 확인 필요 사항",
    "change_type": "재구성",
    "proposed_change": "확인 필요 사항 테이블의 불필요한 줄바꿈을 제거하여 마크다운 표 형식을 수정하고, 누락된 항목 번호를 1번부터 순차적으로 기입하여 일련번호를 맞춥니다.",
    "example": "[수정 전]\n|번호|확인 필요 항목|필요한 이유|관련 설계 영역|우선순위|\n|---|---|---|---|---|\n\n|2|Frontend 기술 스택|...\n\n[수정 후]\n|번호|확인 필요 항목|필요한 이유|관련 설계 영역|우선순위|\n|---|---|---|---|---|\n|1|Frontend 기술 스택|화면 구현 및 배포 방식 결정 필요|기술 스택, 운영|높음|\n... (이후 번호 정렬)",
    "rationale": "문서 파싱 오류로 인한 표 깨짐을 고치고, 유실된 리스크 관리 항목 번호를 정합하게 정렬합니다.",
    "expected_effect": "설계 리스크 추적 시 가독성 및 문서 품질 신뢰도를 향상합니다.",
    "recheck_condition": "확인 필요 사항 표가 정상적으로 파싱/렌더링되며 번호가 누락 없이 순서대로 정렬될 것",
    "change_risk": "auto_fix",
    "change_group_id": "group_markdown_formatting_fix",
    "risk_reason": "단순 문서 마크다운 구문 수정 및 번호 재할당에 해당하는 저위험 정정입니다.",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_006",
    "linked_issue_id": "issue_006",
    "target_artifact": "요구사항정의서.md > F06",
    "change_type": "명확화",
    "proposed_change": "MVP 범위와 조율되지 않는 F06(Repository 비교)의 우선순위를 '낮음'에서 '중간'으로 수정하여 기획 범위 정합성을 확보합니다.",
    "example": "[수정 전]\n| F06 | Repository | Repository 비교 | ... (MVP 포함) | 낮음 |\n\n[수정 후]\n| F06 | Repository | Repository 비교 | ... (MVP 포함) | 중간 |",
    "rationale": "MVP 범위 포함 항목은 최소 '중간' 이상의 우선순위를 갖는 것이 합당하므로, '낮음' 우선순위가 초래하는 개념적 모순을 해결합니다.",
    "expected_effect": "MVP 단계의 명확한 범위 우선순위 설정으로 개발 마일스톤 관리가 정교해집니다.",
    "recheck_condition": "요구사항정의서 F06의 우선순위가 '중간'으로 변경되어 있을 것",
    "change_risk": "approval_required",
    "change_group_id": "group_mvp_scope_priority_alignment",
    "risk_reason": "요구사항 기능의 우선순위 변경은 개발 자원 및 기획 방향성에 영향을 주므로 사람의 검토 및 승인이 필요합니다.",
    "affected_areas": [
      "product_scope"
    ],
    "requires_human_approval": true
  }
]
```

## Fix Log JSON Contract
```json
{
  "fixes": [{
    "change_group_id": "string",
    "suggestion_ids": ["string"],
    "change_risk": "auto_fix | approval_required | question_required",
    "status": "auto_applied | approval_pending | question_pending | approved_applied | skipped",
    "affected_files": [{"path":"artifacts/current/file.md","before_sha256":"string","after_sha256":"string"}],
    "rationale": "string",
    "approval_summary": "string",
    "questions": ["string"]
  }]
}
```
