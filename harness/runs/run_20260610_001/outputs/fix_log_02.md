# Fix 적용 기록: run_20260610_001

## 자동 적용
- **`group_terminology`**:
  - **적용 내용**: 산출물 전반의 저장소 축약 용어(레포, repo)를 '레포지토리'로 전면 일원화 적용
  - **수정 파일**:
    - `artifacts/current/시스템정의서.md` (before: `2b0846...`, after: `be025c...`)
    - `artifacts/current/요구사항정의서.md` (before: `6ca87f...`, after: `dbc81c...`)
    - `artifacts/current/유즈케이스.md` (before: `c9e698...`, after: `472c8e...`)
    - `artifacts/current/시스템설계서.md` (before: `ea10ba...`, after: `e246d9...`)
  - **근거**: 명세서 명칭 격식 정형화 및 소통 비일관성 방지
- **`group_typo_style`**:
  - **적용 내용**: 시스템정의서의 중복 오타(구현 근거 2회) 및 조사 오류(목록는) 교정, 경어체 문장을 평서체(~다.)로 어조 통일 적용
  - **수정 파일**:
    - `artifacts/current/시스템정의서.md` (before: `2b0846...`, after: `be025c...`)
  - **근거**: 명세서 가독성 및 일관성 확보

## 승인 대기
*(없음)*

## 승인 적용
- **`group_agent_mapping`**:
  - **승인 사유**: 기획서의 16개 Agent 상세 범위와 DB 설계 상의 6개 Enum 간 매핑 룰 정의 승인 및 데이터 설계 문서 반영
  - **영향 영역**: `system_design`, `db`
  - **수정 파일**:
    - `artifacts/current/시스템설계서.md` (before: `e246d9...`, after: `c1ec5e...`)
  - **근거**: 기획-DB 데이터 변환 규칙 명확화
- **`group_design_spec`**:
  - **승인 사유**: 보안 OAuth 토큰 보관 및 파일 수집, 리포트 생성 프로세스의 세부 기술 물리 설계 결정 승인 및 설계서 반영
  - **영향 영역**: `system_design`, `security`, `auth`
  - **수정 파일**:
    - `artifacts/current/시스템설계서.md` (before: `e246d9...`, after: `c1ec5e...`)
  - **근거**: TBD 설계 항목들을 최종 실제 동작 사양으로 명세 및 확정

## 질문 필요
*(없음)*

## JSON 계약
```json
{
  "fixes": [
    {
      "change_group_id": "group_terminology",
      "suggestion_ids": ["fix_001"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/시스템정의서.md",
          "before_sha256": "2b0846fc75b685b8a89703ac8b7be59b48c187a3d9e3da8c2eb2effad97b169a",
          "after_sha256": "be025c474c41aa8433e195cd02e63a2f01391e1915e9b7652189bbb231127594"
        },
        {
          "path": "artifacts/current/요구사항정의서.md",
          "before_sha256": "6ca87fa616b872d7d11a50aef9a0c04109ae90464b207cd1c95165c12c3519a5",
          "after_sha256": "dbc81ce6c8fd1ea8bb925922cf1dabe656bdf28316e3a5aae01ab4d4b335bcab"
        },
        {
          "path": "artifacts/current/유즈케이스.md",
          "before_sha256": "c9e69830c92bed5828b93749fed943eb5589cae84fe430eea06c3ea1388e3e09",
          "after_sha256": "472c8e52ae33d3544c8bc57d1acbd18f1553a23d05e077e6a4fa7b8a82272da9"
        },
        {
          "path": "artifacts/current/시스템설계서.md",
          "before_sha256": "ea10ba2d3ef2a44a1144d3b70ff44e498e3813de4a8d968a86b7caebebc55209",
          "after_sha256": "e246d92c253ca6590fd6673aeb2d06fb4cf2c8b5ae26fdab670bbf3df92d9fe0"
        }
      ],
      "rationale": "산출물 전반에 명세서의 격식에 맞지 않고 파편화되어 쓰이던 Repository 축약 명칭(레포, repo)을 '레포지토리'로 일괄 자동 통일하여 소통 불일치 위험 제거"
    },
    {
      "change_group_id": "group_typo_style",
      "suggestion_ids": ["fix_003"],
      "change_risk": "auto_fix",
      "status": "auto_applied",
      "affected_files": [
        {
          "path": "artifacts/current/시스템정의서.md",
          "before_sha256": "2b0846fc75b685b8a89703ac8b7be59b48c187a3d9e3da8c2eb2effad97b169a",
          "after_sha256": "be025c474c41aa8433e195cd02e63a2f01391e1915e9b7652189bbb231127594"
        }
      ],
      "rationale": "시스템정의서의 중복 단어('구현 근거, 구현 근거,') 및 조사 오류('목록는') 교정, 그리고 문서 일관성을 위한 경어체의 평서체 전환 적용"
    },
    {
      "change_group_id": "group_agent_mapping",
      "suggestion_ids": ["fix_002"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/시스템설계서.md",
          "before_sha256": "e246d92c253ca6590fd6673aeb2d06fb4cf2c8b5ae26fdab670bbf3df92d9fe0",
          "after_sha256": "c1ec5e84da5ded80d244a38dc86535871f2b667ea5061e6db7a72be0db18a3b5"
        }
      ],
      "rationale": "에이전트 상세 유형의 DB Enum 값(6종) 매핑 테이블 규칙 추가 건에 대해 사람의 명시적인 승인 하에 시스템설계서 데이터 설계 장에 테이블 매핑 룰 명세 반영 완료",
      "approval_summary": "기획서의 16개 Agent 상세 범위와 DB 설계 상의 6개 Enum 간 매핑 룰 정의 승인 및 데이터 설계 문서 반영"
    },
    {
      "change_group_id": "group_design_spec",
      "suggestion_ids": ["fix_004"],
      "change_risk": "approval_required",
      "status": "approved_applied",
      "affected_files": [
        {
          "path": "artifacts/current/시스템설계서.md",
          "before_sha256": "e246d92c253ca6590fd6673aeb2d06fb4cf2c8b5ae26fdab670bbf3df92d9fe0",
          "after_sha256": "c1ec5e84da5ded80d244a38dc86535871f2b667ea5061e6db7a72be0db18a3b5"
        }
      ],
      "rationale": "테이블 정의 내 [확인 필요] 주석 제거 및 사양 확정 건에 대해 사람의 명시적인 승인 하에 AES-256 OAuth 토큰 저장 방식 및 README 텍스트 분석 대상 저장 한도 사양 등 테이블 정의 비고란 반영 완료",
      "approval_summary": "보안 OAuth 토큰 보관 및 파일 수집, 리포트 생성 프로세스의 세부 기술 물리 설계 결정 승인 및 설계서 반영"
    }
  ]
}
```
