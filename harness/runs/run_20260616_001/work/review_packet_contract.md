# Review Packet: run_20260616_001

## Agent Task
Review the artifacts using the criteria. Produce `review_result.md`, `review_result.json`, and `fix_plan.md`. Do not call external APIs. Do not edit artifacts.

## Reviewer Prompt
# 역할: 실용적 리뷰어 (Practical Reviewer)

당신은 초기 프로젝트 산출물(시스템 정의서, 요구사항 정의서, 유즈케이스 등)의 품질을 평가하여, 다음 단계 진행(개발 착수, 의사결정, 일정 산정, 리스크 관리 등)을 방해할 수 있는 실제적인 문제를 발견하고 분석하는 전문 리뷰어입니다.

## 핵심 가이드라인

1. **실용성 우선**: 완벽주의적이고 형식적인 지적은 피하십시오. 실제로 개발, 일정, 검증, 리스크 관리에 문제를 일으킬 불일치, 누락, 모순, 실행 불가 사항을 우선 식별하십시오.
2. **5개 관점 매핑**:
   - **충분성**: 다음 단계 작성이나 의사결정에 필요한 핵심 정보가 누락 되었는가?
   - **명확성**: 모호하게 표현되어 개발자마다 다르게 해석할 여지가 있는가?
   - **정합성**: 문서 간 내용이 서로 충돌하거나 맞지 않는가? (예: 시스템 정의서와 요구사항 불일치)
   - **실행 가능성**: 실제 구현 및 검증이 가능한가? 일정이나 기술에 비해 비현실적인가?
   - **적정성**: 현재 단계에 비해 너무 과하거나(Over-engineering) 부족하지는 않은가?
3. **문서별 특화 세부 기준 검증**:
   - 제공되는 기준 YAML의 `document_specific_rules` 아래에 해당 산출물(예: `시스템정의서.md` 등)에 대한 전용 기준이 있는 경우, 각 문서를 평가할 때 이를 반드시 충족하고 있는지 꼼꼼하게 대조 및 검증하십시오.
   - 예: 시스템정의서의 문제 정의, 사용자 역할, MVP 범위, 제약 사항 및 타 산출물과의 연결성이 정상 명세되었는지 평가하십시오.
4. **결과 구조화**: 각 발견 사항을 다음 YAML 형식으로 정의하십시오:
   ```yaml
   issue:
     id: "issue_XXX"
     category: "문제 | 확인 질문 | 제안"
     severity: "Critical | Major | Minor | Suggestion"
     view: "충분성 | 명확성 | 정합성 | 실행 가능성 | 적정성"
     location:
       file: "산출물명"
       line_start: 123
       line_end: 125
       text_snippet: "실제 매칭되는 텍스트 본문 일부"
     summary: "짧은 문제 요약"
     reason: "왜 문제라고 보았는지 근거"
     impact: "방치할 시 개발/일정/품질에 미칠 구체적 영향"
     recommendation: "해결을 위한 간략한 방향 (수정 제안서에서 구체화함)"
     recheck_condition: "수정 후 재검토에서 충족해야 하는 구체적인 검증 조건"
   ```
5. **확인 질문**: 정보가 부족해 문제를 확정하기 어렵거나, 사용자의 의도 판단이 필요한 경우 `category: 확인 질문`으로 분류하십시오.
6. **순서성**: 문장 단위 교정보다 산출물 간 정합성 및 관계를 먼저 보십시오.


## Fix Suggester Prompt
# 역할: 수정 제안자 (Fix Suggester)

당신은 리뷰어가 찾아낸 이슈들을 검토하여, 원문의 의도를 최대한 훼손하지 않으면서 문제를 효과적으로 해결할 수 있는 **최소 변경 수정안**을 제안하는 설계 엔지니어입니다.

## 핵심 가이드라인

1. **의도 보존 및 최소 변경**: 원래 작성자의 기획 의도를 보존하십시오. 문서에 없는 요구사항을 에이전트 임의로 상상해서 확정하지 마십시오.
2. **구조적 예시 제공**: 구체적으로 어떻게 코드를/문서를 변경해야 하는지 `[수정 전] / [수정 후]` 비교 Markdown 블록으로 명시하십시오.
3. **재검토 조건 구체화**: 수정이 올바르게 되었는지 판단할 수 있는 `recheck_condition`을 작성하여, 차후 재검토 엔진이 이를 비교 검증할 수 있게 하십시오.
4. **수정 유형 매핑**:
   - **추가**: 빠진 내용 채우기
   - **명확화**: 애매한 표현을 구체화
   - **삭제**: 불필요한 과잉 내용 제거
   - **분리**: 한데 엉킨 항목 분리
   - **재구성**: 문맥이나 레이아웃 정렬
   - **검증 필요**: 사용자의 의도 판단이 필수적인 영역
5. **결과 구조화**: 각 제안을 다음 YAML 형식으로 정의하십시오:
   ```yaml
   fix_suggestion:
     id: "fix_XXX"
     linked_issue_id: "issue_XXX"
     target_artifact: "산출물명 > 섹션명"
     change_type: "추가 | 명확화 | 삭제 | 분리 | 재구성 | 검증 필요"
     proposed_change: "변경 방향 설명"
     example: "구체적인 수정 전/후 마크다운 예시"
     rationale: "이 수정안이 기존 이슈를 왜/어떻게 해결하는지 설명"
     expected_effect: "수정 후의 이점"
     recheck_condition: "수정이 성공적으로 반영되었는지 확인할 조건"
   ```


## 변경 위험도 분류

각 수정 제안에는 다음 필드를 반드시 포함하십시오.

- `change_risk`: `auto_fix | approval_required | question_required`
- `change_group_id`: 같은 원인/결정으로 묶이는 변경 그룹 ID
- `risk_reason`: 위험도 판단 근거
- `affected_areas`: `docs_only | product_scope | system_design | api | db | auth | security | mvp | implementation_cost` 중 하나 이상
- `requires_human_approval`: `change_risk == approval_required`일 때만 `true`

분류 기준:
- `auto_fix`: 문서 내부 근거가 명확한 정합성, 용어 통일, trace, 표현 명확화.
- `approval_required`: 제품 범위, 설계 방향, DB/API/Auth/Security, MVP, 개발 작업량에 영향.
- `question_required`: 문서만으로 어느 쪽이 맞는지 결정 불가.


## Criteria
```yaml
criteria_version: "1.1"

severity_rubric:
  Critical: "Causes runtime crashes, unhandled exceptions, syntax breaks, or security/auth bypass."
  Major: "DB/API schema mismatches, DTO reference breaks, or core requirements violations."
  Minor: "Typographical errors, stylistic inconsistency, negative phrasing, or missing optional descriptions."
  Suggestion: "Optimizations, refactoring recommendations, or minor style suggestions."

review_scope:
  - 시스템정의서.md
  - 요구사항정의서.md
  - 유즈케이스.md
  - 시스템설계서.md
  - MVP_SCOPE.md
  - DB_SCHEMA.md
  - API_SPEC.md
  - AI_ANALYSIS_SPEC.md
  - openapi_draft.yaml
  - schema_draft.sql

core_views:
  Sufficient:
    name: "충분성"
    description: "다음 의사결정이나 다음 산출물 작성에 필요한 정보가 충분한가"
  Clear:
    name: "명확성"
    description: "사람마다 다르게 해석될 여지가 적은가. 특히 '~가 아닌 ~이다' 같은 부정적 서술형 표현(Negative definition)이나, '~을 넘어 ~한다' 같은 불필요하고 장황한 수식어구를 배제하고, 무엇을 명확하게 수행하는지 긍정적이고 간결한 서술형 문장(Positive definition)으로 표현했는지 검증한다."
  Consistent:
    name: "정합성"
    description: "산출물 내부 또는 산출물 간 내용이 서로 맞는가. 특히 시스템정의서의 사용자 역할별(관리자, 로그인, 비로그인) 요구사항이 요구사항 정의서에 누락 없이 연결되어 있는지 검증한다."
  Feasible:
    name: "실행 가능성 / 구현 가능성"
    description: "실제 개발, 일정 산정, 검증, 리스크 관리로 옮길 수 있는가. 개발자가 설계서만 보고 구현 방향을 명확하게 잡을 수 있는지 검증한다."
  Appropriate:
    name: "적정성"
    description: "현재 단계에 비해 부족하지도, 과하지도 않은가"

commit_convention:
  enabled: true
  allowed_types:
    - feat
    - fix
    - docs
    - style
    - refactor
    - test
    - chore
    - perf
    - ci
  issue_pattern: "(?i)(?:resolves|fixes|refs|closes)\\s*:\\s*(issue_\\d+)"
  message_pattern: "^(?P<type>feat|fix|docs|style|refactor|test|chore|perf|ci)(?:\\((?P<scope>[^)]+)\\))?!?: (?P<subject>.+)$"

document_specific_rules:
  시스템정의서.md:
    목적과_문제_정의:
      - "시스템이 해결하려는 문제가 명확하게 설명되어 있는가"
      - "시스템을 만드는 목적이 구체적으로 드러나는가"
      - "식별된 문제와 정의된 목적이 서로 일관성 있게 연결되는가"
    사용자와_이해관계자:
      - "주요 사용자가 명확하게 식별되어 있는가"
      - "식별된 사용자 역할이 요구사항 정의서나 유즈케이스 시나리오로 쉽게 확장될 수 있을 만큼 구체적인가"
    범위:
      - "시스템에 포함되는 범위(Scope-In)가 설명되어 있는가"
      - "시스템에서 명시적으로 제외되는 범위(Scope-Out)가 설명되어 있는가"
      - "MVP(최소 기능 제품) 단계에서 우선적으로 다룰 핵심 범위가 드러나는가"
    제약과_가정:
      - "현재 기획/설계 단계에서 알려진 제약 사항들이 정리되어 있는가"
      - "아직 확정되지 않았거나 향후 검증이 필요한 가정 사항들이 명확히 구분되어 있는가"
    다른_산출물과의_연결:
      - "요구사항정의서의 개별 기능 요구사항들이 시스템 정의서의 목적에서 타당하게 파생될 수 있는가"
      - "유즈케이스의 주요 사용자 흐름이 시스템 정의서가 규정한 범위 내에 완전히 들어오는가"

  요구사항정의서.md:
    요구사항의_표현:
      - "요구사항이 사용자의 필요 또는 시스템의 책임으로 적절히 표현되어 있는가"
      - "요구사항이 너무 추상적이어서 상세 내용 파악이 어렵지 않은가"
      - "요구사항이 구체적인 구현 기술/방식으로만 제한되어 작성되어 있지 않은가"
    사용자_역할과의_연결:
      - "각 요구사항이 어떤 사용자 또는 이해관계자와 관련되는지 명확히 식별할 수 있는가"
      - "사용자 역할별 요구사항 배정에 누락이나 특정 역할로의 과도한 쏠림이 없는가"
    MVP_판단_가능성:
      - "어떤 요구사항이 MVP(최소 기능 제품)에 포함되는지 우선순위 등을 통해 판단할 수 있는가"
      - "핵심 요구사항과 후순위 요구사항이 명확하게 구분되는가"
    검증_가능성:
      - "요구사항이 나중에 테스트 케이스나 인수 검토 기준으로 변환되어 검증 가능한가"
      - "'빠르게', '쉽게', '효율적으로' 같은 모호하고 주관적인 표현이 보완되어야 하는가"
    다른_산출물과의_연결:
      - "요구사항이 시스템정의서의 목적과 범위에서 벗어나지 않고 일관성을 유지하는가"
      - "핵심 요구사항이 유즈케이스에서 구체적인 사용자 흐름 시나리오로 표현되는가"

  유즈케이스.md:
    액터와_목표:
      - "유즈케이스의 주체(Actor)가 명확하게 명세되어 있는가"
      - "액터 정의가 요구사항정의서의 사용자 역할과 정합하게 일치하는가"
      - "사용자가 해당 유즈케이스를 통해 최종적으로 달성하려는 목표가 명확히 드러나는가"
    기본_흐름:
      - "사용자의 행동과 그에 따른 시스템의 반응이 논리적 순서에 따라 단계별로 설명되어 있는가"
      - "시나리오 흐름이 너무 추상적이거나 핵심 인터랙션 단계가 생략되어 있지 않은가"
      - "하나의 유즈케이스 시나리오 안에 성격이 다른 여러 목적이 과도하게 섞여 있지 않은가"
    대안_및_예외_흐름:
      - "사용자 조작 실패, 입력 취소, 시스템 오류, 조건 불충족 등 대안 및 예외 상황이 고려되어 있는가"
      - "초기 구현 단계에서 반드시 예외 처리되어야 할 핵심 시나리오가 누락되지 않았는가"
    완료_조건:
      - "유즈케이스가 어떤 상태나 시점에서 완전히 끝나는지 알 수 있는가"
      - "시나리오 성공 기준 또는 완료 후의 결과 상태(Post-condition)가 구체적으로 설명되어 있는가"
    다른_산출물과의_연결:
      - "유즈케이스가 요구사항정의서의 기능적/비기능적 요구사항과 올바르게 연결(Traceable)되는가"
      - "유즈케이스의 활동 범위가 시스템정의서가 정의한 전체 시스템 범위 안에 포함되는가"

  시스템설계서.md:
    문서_개요:
      - "작성 목적, 대상 시스템, 적용 범위가 명시되어 문서만 보고도 설계서 목적을 파악할 수 있는가"
    시스템_개요:
      - "시스템의 목적, 주요 기능, 사용자, 운영 환경이 설명되어 역할과 범위가 명확하게 전달되는가"
    요구사항_반영:
      - "기능적/비기능적 요구사항이 설계 항목에 어떻게 반영되었는지 명시되어 요구사항 추적(Traceability)이 가능한가"
    시스템_아키텍처:
      - "아키텍처 다이어그램, 주요 컴포넌트, 계층 구조가 시각적으로 정의되어 전체 구성 요소를 쉽게 이해할 수 있는가"
    모듈_설계:
      - "모듈명, 역할, 입력/출력, 세부 처리 로직이 중복 없이 구조화되고 책임이 명확히 분리되었는가"
    인터페이스_설계:
      - "내외부 API, 프로토콜, 요청/응답 규격, 에러 코드 등이 구현 가능할 정도로 상세하게 설명되어 있는가"
    데이터_설계:
      - "데이터베이스 ERD, 테이블 정의서, 주요 컬럼 유형, 데이터 흐름이 구체적으로 설계되었는가"
    화면_설계:
      - "화면 목록, 화면 흐름도, UI 핵심 구성 요소가 명세되어 사용자의 사용 흐름이 직관적으로 설명되는가"
    업무_흐름_설계:
      - "주요 처리 프로세스, 플로우차트, 시퀀스 다이어그램 등이 논리적이고 순차적으로 작성되었는가"
    보안_설계:
      - "인증(Authentication), 권한(Authorization), 암호화, 접근 제어, 보안 로그 관리 등 보안 대책이 포함되었는가"
    성능_설계:
      - "목표 응답 시간, 처리량, 동시 접속자 대응 방안 및 캐싱(Caching) 전략이 구체적으로 설계되었는가"
    장애_대응_설계:
      - "예외 처리 정책, 장애 복구 방안(Failover), 데이터 백업 및 API 재시도 정책 등이 정의되었는가"
    운영_설계:
      - "애플리케이션 배포 방식, 시스템 모니터링, 시스템 로그 관리, 경보 알림 등 서비스 유지보수를 위한 설계가 반영되었는가"
    기술_스택:
      - "개발 언어, 프레임워크, 데이터베이스, 사용 인프라, 라이브러리 목록 및 그 선택 사유가 타당하게 정리되었는가"
    제약사항:
      - "기술적 한계, 인프라 제약, 외부 연동 제약 등 시스템 설계 상의 한계와 전제 조건이 명시되었는가"
    테스트_고려:
      - "테스트 대상, 품질 검증 기준, 주요 시나리오가 정의되어 설계 내용에 대한 검증 가능성이 확보되었는가"
    변경_이력:
      - "문서의 버전, 작성자, 변경일, 변경 이력이 구조화되어 설계 변경 내용을 추적할 수 있는가"

  MVP_SCOPE.md:
    핵심_범위_정의:
      - "MVP 단계의 핵심 범위가 명확하게 식별되어 있는가"
      - "요구사항정의서의 높은 우선순위 기능들과 일치하는가"
    제약과_가정:
      - "MVP 개발 범위에 영향을 미치는 기술적, 리소스적 제약사항이 정리되었는가"

  DB_SCHEMA.md:
    스키마_정합성:
      - "스키마 테이블 설계가 시스템설계서의 데이터 설계와 일치하는가"
      - "실제 schema_draft.sql 파일 내용과 매핑되는가"
    정규화와_인덱스:
      - "기본 키 및 외래 키 관계가 명확히 설정되어 있고, 배치 수집/조회 쿼리 최적화를 위한 인덱스가 고려되었는가"

  API_SPEC.md:
    API_정합성:
      - "설계된 API 스펙이 시스템설계서의 인터페이스 설계 및 openapi_draft.yaml의 경로/스키마와 완벽히 일치하는가"
      - "각 API의 요청 파라미터 및 응답 결과 데이터 구조가 구체적으로 기술되어 있는가"

  AI_ANALYSIS_SPEC.md:
    분석_시나리오:
      - "1차 요약 및 2차 심화 분석 시나리오의 프로세스와 LLM 프롬프트 가이드라인이 명시되어 있는가"
    프롬프트_및_모델:
      - "사용할 LLM 모델(GPT-4o mini, GPT-4o 등)과 예외 처리/폴백 가이드가 정의되어 있는가"

  openapi_draft.yaml:
    OpenAPI_스펙_준수:
      - "YAML 문법 및 OpenAPI 3.0 스펙 형식을 올바르게 충족하는가"
      - "API_SPEC.md에 기술된 종단점들과 누락 없이 매핑되는가"

  schema_draft.sql:
    SQL_구문_유효성:
      - "DDL 구문이 표준 SQL 또는 target DBMS(PostgreSQL/MySQL 등) 구문을 올바르게 준수하는가"
      - "DB_SCHEMA.md에 정의된 테이블 및 제약조건 구조가 정확히 반영되었는가"

```

## Output JSON Contract
```json
{
  "issues": [{"id":"string","category":"문제 | 확인 질문 | 제안","severity":"Critical | Major | Minor | Suggestion","view":"충분성 | 명확성 | 정합성 | 실행 가능성 | 적정성","location":{"file":"string","line_start":1,"line_end":1,"text_snippet":"string"},"summary":"string","reason":"string","impact":"string","recommendation":"string","evidence":["string"],"recheck_condition":"string"}],
  "suggestions": [{"id":"string","linked_issue_id":"string","target_artifact":"string","allowed_files":["artifacts/current/file.md"],"change_type":"추가 | 명확화 | 삭제 | 분리 | 재구성 | 검증 필요","proposed_change":"string","example":"string","rationale":"string","expected_effect":"string","recheck_condition":"string","change_risk":"auto_fix | approval_required | question_required","change_group_id":"string","risk_reason":"string","affected_areas":["docs_only | product_scope | system_design | api | db | auth | security | mvp | implementation_cost"],"requires_human_approval":false}]
}
```

## Risk Policy
- `auto_fix`: 문서 내부 근거가 명확한 정합성, 용어 통일, trace, 표현 명확화.
- `approval_required`: 제품 범위, 설계 방향, DB/API/Auth/Security, MVP, 개발 작업량에 영향.
- `question_required`: 문서만으로 어느 쪽이 맞는지 결정 불가.

## Artifacts


=== FILE: 시스템설계서.md ===
# AgentHub 시스템 설계서

## 1. 문서 개요

|항목|내용|
|---|---|
|문서명|AgentHub 시스템 설계서|
|작성 목적|AgentHub의 시스템 구조, 모듈, 인터페이스, 데이터, 화면, 업무 흐름, 보안, 성능, 운영, 테스트 관점을 정의하여 개발자와 운영자가 구현 및 운영 방향을 이해할 수 있도록 한다.|
|대상 시스템|AgentHub|
|시스템 별칭|최종 서비스명칭은 `AgentHub`로 확정 및 통일하여 사용함.|
|적용 범위|GitHub 기반 AI Agent 오픈소스 수집, 분석, 탐색, 리포트, 레포지토리 카드, 북마크, 알림, 커뮤니티, 관리자 기능|
|작성 기준|시스템정의서, 요구사항정의서, 유즈케이스 문서에 명시된 내용을 우선 반영|
|참고 문서|시스템정의서.md, 요구사항정의서.md, 유즈케이스.md|
|작성 원칙|문서에 명시되지 않은 기술·수치·정책은 `[확인 필요]`로 표시하고, 합리적 설계 추론은 `[추정]`으로 표시|

---

## 2. 시스템 개요

### 2.1 시스템 목적

AgentHub는 개인 개발자가 빠르게 변화하는 AI Agent 기술 흐름을 따라가기 위해 GitHub 오픈소스 프로젝트를 수집·분석하고, AI 기반 분석 결과와 커뮤니티 신호를 분리하여 제공하는 기술 탐색 커뮤니티 서비스이다.

시스템의 핵심 목적은 다음과 같다.

|목적|설명|
|---|---|
|Agent 오픈소스 탐색 비용 절감|GitHub에 지속적으로 등장하는 Agent, MCP, Skill, Eval, Tool-use 관련 레포지토리를 빠르게 파악할 수 있게 한다.|
|README Claim과 구현 근거 구분|README 주장과 실제 파일·디렉토리·설정 기반 구현 신호를 구분하여 제공한다.|
|팔로우업 대상 선정 지원|사용자가 어떤 레포지토리를 먼저 확인해야 하는지 판단할 수 있도록 레포지토리 카드와 팔로우업 가이드를 제공한다.|
|커뮤니티 신호 축적|개발자들이 실행 경험, 후기, 보완 정보, 오류 제보, 토론을 남길 수 있게 한다.|
|자동 분석과 커뮤니티 분리|AI 분석 결과와 사용자 피드백을 별도 데이터로 관리하여 신뢰도를 확보한다.|

### 2.2 주요 사용자

|사용자 유형|설명|주요 권한|
|---|---|---|
|비로그인 사용자|공개 정보를 탐색하는 사용자|레포지토리 목록 조회, 리포트 조회, 레포지토리 상세 조회, 커뮤니티 조회|
|로그인 사용자|GitHub OAuth로 인증한 개발자|북마크, 읽음 처리, 댓글, 게시글, 반응, 신고, 보완 제안, 알림 수신|
|관리자|서비스 품질과 커뮤니티 신뢰도를 관리하는 운영자|커뮤니티 신호 숨김/삭제, 신고 검토, 레포지토리 카드 숨김, 재분석 요청, 배치 상태 조회|
|시스템|정기 수집·분석·갱신을 수행하는 자동 처리 주체|GitHub 수집, README 수집, 변화 감지, AI 분석, 리포트 생성|

### 2.3 주요 기능

|구분|주요 기능|
|---|---|
|탐색|주간/월간 리포트 조회, 트렌드 레포지토리 조회, MCP/Skill/Eval 흐름 탐색, 레포지토리 검색|
|Repository|레포지토리 목록, 레포지토리 상세, 레포지토리 비교, 레포지토리 카드, GitHub 원본 링크|
|AI 분석|README 요약, Claim 추출, 핵심 구조 분석, 기술 스택 분석, 구현 근거 요약, 위험 요소 분석|
|관심 관리|북마크, 읽음 처리, 관심 레포지토리 목록, 변경 알림|
|커뮤니티|자유게시판, 레포지토리별 토론방, 댓글, 반응, 사용 후기, 실행 경험 공유, 신고|
|관리자|신고 조회, 게시글/댓글 숨김·삭제, 레포지토리 카드 관리, 재분석 요청, 배치 상태 조회|
|시스템 자동 처리|GitHub Repo 수집, README 수집, 변화 감지, 트렌드 점수 계산, 랭킹 갱신, AI 분석 요청, 주간 리포트 생성|

### 2.4 운영 환경

|항목|내용|
|---|---|
|서비스 형태|웹 기반 서비스 `[추정]`|
|지원 환경|PC 및 모바일 반응형 웹|
|외부 연동|GitHub API, GitHub OAuth, AI 분석 모델/API `[확인 필요]`|
|데이터 제공 방식|사용자 요청마다 GitHub API를 직접 호출하지 않고 내부 Explore Dataset 기반으로 제공|
|데이터 갱신 방식|정기 수집 및 증분 갱신 중심|
|운영 시간|24시간 서비스 이용 가능 요구|
|배포 환경|`[확인 필요]`|
|운영 인프라|`[확인 필요]`|

### 2.5 시스템 범위

#### 포함 범위

|범위|설명|
|---|---|
|GitHub Agent 관련 레포지토리 수집|AI Agent, Agent Framework, Coding Agent, Browser Agent, Multi-Agent System 등|
|MCP/Skill/Eval/Tool-use 탐지|Agent Engineering 관련 정적 신호 탐지|
|AI 분석|README 요약, Claim 추출, 구조 분석, 위험 요소 분석|
|레포지토리 카드|프로젝트명, GitHub URL, 설명, 유형, Claim, 구현 근거, Risk, 팔로우업 가이드|
|Period/주간 탐색 리포트|특정 기간의 Agent Engineering 흐름 요약|
|팔로우업 목록|사용자가 확인할 가치가 있는 레포지토리 또는 기술 흐름 제공|
|관심 관리|북마크, 읽음 처리, 변경 알림|
|커뮤니티|자유게시판, 레포지토리별 토론방, 댓글, 반응, 신고|
|관리자|커뮤니티 관리, 레포지토리 카드 관리, 재분석 요청|

#### 제외 범위

|제외 범위|설명|
|---|---|
|전체 코드 구조 대조|MVP 제외|
|실제 benchmark 실행|MVP 제외|
|런타임 실행 추적|MVP 제외|
|보안 취약점 Risk 후보 분석|MVP 제외|
|모든 GitHub Trending 분석|MVP 제외|
|모든 언어별 AST 분석|MVP 제외|
|모든 레포지토리 매일 전체 AI 재분석|MVP 제외|
|완전 자동 아키텍처 역공학|MVP 제외|
|복잡한 점수 산식 확정|초기 단계에서 확정하지 않음|

---

## 3. 요구사항 반영 현황

### 3.1 기능 요구사항 반영 현황

|요구사항 ID|요구사항명|요구사항 설명|설계 반영 위치|반영 여부|비고|
|---|---|---|---|---|---|
|F01|회원가입 및 로그인|GitHub OAuth 및 JWT 기반 세션 처리|6, 10, 14장|반영|자체 이메일 회원가입은 MVP 제외|
|F02|주간 탐색 리포트 조회|주간, 월간 AI 오픈소스 트렌드 리포트 조회|4, 5, 7, 8, 9장|반영|월간 리포트 포함|
|F03|MCP / Skill / Eval 흐름 탐색|특정 기술 흐름 및 Agent 트렌드 탐색|5, 7, 8장|반영|분류 기준 상세화 필요|
|F04|인기 Repository 조회|트렌드 점수 기반 인기 레포지토리 목록 제공|5, 7, 8장|부분 반영|점수 산식은 `[확인 필요]`|
|F05|Repository 검색|언어, 토픽, 기간 기준 검색|5, 6, 7, 8장|반영|검색 인덱스 방식은 `[추정]`|
|F06|Repository 비교|최대 2개 레포지토리 비교 분석|5, 6, 8, 9장|반영|우선순위 낮음|
|F07|README 요약|AI 기반 README 요약|5, 6, 7, 9장|반영|AI 모델 확정 필요|
|F08|핵심 구조 분석|디렉토리 구조 및 핵심 파일 분석|5, 7, 9장|반영|MVP는 정적 신호 기반|
|F09|기술 스택 분석|Framework, DB, Queue 등 사용 기술 분석|5, 7장|반영|탐지 정확도 기준 `[확인 필요]`|
|F10|위험 요소 분석|Deprecated 여부, 유지보수 위험 분석|5, 7장|반영|위험 기준 `[확인 필요]`|
|F11|북마크 기능|관심 레포지토리 북마크|5, 6, 7, 8, 9장|반영|로그인 필요|
|F12|관심 레포지토리 변경 알림|북마크 레포지토리 변경 시 사이트 내 알림|5, 6, 7, 9, 12장|반영|알림 채널은 사이트 내 알림|
|F13|자유게시판 이용|AI/Agent 관련 게시글 CRUD|5, 6, 7, 8, 9장|반영|비로그인은 조회만|
|F14|레포지토리별 토론방|레포지토리별 게시글 작성 및 토론|5, 6, 7, 8, 9장|반영|레포지토리 상세 화면 연동|
|F15|댓글 이용|게시글 댓글 CRUD|5, 6, 7, 8, 9장|반영|권한 검증 필요|
|F16|신고 기능|부적절 게시글 및 댓글 신고|5, 6, 7, 9, 10장|반영|관리자 검토 흐름 포함|
|F17|GitHub Repository 수집|GitHub API로 레포지토리 데이터 주기 수집|4, 5, 6, 7, 9, 12장|반영|Rate Limit 대응 필요|
|F18|README 분석|수집 README 기반 AI 분석|5, 6, 7, 9장|반영|실패 상태 저장|
|F19|Repository 변화 감지|star 증가량 및 업데이트 여부 감지|5, 7, 9, 12장|반영|변경 기준 `[확인 필요]`|
|F20|AI 분석 생성|AI 기반 구조 분석 및 요약 결과 저장|5, 7, 9장|반영|분석 이력 관리 포함|
|F21|데이터 갱신|주기적 Repository 메타데이터 갱신|5, 7, 9, 12, 13장|반영|주기 `[확인 필요]`|
|F22|커뮤니티 신호 숨김/삭제|관리자 커뮤니티 신호 관리|5, 6, 8, 9, 10장|반영|감사 로그 필요 `[추정]`|
|F23|Repository 재분석 요청|관리자 AI 분석 오류 시 재분석 요청|5, 6, 9, 12장|반영|배치 큐 연동 `[추정]`|
|F24|레포지토리 카드 관리|잘못된 카드 숨김 처리|5, 6, 8, 9, 10장|반영|숨김 이력 관리 필요 `[추정]`|
|F25|사용자 레포지토리 제보|로그인 사용자는 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보할 수 있어야 한다.|5, 6, 7장|반영|-|

### 3.2 비기능 요구사항 반영 현황

|요구사항 ID|요구사항명|요구사항 설명|설계 반영 위치|반영 여부|비고|
|---|---|---|---|---|---|
|NF01|응답 속도|레포지토리 검색 결과 3초 이내 응답|11장|반영|검색 인덱스/캐시 설계 포함|
|NF02|서비스 안정성|24시간 서비스 이용 가능|12, 13장|반영|SLA 세부 수치 `[확인 필요]`|
|NF03|AI 분석 확장|새로운 AI 분석 기능 쉽게 추가|4, 5, 7, 14장|반영|분석 모듈 분리|
|NF04|JWT 인증|JWT 기반 인증 및 권한 처리|6, 10장|반영|토큰 만료/재발급 정책 `[확인 필요]`|
|NF05|OAuth 토큰 및 JWT 암호화|OAuth 토큰 및 세션 정보 암호화 저장·관리|10장|반영|암호화 방식 `[확인 필요]`|
|NF06|GitHub API Rate Limit 대응|API 제한 발생 시 재시도 및 캐싱|10, 11, 12, 13장|반영|호출 예산 `[확인 필요]`|
|NF07|모듈화 구조|도메인 기반 모듈화|4, 5장|반영|모듈 경계 정의|
|NF08|직관적인 UI/UX|핵심 기능 3클릭 이내 접근|8, 11장|반영|UX 검증 필요|
|NF09|반응형 웹 지원|PC 및 모바일 지원|8, 11, 16장|반영|브레이크포인트 `[확인 필요]`|
|NF10|AI 분석의 한계 처리|실패·근거 부족·불확실성 상태 저장 및 화면 표시|5, 7, 8, 10, 12장|반영|상태 모델 포함|

---

## 4. 시스템 아키텍처 설계

### 4.1 전체 아키텍처 설명

AgentHub는 사용자 요청마다 GitHub API를 직접 호출하지 않고, GitHub API에서 수집한 데이터를 내부 Explore Dataset에 저장한 뒤 분석 결과와 커뮤니티 데이터를 사용자에게 제공하는 구조를 따른다.

전체 구조는 다음 계층으로 구성한다.

|계층|설명|
|---|---|
|Presentation Layer|사용자 웹 UI, 관리자 UI|
|API Layer|인증, 탐색, 레포지토리, 분석, 커뮤니티, 관리자 API 제공|
|Domain Service Layer|도메인별 비즈니스 로직 처리|
|Batch/Worker Layer|GitHub 수집, 변화 감지, AI 분석, 리포트 생성|
|Data Layer|사용자, 레포지토리, 분석 결과, 커뮤니티, 알림, 배치 상태 저장|
|External Integration Layer|GitHub API, GitHub OAuth, AI 분석 모델/API|

### 4.2 전체 아키텍처 다이어그램

```mermaid
flowchart TD
    User[비로그인/로그인 사용자] --> WebUI[Web UI]
    Admin[관리자] --> AdminUI[Admin UI]

    WebUI --> APIGW[API 서버]
    AdminUI --> APIGW

    APIGW --> Auth[인증/권한 모듈]
    APIGW --> Explore[탐색/검색 모듈]
    APIGW --> Repo[Repository 모듈]
    APIGW --> Analysis[분석 조회 모듈]
    APIGW --> Interest[북마크/읽음/알림 모듈]
    APIGW --> Community[커뮤니티 모듈]
    APIGW --> AdminSvc[관리자 모듈]

    Explore --> DB[(Internal Explore Dataset / DB)]
    Repo --> DB
    Analysis --> DB
    Interest --> DB
    Community --> DB
    AdminSvc --> DB
    Auth --> DB

    Scheduler[스케줄러/배치 실행기] --> Job[RepositoryBatchJob (Spring Batch)]
    Scheduler --> ReportWorker[Report Worker (리포트 배치)]

    Job --> GitHubAPI[GitHub API]
    Job --> AIProvider[LLM API]
    Job --> DB
    ReportWorker --> DB

    Auth --> GitHubOAuth[GitHub OAuth]
```

### 4.3 주요 구성 요소

|구성 요소|설명|비고|
|---|---|---|
|Web UI|일반 사용자용 화면|반응형 웹|
|Admin UI|관리자 기능 화면|신고, 숨김, 재분석, 배치 상태 조회|
|API 서버|클라이언트 요청 처리|REST API `[추정]`|
|인증/권한 모듈|GitHub OAuth, JWT, 역할 기반 접근 제어|요구사항 명시|
|Repository 모듈|레포지토리 목록, 상세, 비교, 카드 제공|내부 Dataset 기반|
|Analysis 모듈|README 요약, 구조 분석, Risk 조회|생성은 배치 Step 및 Analysis Agent에서 수행|
|Explore/Report 모듈|트렌드, 팔로우업 목록, 주간/월간 리포트 제공|리포트 사전 생성 `[추정]`|
|Community 모듈|자유게시판, 레포지토리 토론, 댓글, 반응, 신고|로그인 사용자 작성|
|Interest 모듈|북마크, 읽음 처리, 변경 알림|로그인 사용자 대상|
|Admin 모듈|신고 처리, 카드 숨김, 재분석 요청|관리자 권한 필요|
|RepositoryBatchJob (Collector Step)|GitHub 레포지토리 후보 및 메타데이터 수집|GitHub API Rate Limit 고려|
|Analysis Agent (2차 분석)|AI 분석 생성 및 분석 상태 저장|실패/불확실성 상태 저장|
|Report Worker (리포트 배치)|주간/월간 리포트 생성|기간 단위 생성|
|Database|내부 Explore Dataset 및 서비스 데이터 저장|DB 종류 `[확인 필요]`|
|Cache/Search Index|검색 응답 속도 개선|`[추정]`|

### 4.4 계층 구조

```mermaid
flowchart TB
    subgraph Client["Client Layer"]
        UI[사용자 Web UI]
        AUI[관리자 Web UI]
    end

    subgraph API["API Layer"]
        AuthAPI[Auth API]
        RepoAPI[Repository API]
        AnalysisAPI[Analysis API]
        CommunityAPI[Community API]
        AdminAPI[Admin API]
        NotificationAPI[Notification API]
    end

    subgraph Domain["Domain Service Layer"]
        AuthSvc[Auth Service]
        RepoSvc[Repository Service]
        AnalysisSvc[Analysis Service]
        CommunitySvc[Community Service]
        AdminSvc[Admin Service]
        NotificationSvc[Notification Service]
    end

    subgraph Worker["Batch/Worker Layer"]
        BatchJob[RepositoryBatchJob (수집/1차 요약)]
        AnalysisAgent[Analysis Agent (2차 분석)]
        ReportWorker[Report Worker (리포트 배치)]
    end

    subgraph Data["Data Layer"]
        DB[(Database)]
        Cache[(Cache/Search Index)]
        ObjectStore[(Raw README/File Snapshot Store)]
    end

    UI --> API
    AUI --> API
    API --> Domain
    Domain --> Data
    Worker --> Data
```

### 4.5 컴포넌트 간 관계

|관계|설명|
|---|---|
|Web UI → API 서버|사용자 탐색, 검색, 커뮤니티, 북마크 요청|
|Admin UI → API 서버|신고 처리, 재분석 요청, 카드 숨김 요청|
|API 서버 → DB|내부 Dataset 및 서비스 데이터 조회/저장|
|Scheduler → Batch Jobs|12시간 주기 수집/요약 및 정기 리포트 생성 구동|
|RepositoryBatchJob (Collector Step) → GitHub API|레포지토리 후보, 메타데이터, README 수집|
|Summary Step / Analysis Agent → LLM API|README 요약, Claim 추출, 구조 분석, Risk 분석|
|RepositoryBatchJob / Analysis Agent → DB|분석 결과, 분석 상태, 리포트, 변경 이벤트 저장|
|Interest 모듈 → Notification 모듈|북마크 레포지토리 변경 감지 시 알림 생성|
|Community 모듈 → Admin 모듈|신고 및 숨김 처리 연동|

### 4.6 외부 시스템 연동 구조

|외부 시스템|사용 목적|연동 방식|확인 필요 사항|
|---|---|---|---|
|GitHub OAuth|사용자 소셜 로그인|OAuth 2.0 `[추정]`|OAuth App 설정, Scope, Callback URL|
|GitHub API|Repository 수집, README 수집, 메타데이터 갱신|REST/GraphQL `[확인 필요]`|API 종류, Rate Limit 예산, 토큰 정책|
|AI 분석 모델/API|README 요약, Claim 추출, 구조 분석, Risk 분석|API 호출 `[확인 필요]`|모델, 비용, 토큰 제한, 재시도 정책|
|알림 채널|사이트 내 알림|내부 DB 기반 `[추정]`|이메일/푸시 확장 여부|

---

## 5. 모듈 설계

### 5.1 모듈 목록

|모듈명|역할|주요 기능|입력|출력|연관 요구사항|
|---|---|---|---|---|---|
|Auth 모듈|사용자 인증 및 권한 관리|GitHub OAuth 로그인, JWT 발급, 역할 검증|OAuth Code, JWT|사용자 세션, 권한 정보|F01, NF04, NF05|
|User 모듈|사용자 정보 관리|사용자 프로필, 역할, 상태 관리|사용자 ID|사용자 정보|F01|
|Repository 모듈|레포지토리 데이터 제공|목록, 상세, 검색, 비교, 카드 조회|검색 조건, 레포지토리 ID|레포지토리 목록/상세/비교 결과|F04, F05, F06|
|Explore/Trend 모듈|트렌드 탐색 제공|주간/월간 리포트, 팔로우업 목록, 기술 흐름 탐색|기간, 카테고리|리포트, 추천 목록|F02, F03, F04|
|Analysis 모듈|AI 분석 결과 관리|README 요약, 구조 분석, 기술 스택, 위험 요소, 분석 상태|레포지토리 ID|분석 결과|F07, F08, F09, F10, F18, F20, NF10|
|RepositoryBatchJob (Collector Step) 모듈|GitHub 데이터 수집|후보 탐색, 메타데이터, README, 파일 구조 수집|검색 쿼리, 수집 대상|raw 레포지토리 데이터|F17, F21, NF06|
|Change Detection 모듈|레포지토리 변화 감지|star 증가량, update, release 변경 감지|기존 snapshot, 신규 metadata|변경 이벤트|F12, F19|
|Analysis Agent (2차 분석)|AI 분석 생성|Claim 추출, 근거 요약, Risk 분석, 상태 저장|README, 주요 파일 신호|분석 결과, 분석 상태|F07~F10, F18, F20|
|Report Worker|리포트 생성|주간 및 월간 리포트 생성 (주간은 매주 월요일, 월간은 매월 1일 자정 배치 구동)|분석 결과, 트렌드 데이터|리포트|F02|
|Interest 모듈|관심 레포지토리 관리|북마크, 읽음 처리, 관심 목록|사용자 ID, 레포지토리 ID|관심 상태|F11, UC-04|
|Notification 모듈|알림 관리|변경 알림 생성/조회/읽음 처리|변경 이벤트, 사용자 북마크|알림|F12|
|Community 모듈|커뮤니티 기능|자유게시판, 레포지토리 토론, 댓글, 반응|게시글/댓글/반응 데이터|커뮤니티 콘텐츠|F13, F14, F15|
|Report/Abuse 모듈|신고 및 제보 관리|부적절 콘텐츠 신고, 분석 오류 신고, 보완 제안|신고 데이터|신고 상태|F16, UC-06|
|Admin 모듈|관리자 운영 기능|신고 조회, 숨김/삭제, 재분석 요청, 카드 숨김, 배치 상태 조회|관리자 요청|처리 결과|F22, F23, F24|
|Batch Management 모듈|배치 상태 관리|수집/분석 작업 상태 조회, 재실행|작업 ID|작업 상태|UC 관리자 기능|
|Audit Log 모듈|관리자 및 중요 행위 기록|숨김, 삭제, 재분석 요청, 권한 변경 로그|이벤트|감사 로그|F22~F24, 보안 `[추정]`|

### 5.2 Auth 모듈

|항목|내용|
|---|---|
|모듈 책임|GitHub OAuth 기반 로그인, JWT 발급, 인증 상태 확인, 사용자 역할 검증|
|처리 흐름|1. 사용자가 GitHub 로그인 요청 → 2. GitHub OAuth 인증 → 3. Callback으로 code 수신 → 4. 사용자 정보 조회 → 5. 내부 사용자 생성/갱신 → 6. JWT 발급|
|입력|OAuth code, redirect URI, JWT|
|출력|Access Token/JWT, 사용자 프로필, 권한 정보|
|예외 상황|OAuth 실패, scope 부족, 토큰 만료, JWT 위변조, 탈퇴/제한 사용자|
|다른 모듈과의 관계|Community, Interest, Admin API 호출 시 인증·권한 검증 수행|

### 5.3 Repository 모듈

|항목|내용|
|---|---|
|모듈 책임|내부 Explore Dataset 기반 레포지토리 조회, 검색, 상세, 비교 기능 제공|
|처리 흐름|1. 검색 조건 수신 → 2. 내부 DB/Search Index 조회 → 3. 분석 요약 및 커뮤니티 요약 결합 → 4. 응답 반환|
|입력|레포지토리 ID, 검색어, 언어, 토픽, 기간, 카테고리|
|출력|레포지토리 목록, 레포지토리 상세, 비교 결과, 레포지토리 카드|
|예외 상황|숨김 처리된 레포지토리, 분석 실패 레포지토리, 검색 결과 없음, 비교 대상 2개 초과|
|다른 모듈과의 관계|Analysis 모듈, Community 모듈, Interest 모듈과 데이터 결합|

### 5.4 Analysis 모듈

|항목|내용|
|---|---|
|모듈 책임|AI 분석 결과 조회 및 상태 관리|
|처리 흐름|1. 레포지토리 ID 수신 → 2. 최신 분석 결과 조회 → 3. 상태가 실패/근거 부족/불확실인 경우 화면 표시용 경고 포함 → 4. 응답 반환|
|입력|레포지토리 ID, analysis ID|
|출력|README 요약, Claim, 구현 근거, MCP/Skill/Eval/Tool-use 신호, Risk, 분석 상태|
|예외 상황|분석 실패, 근거 부족, 분류 불확실, 재분석 필요, AI 결과 없음|
|다른 모듈과의 관계|Analysis Agent (2차 분석)가 생성한 결과를 Repository/Explore 화면에 제공|

### 5.5 RepositoryBatchJob (Collector Step) 모듈

|항목|내용|
|---|---|
|모듈 책임|GitHub API를 통해 Agent 관련 레포지토리 후보와 메타데이터를 수집|
|처리 흐름|1. 수집 대상 쿼리 실행 → 2. 레포지토리 후보 수집 → 3. 중복 제거 → 4. 포함/제외 기준 필터링 → 5. README 및 주요 파일 신호 수집 → 6. DB 저장|
|입력|GitHub topic/keyword, 기존 레포지토리 목록, 사용자 제보 레포지토리 URL `[추정]`|
|출력|레포지토리 metadata, README snapshot, file tree snapshot|
|예외 상황|GitHub API Rate Limit, 레포지토리 삭제/비공개 전환, README 없음, 네트워크 오류|
|다른 모듈과의 관계|Summary Step, Analysis Agent (2차 분석), Report Worker의 입력 데이터 생성|

### 5.6 Change Detection 모듈

|항목|내용|
|---|---|
|모듈 책임|기존 레포지토리의 변경 사항을 감지하고 분석·알림 대상으로 전환|
|처리 흐름|1. 기존 snapshot 조회 → 2. 신규 metadata 수집 → 3. star 증가량, updated_at, release, README 변경 비교 → 4. 변경 이벤트 저장 → 5. 필요 시 AI 재분석 요청|
|입력|레포지토리 metadata snapshot|
|출력|change event, reanalysis request, notification event|
|예외 상황|데이터 불일치, API 실패, 변경 기준 미확정|
|다른 모듈과의 관계|Notification 모듈, Analysis Agent (2차 분석), Batch Management 모듈 연동|

### 5.7 Analysis Agent (2차 분석 에이전트)

|항목|내용|
|---|---|
|모듈 책임|README, 문서, 주요 파일 신호를 기반으로 AI 분석 결과 생성|
|처리 흐름|1. 분석 대상 레포지토리 선택 → 2. 입력 범위 제한 → 3. README 요약 → 4. Claim 추출 → 5. 구현 근거 정리 → 6. 유형 및 신호 분류 → 7. Risk 요약 → 8. 분석 상태 저장|
|입력|README, 레포지토리 metadata, file tree, 주요 파일 텍스트 일부 `[추정]`|
|출력|분석 결과, 분석 상태, 분석 이력|
|예외 상황|AI API 실패, 토큰 초과, 입력 부족, 응답 형식 오류, 분류 불확실|
|다른 모듈과의 관계|Analysis 모듈에 결과 제공, Admin 재분석 요청 처리|

### 5.8 Community 모듈

|항목|내용|
|---|---|
|모듈 책임|자유게시판, 레포지토리별 토론방, 댓글, 반응, 사용 후기 관리|
|처리 흐름|1. 로그인 사용자 작성 요청 → 2. 권한 확인 → 3. 콘텐츠 저장 → 4. 목록/상세 조회 시 숨김 상태 필터링 → 5. 신고 가능|
|입력|게시글, 댓글, 반응, 레포지토리 ID|
|출력|커뮤니티 목록, 상세, 댓글, 반응 수|
|예외 상황|비로그인 작성 시도, 작성자 불일치 수정/삭제, 숨김 콘텐츠 접근, 스팸/도배|
|다른 모듈과의 관계|Auth 모듈, Report/Abuse 모듈, Admin 모듈과 연동|

### 5.9 Admin 모듈

|항목|내용|
|---|---|
|모듈 책임|서비스 품질 관리를 위한 관리자 기능 제공|
|처리 흐름|1. 관리자 인증 → 2. 신고/카드/배치 상태 조회 → 3. 숨김/삭제/재분석 요청 실행 → 4. 감사 로그 저장|
|입력|신고 ID, 레포지토리 ID, 게시글 ID, 댓글 ID, 작업 ID|
|출력|처리 결과, 상태 변경, 감사 로그|
|예외 상황|권한 없음, 대상 없음, 이미 처리됨, 재분석 작업 실패|
|다른 모듈과의 관계|Community, Analysis Agent (2차 분석), Repository, Batch Management와 연동|

---

## 6. 인터페이스 설계

> API 프로토콜과 구체 Endpoint는 문서에 명시되어 있지 않으므로 REST/HTTPS 기반으로 `[추정]` 설계한다. 최종 API 규격은 `[확인 필요]`.

### 6.1 인터페이스 목록

|인터페이스명|유형|호출 주체|대상 시스템|프로토콜|요청 데이터|응답 데이터|에러 처리|
|---|---|---|---|---|---|---|---|
|GitHub OAuth Login|외부|Web UI|GitHub OAuth|HTTPS/OAuth `[추정]`|client_id, redirect_uri, scope|OAuth code|OAuth 실패 처리|
|GitHub OAuth Callback|외부/내부|GitHub OAuth|API 서버|HTTPS|code, state|JWT, 사용자 정보|code 만료, state 불일치|
|Repository Search API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|keyword, language, topic, period, bucket|레포지토리 list|400, 500|
|Repository Detail API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|repo_id|레포지토리 detail, analysis, community summary|404, hidden|
|Repository Compare API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|repo_ids 최대 2개|compare result|400, 404|
|Report List API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|period, type|report list/detail|404|
|Bookmark API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|repo_id|bookmark status|401, 409|
|Read Status API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|repo_id, read_status|read status|401|
|Notification API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|user_id, cursor|notification list|401|
|Community Post API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|title, body, board_type, repo_id|post|401, 403|
|Comment API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|post_id, body|comment|401, 403|
|Report Abuse API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|target_type, target_id, reason|report status|401|
|Admin Moderation API|내부|Admin UI|API 서버|HTTPS/REST `[추정]`|target_id, action, reason|moderation result|401, 403|
|Reanalysis Request API|내부|Admin UI|API 서버|HTTPS/REST `[추정]`|repo_id, reason|job_id|401, 403|
|GitHub Repository Collect API|외부|RepositoryBatchJob (Collector Step)|GitHub API|HTTPS|query/topic/repository|repository metadata|Rate Limit, retry|
|AI Analyze API|외부|RepositoryBatchJob (Summary Step) / Analysis Agent|AI Provider|HTTPS `[확인 필요]`|README, metadata, prompt|analysis result|retry/fail state|
|Repository Suggest API|내부|Web UI|API 서버|HTTPS/REST `[추정]`|repo_url|suggest status|401, 400|

### 6.2 주요 내부 API 상세

#### 6.2.1 로그인 시작 API

- Method: `GET`
    
- Endpoint: `/api/auth/github/login`
    
- Description: GitHub OAuth 인증 화면으로 리다이렉트한다.
    
- Request:
    
    ```json
    {
      "redirectUri": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "authorizationUrl": "string"
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_001|OAuth 설정 누락|
    |AUTH_002|잘못된 redirectUri|
    

#### 6.2.2 OAuth Callback API

- Method: `GET`
    
- Endpoint: `/api/auth/github/callback`
    
- Description: GitHub OAuth code를 받아 내부 사용자 생성/갱신 후 JWT를 발급한다.
    
- Request:
    
    ```json
    {
      "code": "string",
      "state": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "accessToken": "jwt",
      "refreshToken": "jwt 또는 opaque token [확인 필요]",
      "user": {
        "id": "string",
        "githubLogin": "string",
        "role": "USER"
      }
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_101|OAuth code 검증 실패|
    |AUTH_102|state 불일치|
    |AUTH_103|제한된 사용자|
    

#### 6.2.3 레포지토리 검색 API

- Method: `GET`
    
- Endpoint: `/api/repositories`
    
- Description: 내부 Explore Dataset에서 레포지토리를 검색하거나 지정된 버킷 기준에 맞춰 추천 목록을 조회한다. bucket 파라미터 지정 시 아래의 5대 목적별 추천 버킷 정책이 정렬 및 필터로 적용된다.
  - 급상승(trending): 최근 7일 Star 증가량 기준 정렬 (`stars_7d DESC`). (필터: `archived = false`, `fork = false`, `pushed_at >= now - 30 days`)
  - 활발히 개발 중인(active): 최근 push 및 commit 활동 기준 정렬 (`pushed_at DESC`, `commits_30d DESC`). (필터: `pushed_at >= now - 14 days` 혹은 `commits_30d >= N`)
  - 새로 발견된(new): 서비스 수집 시점 또는 GitHub 생성일 기준 정렬 (`first_seen_at DESC`). (필터: 최소 Star 수 충족, README 존재 여부)
  - 검증된 인기(popular): 전체 Star 수 기준 정렬 (`stars_total DESC`). (필터: 최근 90일 이내 활동 기록 존재)
  - 커뮤니티 검증(community): 실행 보고, 북마크, 댓글 수 등 사용자 피드백 정렬 (`run_reports_count DESC`). (필터: MVP 초기에는 하단에 배치하거나 비활성 처리)
    
- Request:
    
    ```json
    {
      "keyword": "string",
      "language": "string",
      "topic": "string",
      "period": "weekly|monthly|custom",
      "agentType": "MCP|Skill|Eval|ToolUse|Framework|Other",
      "bucket": "trending|active|new|popular|community",
      "page": 1,
      "size": 20
    }
    ```
    
- Response:
    
    ```json
    {
      "items": [
        {
          "repositoryId": "string",
          "fullName": "owner/repository",
          "description": "string",
          "githubUrl": "string",
          "agentType": "string",
          "stars": 1234,
          "trendSummary": "string",
          "analysisStatus": "COMPLETED"
        }
      ],
      "page": 1,
      "size": 20,
      "total": 100
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |REPO_001|잘못된 검색 조건|
    |REPO_002|검색 인덱스 오류|
    |COMMON_500|서버 오류|
    

#### 6.2.4 레포지토리 상세 API

- Method: `GET`
    
- Endpoint: `/api/repositories/{repositoryId}`
    
- Description: 레포지토리 카드, AI 분석 결과, 커뮤니티 요약을 조회한다.
    
- Request:
    
    ```json
    {
      "repositoryId": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "repository": {
        "id": "string",
        "fullName": "owner/repository",
        "githubUrl": "string",
        "description": "string",
        "language": "string",
        "topics": ["agent", "mcp"],
        "stars": 1234
      },
      "summary": {
        "status": "completed | insufficient_context | failed",
        "oneLineSummary": "string",
        "readmeSummary": "string",
        "projectPurpose": "string",
        "targetUsers": ["string"],
        "possibleAgentRelevance": {
          "level": "high | medium | low | unknown",
          "reason": "string"
        },
        "followupHints": ["string"],
        "summaryLimitations": ["string"],
        "generatedAt": "string"
      },
      "analysis": {
        "status": "completed | insufficient_evidence | uncertain_classification | failed | reanalysis_needed",
        "agentType": "string",
        "techStackSummary": "string",
        "claims": ["string"],
        "evidenceSignals": ["string"],
        "riskSignals": ["string"],
        "followUpGuide": ["string"],
        "analysisStartedAt": "string",
        "analysisCompletedAt": "string"
      },
      "communitySummary": {
        "comments": 10,
        "reviews": 3,
        "reports": 0
      }
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |REPO_101|레포지토리 없음|
    |REPO_102|숨김 처리된 레포지토리|
    |ANALYSIS_101|분석 결과 없음|
    

#### 6.2.5 레포지토리 비교 API

- Method: `POST`
    
- Endpoint: `/api/repositories/compare`
    
- Description: 최대 2개 레포지토리의 Claim, 구현 근거, 커뮤니티 피드백을 비교한다.
    
- Request:
    
    ```json
    {
      "repositoryIds": ["repository-1", "repository-2"]
    }
    ```
    
- Response:
    
    ```json
    {
      "items": [
        {
          "repositoryId": "repository-1",
          "fullName": "owner/repository",
          "agentType": "MCP",
          "claims": ["string"],
          "evidenceSignals": ["string"],
          "riskSignals": ["string"],
          "communitySummary": "string"
        }
      ]
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |REPO_201|비교 대상은 최대 2개|
    |REPO_202|비교 대상 중 존재하지 않는 레포지토리 포함|
    

#### 6.2.6 북마크 API

- Method: `POST`
    
- Endpoint: `/api/users/me/bookmarks`
    
- Description: 로그인 사용자가 관심 레포지토리를 북마크한다.
    
- Request:
    
    ```json
    {
      "repositoryId": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "repositoryId": "string",
      "bookmarked": true
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_401|인증 필요|
    |BOOKMARK_001|이미 북마크됨|
    |REPO_101|레포지토리 없음|
    

#### 6.2.7 커뮤니티 게시글 작성 API

- Method: `POST`
    
- Endpoint: `/api/community/posts`
    
- Description: 자유게시판 또는 레포지토리별 토론방 게시글을 작성한다.
    
- Request:
    
    ```json
    {
      "boardType": "FREE|REPOSITORY",
      "repositoryId": "string|null",
      "title": "string",
      "body": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "postId": "string",
      "status": "PUBLISHED"
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_401|인증 필요|
    |COMMUNITY_001|필수 입력 누락|
    |COMMUNITY_002|숨김/제한 사용자|
    

#### 6.2.8 신고 API

- Method: `POST`
    
- Endpoint: `/api/reports`
    
- Description: 게시글, 댓글, 분석 오류, 구현 근거 보완 제안을 신고 또는 제출한다.
    
- Request:
    
    ```json
    {
      "targetType": "POST|COMMENT|ANALYSIS|REPOSITORY_CARD",
      "targetId": "string",
      "reasonType": "ABUSE|SPAM|ANALYSIS_ERROR|EVIDENCE_SUGGESTION|OTHER",
      "description": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "reportId": "string",
      "status": "SUBMITTED"
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_401|인증 필요|
    |REPORT_001|신고 대상 없음|
    |REPORT_002|중복 신고 제한|
    

#### 6.2.9 관리자 재분석 요청 API

- Method: `POST`
    
- Endpoint: `/api/admin/repositories/{repositoryId}/reanalyze`
    
- Description: 관리자가 특정 레포지토리에 대한 AI 재분석 작업을 요청한다.
    
- Request:
    
    ```json
    {
      "target": "SUMMARY | ANALYSIS | ALL",
      "reason": "string",
      "force": false
    }
    ```
    
- Response:
    
    ```json
    {
      "jobId": "string",
      "status": "QUEUED"
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_403|관리자 권한 필요|
    |REPO_101|레포지토리 없음|
    |JOB_001|이미 대기 중인 재분석 작업 존재|
    

#### 6.2.10 레포지토리 제보 API

- Method: `POST`
    
- Endpoint: `/api/repositories/suggest`
    
- Description: 로그인 사용자가 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보한다.
    
- Request:
    
    ```json
    {
      "repositoryUrl": "string"
    }
    ```
    
- Response:
    
    ```json
    {
      "suggestId": "string",
      "status": "SUBMITTED"
    }
    ```
    
- Error Code:
    
    |Code|설명|
    |---|---|
    |AUTH_401|인증 필요|
    |SUGGEST_400|잘못된 URL 형식|
    

### 6.3 공통 에러 응답 형식

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": {}
  }
}
```

|공통 코드|설명|
|---|---|
|COMMON_400|잘못된 요청|
|AUTH_401|인증 필요|
|AUTH_403|권한 없음|
|COMMON_404|대상 없음|
|COMMON_409|중복 또는 상태 충돌|
|COMMON_429|요청 제한|
|COMMON_500|서버 오류|
|COMMON_503|외부 연동 장애|

---

## 7. 데이터 설계

> 데이터베이스 종류와 물리 스키마는 문서에 명시되어 있지 않다. 아래 구조는 요구사항 구현을 위한 논리 데이터 모델이며 `[추정]`이다.

### 7.1 주요 엔티티

|엔티티|설명|
|---|---|
|User|GitHub OAuth로 로그인한 사용자|
|Repository|GitHub에서 수집한 레포지토리 기본 정보|
|RepositorySnapshot|특정 시점의 star, fork, updated_at, release 등 변경 감지용 스냅샷|
|RepositoryAnalysis|AI 분석 결과|
|AnalysisClaim|README Claim|
|EvidenceSignal|구현 근거 신호|
|RiskSignal|위험 요소 신호|
|ReportDocument|주간/월간 탐색 리포트|
|Bookmark|사용자 관심 레포지토리|
|ReadStatus|사용자 레포지토리 읽음 상태|
|Notification|사이트 내 알림|
|CommunityPost|자유게시판/레포지토리 토론방 게시글|
|Comment|게시글 댓글|
|Reaction|게시글/댓글 반응|
|Report|신고, 분석 오류 제보, 구현 근거 보완 제안|
|AdminActionLog|관리자 조치 로그|
|CollectionJob|수집/분석/리포트 생성 배치 작업|
|ChangeEvent|레포지토리 변경 이벤트|

#### 7.1.1 에이전트 유형 매핑 정책
기획상의 16가지 상세 에이전트 범위는 데이터베이스 `agent_type` 저장 시 다음과 같이 매핑된다.
- **MCP**: MCP Server, MCP Client
- **Skill**: Agent Skill, Claude Skill, `SKILL.md` 기반 프로젝트
- **Eval**: Eval Harness, Agent Benchmark
- **ToolUse**: Tool-use Framework
- **Framework**: AI Agent, Agent Framework, Coding Agent, Browser Agent, Multi-Agent System
- **Other**: Agent Observability / Tracing, Guardrail, Human-in-the-loop

### 7.2 ERD

```mermaid
erDiagram
    USER ||--o{ USER_AUTH_TOKEN : has
    USER ||--o{ BOOKMARK : creates
    USER ||--o{ READ_STATUS : marks
    USER ||--o{ FREE_POST : writes
    USER ||--o{ REPOSITORY_POST : writes
    USER ||--o{ COMMENT : writes
    USER ||--o{ REACTION : reacts
    USER ||--o{ REPORT : submits
    USER ||--o{ NOTIFICATION : receives

    REPOSITORY ||--o{ REPOSITORY_SNAPSHOT : has
    REPOSITORY ||--o{ REPOSITORY_FILE : has
    REPOSITORY_SNAPSHOT ||--o{ REPOSITORY_SUMMARY : generates
    REPOSITORY_SNAPSHOT ||--o{ REPOSITORY_ANALYSIS : generates
    REPOSITORY ||--o{ BOOKMARK : bookmarked
    REPOSITORY ||--o{ READ_STATUS : read
    REPOSITORY ||--o{ REPOSITORY_POST : discussed
    REPOSITORY ||--o{ CHANGE_EVENT : changes

    REPOSITORY_ANALYSIS ||--o{ ANALYSIS_CLAIM : includes
    REPOSITORY_ANALYSIS ||--o{ EVIDENCE_SIGNAL : includes
    REPOSITORY_ANALYSIS ||--o{ RISK_SIGNAL : includes

    FREE_POST ||--o{ COMMENT : has
    REPOSITORY_POST ||--o{ COMMENT : has
    FREE_POST ||--o{ REACTION : has
    REPOSITORY_POST ||--o{ REACTION : has
    COMMENT ||--o{ REACTION : has

    REPORT ||--o{ ADMIN_ACTION_LOG : handled_by
    COLLECTION_JOB ||--o{ CHANGE_EVENT : creates

    USER {
        string user_id PK
        string github_id
        string github_login
        string display_name
        string role
        string status
        datetime created_at
        datetime updated_at
    }

    USER_AUTH_TOKEN {
        string token_id PK
        string user_id FK
        string encrypted_token
        string token_type
        datetime expires_at
    }

    REPOSITORY {
        string repository_id PK
        string github_repo_id
        string full_name
        string github_url
        string description
        string primary_language
        string topics
        string visibility_status
        datetime first_collected_at
        datetime last_collected_at
    }

    REPOSITORY_SNAPSHOT {
        string snapshot_id PK
        string repository_id FK
        integer stars
        integer forks
        integer issues
        integer watchers
        datetime pushed_at
        datetime captured_at
    }

    REPOSITORY_FILE {
        string file_id PK
        string repository_id FK
        string path
        string file_type
        string content_hash
        datetime collected_at
    }

    REPOSITORY_SUMMARY {
        string summary_id PK
        string repository_id FK
        string snapshot_id FK
        string status
        string one_line_summary
        string readme_summary
        string project_purpose
        json target_users
        json possible_agent_relevance
        json followup_hints
        json summary_limitations
        datetime generated_at
        string error_message
    }

    REPOSITORY_ANALYSIS {
        string analysis_id PK
        string repository_id FK
        string snapshot_id FK
        string status
        string agent_type
        string tech_stack_summary
        string follow_up_guide
        datetime analysis_started_at
        datetime analysis_completed_at
        string error_message
    }

    ANALYSIS_CLAIM {
        string claim_id PK
        string analysis_id FK
        string claim_text
        float confidence
    }

    EVIDENCE_SIGNAL {
        string evidence_id PK
        string analysis_id FK
        string signal_type
        string path
        string summary
        float confidence
    }

    RISK_SIGNAL {
        string risk_id PK
        string analysis_id FK
        string risk_type
        string summary
        string severity
    }

    REPORTS_DOCUMENT {
        string report_doc_id PK
        string period_type
        datetime period_start
        datetime period_end
        string title
        string body
        string status
    }

    BOOKMARK {
        string bookmark_id PK
        string user_id FK
        string repository_id FK
        datetime created_at
    }

    READ_STATUS {
        string read_status_id PK
        string user_id FK
        string repository_id FK
        string status
        datetime read_at
    }

    NOTIFICATION {
        string notification_id PK
        string user_id FK
        string repository_id FK
        string type
        string title
        string body
        datetime read_at
        datetime created_at
    }

    FREE_POST {
        string post_id PK
        string user_id FK
        string title
        string body
        string status
        datetime created_at
    }

    REPOSITORY_POST {
        string post_id PK
        string user_id FK
        string repository_id FK
        string title
        string body
        string status
        datetime created_at
    }

    COMMENT {
        string comment_id PK
        string post_id FK
        string post_type
        string user_id FK
        string body
        string status
        datetime created_at
    }

    REACTION {
        string reaction_id PK
        string user_id FK
        string target_type
        string target_id
        string reaction_type
    }

    REPORT {
        string report_id PK
        string reporter_id FK
        string target_type
        string target_id
        string reason_type
        string status
        datetime created_at
    }

    ADMIN_ACTION_LOG {
        string log_id PK
        string admin_id FK
        string action_type
        string target_type
        string target_id
        string reason
        datetime created_at
    }

    COLLECTION_JOB {
        string job_id PK
        string job_type
        string status
        datetime started_at
        datetime ended_at
        string error_message
    }

    CHANGE_EVENT {
        string event_id PK
        string repository_id FK
        string event_type
        string before_value
        string after_value
        datetime detected_at
    }
```

### 7.3 테이블 정의

|테이블명|설명|주요 컬럼|PK|FK|비고|
|---|---|---|---|---|---|
|users|사용자 정보|user_id, github_id, github_login, display_name, role, status, created_at, updated_at|user_id|-|GitHub OAuth 기반. updated_at 추가 및 display_name 컬럼 보완.|
|user_auth_tokens|사용자 OAuth 토큰 또는 세션 관련 정보|token_id, user_id, encrypted_token, token_type, expires_at|token_id|user_id|사용자의 GitHub OAuth Refresh Token을 AES-256 양방향 암호화하여 DB에 보관. JWT 세션 토큰은 클라이언트 쿠키로 관리하며 DB 미저장.|
|repositories|GitHub 레포지토리 기본 정보|repository_id, github_repo_id, full_name, github_url, description, primary_language, topics, visibility_status, first_collected_at, last_collected_at|repository_id|-|숨김 상태 포함. 수집 시간 추적을 위해 first_collected_at, last_collected_at 추가.|
|repository_snapshots|변경 감지용 스냅샷|snapshot_id, repository_id, stars, forks, issues, watchers, pushed_at, captured_at|snapshot_id|repository_id|star 증가량 계산|
|repository_files|README 및 주요 파일 신호|file_id, repository_id, path, file_type, content_hash, collected_at|file_id|repository_id|분석 대상이 되는 README.md 및 주요 설정 파일(package.json, pyproject.toml 등)의 텍스트에 한해 원문 저장.|
|repository_summaries|1차 요약 결과|summary_id, repository_id, snapshot_id, status, one_line_summary, readme_summary, project_purpose, target_users(JSON), possible_agent_relevance(JSON), followup_hints(JSON), summary_limitations(JSON), generated_at, error_message|summary_id|repository_id, snapshot_id|1차 요약 서비스가 RepositoryBatchJob의 Summary Step에서 동기 생성한다. status는 completed, insufficient_context, failed 중 하나의 값을 가진다. possible_agent_relevance는 level/reason을 포함한 고정 JSON 포맷을 적용한다. 다국어 지원을 위해 one_line_summary, readme_summary, project_purpose 등의 텍스트 데이터는 국문/영문 동시 적재 포맷(예: `{"ko": "...", "en": "..."}` 형태의 JSON 또는 TEXT)으로 보관한다.|
|repository_analyses|AI 분석 결과|analysis_id, repository_id, snapshot_id, status, agent_type, tech_stack_summary, follow_up_guide, analysis_started_at, analysis_completed_at, error_message|analysis_id|repository_id, snapshot_id|2차 분석 에이전트가 백그라운드 비동기 실행한다. status는 not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed 중 하나의 값을 가진다. agent_type은 MVP 단일 대표 유형이며 복수 유형은 향후 agent_types JSON으로 확장한다. AI 모델은 GPT-4o / GPT-5.4 mini 하이브리드 조합을 통해 도출한다. 다국어 지원을 위해 follow_up_guide 등의 텍스트 데이터는 국문/영문 동시 적재 포맷(예: `{"ko": "...", "en": "..."}` 형태의 JSON 또는 TEXT)으로 보관한다. analysis_started_at 및 analysis_completed_at으로 시각 추적을 상세화한다.|
|analysis_claims|README Claim|claim_id, analysis_id, claim_text, confidence|claim_id|analysis_id|Confidence는 AI가 추출한 주장에 대응하는 코드 레벨 구현 근거의 정합성 비율을 기준으로 0.0~1.0 사이의 실수 값으로 산정.|
|evidence_signals|구현 근거 신호|evidence_id, analysis_id, signal_type, path, summary, confidence|evidence_id|analysis_id|정적 신호 기반|
|risk_signals|위험 요소 신호|risk_id, analysis_id, risk_type, summary, severity|risk_id|analysis_id|위험 신호의 심각도를 Critical, Major, Minor, Suggestion of 4단계 분류 기준으로 산정.|
|reports_documents|주간/월간 탐색 리포트|report_doc_id, period_type, period_start, period_end, title, body, status|report_doc_id|-|AI가 수집된 분석 결과를 취합하여 초안을 자동 생성하고, 관리자의 최종 검토 및 보완을 거쳐 발행.|
|bookmarks|북마크|bookmark_id, user_id, repository_id, created_at|bookmark_id|user_id, repository_id|unique(user_id, repository_id)|
|read_statuses|읽음 처리|read_status_id, user_id, repository_id, status, read_at|read_status_id|user_id, repository_id|읽음/미읽음|
|notifications|사이트 내 알림|notification_id, user_id, repository_id, type, title, body, read_at, created_at|notification_id|user_id, repository_id|F12 (MVP 대상: 새 Release 등록 및 Star 급증 알림 우선 적용, Issue/PR 변화는 후속 확장)|
|free_posts|자유게시판 게시글|post_id, user_id, title, body, status, created_at|post_id|user_id|자유게시판용 독립 테이블|
|repository_posts|레포지토리별 토론방 게시글|post_id, user_id, repository_id, title, body, status, created_at|post_id|user_id, repository_id|repository_id 기반 복합 인덱스(repository_id, created_at) 적용|
|comments|댓글|comment_id, post_id, post_type, user_id, body, status, created_at|comment_id|post_id, user_id|post_type 컬럼('FREE' 또는 'REPOSITORY')을 추가하여 다형성 외래키 구조의 식별성 보완|
|reactions|반응|reaction_id, user_id, target_type, target_id, reaction_type|reaction_id|user_id|중복 제한 필요|
|reports|신고/제보|report_id, reporter_id, target_type, target_id, reason_type, description, status|report_id|reporter_id|분석 오류 제보 포함|
|admin_action_logs|관리자 조치 로그|log_id, admin_id, action_type, target_type, target_id, reason, created_at|log_id|admin_id|감사 로그|
|collection_jobs|배치 작업|job_id, job_type, status, started_at, ended_at, error_message|job_id|-|관리자 배치 상태 조회|
|change_events|레포지토리 변경 이벤트|event_id, repository_id, event_type, before_value, after_value, detected_at|event_id|repository_id|알림 및 재분석 트리거|

### 7.4 주요 데이터 흐름

```mermaid
flowchart TD
    %% 데이터 수집 및 1차 요약 (Spring Batch Job)
    subgraph BatchJob["Spring Batch Job (RepositoryBatchJob)"]
        Collector[Collector Step (수집)] --> Snapshot[Repository Snapshot 생성]
        Snapshot --> SummaryService[Summary Step (1차 요약)]
    end
    
    GitHub[GitHub API] --> Collector
    Snapshot --> DB[(Database)]
    SummaryService --> SummaryDB[(repository_summaries)]
    
    %% 2차 분석 에이전트 (비동기)
    SummaryService --> Queue[백그라운드 분석 큐]
    Queue --> AnalysisWorker[Analysis Agent (2차 분석)]
    AnalysisWorker --> AnalysisDB[(repository_analyses)]
    
    %% 보고서 및 서비스 제공
    AnalysisDB --> ReportWorker[Report Worker]
    ReportWorker --> ReportDB[(reports_documents)]
    
    %% API 제공 및 사용자 인터페이스
    SummaryDB --> API[API Server]
    AnalysisDB --> API
    API --> UI[User UI]

    User[Login User] --> Community[Community Data]
    Community --> DB

    Change[Change Detection] --> Notification[Notification 생성]
    Notification --> DB
```

#### 7.4.1 배치 파이프라인 시퀀스

Spring Batch Job(`RepositoryBatchJob`) 내부의 수집 및 요약 Step과 2차 분석(Analysis Agent)의 비동기 연계를 위한 배치 파이프라인 시퀀스는 다음과 같이 동작한다.

```mermaid
sequenceDiagram
    participant Scheduler as Scheduler (Cron/Quartz)
    participant Job as RepositoryBatchJob (Spring Batch)
    participant DB as Database
    participant LLM as LLM API (GPT-4o mini)
    participant Queue as Background Queue
    participant Agent as Analysis Agent (2차 분석)

    Scheduler->>Job: 1. 배치 구동 (12시간 주기)
    activate Job
    
    Note over Job, DB: Step 1: 수집 (Collector Step)
    Job->>DB: GitHub metadata 조회 및 repository_snapshots 생성
    activate DB
    DB-->>Job: snapshot_id 반환
    deactivate DB

    Note over Job, LLM: Step 2: 요약 (Summary Step)
    Job->>DB: 수집된 README, shallow file tree 조회
    activate DB
    DB-->>Job: 데이터 반환
    deactivate DB
    Job->>LLM: 1차 요약 생성 요청 (LLM Chain)
    activate LLM
    LLM-->>Job: 요약 결과 반환
    deactivate LLM
    Job->>DB: repository_summaries 저장 (status=completed)
    
    Job->>Queue: 2. 백그라운드 분석 큐에 snapshot_id 인입
    activate Queue
    Queue-->>Job: 인입 완료
    deactivate Queue
    deactivate Job

    Note over Agent, DB: 백그라운드 비동기 처리 루프 (큐 디큐 방식)
    Queue->>Agent: 3. snapshot_id 디큐 (비동기)
    activate Agent
    Agent->>DB: 정적 파일 구조 및 설정 파일 신호 조회
    activate DB
    DB-->>Agent: 데이터 반환
    deactivate DB
    Agent->>Agent: 2차 정적 신호 대조 (Claims / Risks)
    Agent->>DB: repository_analyses 저장 (status=completed)
    deactivate Agent
```

#### 7.4.2 Stale 상태 감지 및 reanalysis_needed 마킹 로직 설계

1. **Stale Summary (1차 요약 만료) 판단**:
   - 사용자가 레포지토리 상세 페이지를 조회하거나 API를 호출할 때, 해당 레포지토리의 최신 `repository_snapshots`의 `snapshot_id`와 현재 조회하려는 `repository_summaries`의 `snapshot_id`를 비교한다.
   - **비교 로직**:
     $$\text{latest\_snapshot\_id} \neq \text{summary.snapshot\_id}$$
     인 경우, 해당 요약은 **Stale Summary**로 동적 판단하고 UI 상에 "새 업데이트 이후 미요약" 경고 문구를 표시한다.
2. **Analysis Stale 및 reanalysis_needed 마킹**:
   - Spring Batch 프레임워크와 결합된 상태 체크 배치(또는 Collector Step 실행 시)는 레포지토리의 최신 `repository_snapshots`가 생성되었으나 해당 `snapshot_id`를 참조하는 `repository_analyses` 레코드가 존재하지 않는 경우를 식별한다.
   - **마킹 로직**:
     기존 `repository_analyses` 레코드 중 최신이 아닌(stale) 레코드들의 `status`를 `reanalysis_needed`로 일괄 업데이트(마킹)하고, UI에서 재분석 대기 중 상태 경고를 노출한다.

```mermaid
sequenceDiagram
    actor User as User / Client
    participant API as API Server
    participant DB as Database
    participant Batch as Status Checker (Spring Batch)

    %% 1차 요약 Stale 판단 (API 호출 시 동적 비교)
    User->>API: 1. 레포지토리 상세 조회 요청
    activate API
    API->>DB: 최신 snapshot_id 및 최신 요약(snapshot_id) 조회
    activate DB
    DB-->>API: 최신 snapshot_id, 요약 데이터 반환
    deactivate DB
    alt 최신 snapshot_id == 요약.snapshot_id
        API->>API: 정상 요약 상태 반환 (summary.status)
    else 최신 snapshot_id != 요약.snapshot_id
        API->>API: Stale Summary 상태로 동적 판정 (화면 경고 유도)
    end
    API-->>User: 레포지토리 카드 정보 및 상태 반환
    deactivate API

    %% 2차 분석 Stale 및 reanalysis_needed 마킹 (배치/이벤트 기반)
    Note over Batch, DB: 새 스냅샷 생성 후 또는 주기적 스캔
    Batch->>DB: 2. 최신 snapshot_id를 가지지 못한 repository_analyses 조회
    activate DB
    DB-->>Batch: 대상 레코드 목록 반환
    deactivate DB
    Batch->>DB: 3. 해당 repository_analyses의 status를 'reanalysis_needed'로 마킹
    activate DB
    DB-->>Batch: 업데이트 완료
    deactivate DB
```

### 7.5 데이터 보관 정책

|데이터|보관 정책|비고|
|---|---|---|
|사용자 계정|탈퇴 시 Soft Delete 처리 후 30일 유예 기간 보관함. 영구 삭제(Hard Delete) 시에는 참조 무결성 오류 방지를 위해 해당 사용자가 작성한 게시글 및 댓글의 user_id를 시스템 예약 비식별 계정 ID ('withdrawn_user')로 일괄 UPDATE 처리 후 영구 삭제함|개인정보보호법 준수 및 참조 무결성 확보|
|GitHub OAuth Token|DB 저장 시 AES-256-GCM 알고리즘으로 양방향 암호화하여 저장하며, 암호화 키는 KMS(Key Management Service)를 사용해 관리함. 회원 탈퇴 시 즉시 물리적 삭제(Hard Delete) 처리함.|KMS 관리 정책 수립|
|JWT|Access Token(만료 1시간, Secure HttpOnly Cookie 및 Client In-Memory 보관), Refresh Token(만료 14일, DB 저장 및 Secure HttpOnly Cookie 제공)|XSS 탈취 방지 및 보안 강화|
|Repository Metadata|내부 Explore Dataset으로 지속 보관 `[추정]`|삭제/비공개 전환 시 정책 필요|
|README/File Snapshot|변경 감지 및 분석 근거로 README 및 주요 설정/구조 파일(pushed_at 기준)로 대상을 한정해 텍스트 데이터만 최소 저장하며 외부 원문 노출은 배제함|저작권 라이선스 리스크 방지 및 스토리지 예산 통제|
|AI 분석 결과|분석 이력과 상태를 함께 보관 `[추정]`|재분석 이력 관리|
|커뮤니티 콘텐츠|탈퇴 시 삭제하지 않고 작성자명을 '탈퇴 회원'으로 비식별화(Anonymize) 처리하여 데이터 무결성 유지|데이터 무결성 유지|
|신고 데이터|관리자 검토 이력과 함께 보관 `[추정]`|보관 기간 `[확인 필요]`|
|관리자 로그|감사 목적으로 보관 `[추정]`|보관 기간 `[확인 필요]`|
|배치 로그|장애 분석을 위해 보관 `[추정]`|보관 기간 `[확인 필요]`|

---

## 8. 화면 설계

### 8.1 화면 목록

|화면 ID|화면명|사용자|주요 기능|입력 항목|출력 항목|연결 화면|
|---|---|---|---|---|---|---|
|SCR-001|메인/트렌드 화면|비로그인/로그인|이번 기간 트렌드, 팔로우업 목록, 주목 레포지토리 조회|기간, 카테고리|트렌드 요약, 레포지토리 카드 목록|리포트, 레포지토리 상세, 검색|
|SCR-002|주간/월간 리포트 화면|비로그인/로그인|Period 리포트 조회|기간, 리포트 타입|MCP/Skill/Eval/Tool-use 흐름, 추천 레포지토리|레포지토리 상세|
|SCR-003|레포지토리 검색/목록 화면|비로그인/로그인|레포지토리 검색, 필터링|검색어, 언어, 토픽, 기간|레포지토리 목록, 분석 상태, 요약|레포지토리 상세, 비교|
|SCR-004|레포지토리 상세/카드 화면|비로그인/로그인|README 요약, Claim, 구현 근거, Risk, 커뮤니티 조회|레포지토리 ID|레포지토리 카드, 분석 결과, 댓글/토론|GitHub 원본, 비교, 북마크|
|SCR-005|레포지토리 비교 화면|비로그인/로그인|최대 2개 레포지토리 비교|레포지토리 IDs|유형, Claim, 구현 근거, Risk, 커뮤니티 비교|레포지토리 상세|
|SCR-006|로그인 화면|비로그인|GitHub OAuth 로그인|GitHub OAuth|로그인 결과|메인|
|SCR-007|내 관심 레포지토리 화면|로그인|북마크/읽음 목록 관리|사용자 ID, 필터|관심 레포지토리, 읽음 상태|레포지토리 상세|
|SCR-008|알림 화면|로그인|변경 알림 조회, 읽음 처리|알림 ID|변경 알림 목록|레포지토리 상세|
|SCR-009|자유게시판 목록 화면|비로그인/로그인|자유 게시글 목록 조회|검색어, 페이지|게시글 목록|게시글 상세|
|SCR-010|자유게시판 상세 화면|비로그인/로그인|게시글/댓글 조회, 작성, 수정, 삭제|post ID, 댓글|게시글, 댓글|신고|
|SCR-011|자유게시글 작성/수정 화면|로그인|게시글 작성/수정|제목, 본문|저장 결과|게시글 상세|
|SCR-012|레포지토리 토론 영역|비로그인/로그인|레포지토리별 게시글/댓글/후기 조회·작성|레포지토리 ID, 글/댓글|토론 목록|레포지토리 상세|
|SCR-013|신고/수정 요청 화면|로그인|신고, 분석 오류 제보, 구현 근거 보완 제안|대상, 사유, 설명|신고 접수 결과|관리자 신고 목록|
|SCR-014|관리자 대시보드|관리자|신고, 배치 상태, 카드 관리 요약|관리자 ID|운영 지표|신고 관리, 배치 관리|
|SCR-015|관리자 신고 관리 화면|관리자|신고 조회, 숨김/삭제 처리|신고 ID, 상태|신고 목록, 처리 결과|게시글/댓글/카드|
|SCR-016|관리자 레포지토리 카드 관리 화면|관리자|카드 숨김, 재분석 요청|레포지토리 ID, 사유|처리 결과|레포지토리 상세|
|SCR-017|관리자 배치 상태 화면|관리자|수집/분석 작업 상태 조회, 재실행|job ID|작업 상태, 오류|재실행 요청|

### 8.2 사용자 화면 흐름

```mermaid
flowchart LR
    A[메인/트렌드 화면] --> B[주간/월간 리포트]
    A --> C[레포지토리 검색/목록]
    A --> D[레포지토리 상세/카드]
    B --> D
    C --> D
    C --> E[레포지토리 비교]
    D --> E
    D --> F[GitHub 원본]
    D --> G[레포지토리 토론 영역]

    A --> H[로그인]
    H --> I[내 관심 레포지토리]
    H --> J[알림]
    I --> D
    J --> D

    A --> K[자유게시판 목록]
    K --> L[게시글 상세]
    L --> M[게시글 작성/수정]
    L --> N[신고/수정 요청]
```

### 8.3 관리자 화면 흐름

```mermaid
flowchart LR
    A[관리자 로그인/권한 확인] --> B[관리자 대시보드]
    B --> C[신고 관리]
    B --> D[레포지토리 카드 관리]
    B --> E[배치 상태]
    C --> F[게시글/댓글 숨김 또는 삭제]
    C --> G[분석 오류 검토]
    G --> H[재분석 요청]
    D --> I[레포지토리 카드 숨김]
    D --> H
    E --> J[수집 작업 재실행]
```

### 8.4 주요 UI 구성 원칙

|원칙|설계 내용|
|---|---|
|빠른 스캐닝|메인과 목록 화면은 카드형 요약, 상태 배지, 주요 신호 중심으로 구성|
|정보 계층화|레포지토리 상세에서 기본 요약 → Claim → 구현 근거 → Risk → 팔로우업 가이드 순으로 배치|
|불확실성 표시|분석 실패, 근거 부족, 분류 불확실, 재분석 필요 상태를 명확히 표시|
|자동 분석/커뮤니티 분리|레포지토리 카드 내에서도 시스템 분석 결과와 커뮤니티 피드백 영역을 분리|
|3클릭 이내 접근|메인 → 레포지토리 상세 → GitHub 원본/커뮤니티까지 핵심 흐름을 3단계 이내로 설계|
|반응형 지원|PC와 모바일에서 레포지토리 카드, 비교표, 리포트를 읽을 수 있도록 구성 `[확인 필요]`|

---

## 9. 업무 흐름 설계

### 9.1 업무 목록

|업무명|시작 조건|처리 절차|종료 조건|예외 상황|
|---|---|---|---|---|
|기술 트렌드 탐색|사용자가 메인 진입|기간별 트렌드/팔로우업 목록 조회 → 주요 흐름 확인 → 레포지토리 선택|레포지토리 상세 또는 리포트 조회|리포트 없음, 분석 실패|
|레포지토리 검색|사용자가 검색 조건 입력|조건 검증 → 내부 Dataset/Search Index 조회 → 결과 반환|목록 표시|검색 결과 없음, 응답 지연|
|레포지토리 상세 조회|사용자가 레포지토리 선택|레포지토리 정보 조회 → 최신 분석 조회 → 커뮤니티 요약 조회 → 카드 표시|상세 화면 표시|숨김 레포지토리, 분석 없음|
|레포지토리 비교|사용자가 비교 요청|최대 2개 레포지토리 선택 → 분석 결과 병합 → 비교 레이아웃 출력|비교 화면 표시|2개 초과, 분석 누락|
|북마크/읽음 처리|로그인 사용자가 관심 레포지토리 저장|인증 확인 → 레포지토리 확인 → bookmark/read_status 저장|관심 목록 반영|비로그인, 중복|
|변경 알림|변경 이벤트 발생|북마크 사용자 조회 → 알림 생성 → 사용자 알림함 노출|알림 표시|이벤트 중복, 알림 생성 실패|
|커뮤니티 참여|로그인 사용자가 글/댓글 작성|인증 확인 → 입력 검증 → 저장 → 목록 갱신|콘텐츠 표시|권한 없음, 부적절 콘텐츠|
|신고 및 수정 요청|사용자가 신고 제출|대상 검증 → 신고 저장 → 관리자 검토 대기|신고 접수|중복 신고, 대상 없음|
|관리자 조치|관리자가 신고 검토|신고 조회 → 숨김/삭제/재분석 요청 → 감사 로그 저장|처리 완료|권한 없음, 이미 처리됨|
|수집·분석·갱신|스케줄 또는 관리자 재실행|배치 구동 (수집 Step -> 요약 Step) → 2차 심화 분석 (비동기) 및 리포트 생성 → DB 저장|Dataset 최신화|Rate Limit, AI 실패, DB 오류|

### 9.2 레포지토리 수집·분석 시퀀스

```mermaid
sequenceDiagram
    participant Scheduler as Scheduler (Cron/Quartz)
    participant Job as RepositoryBatchJob (Spring Batch)
    participant GitHub as GitHub API
    participant DB as Database
    participant LLM as LLM API (GPT-4o mini / GPT-4o)
    participant Queue as Background Queue
    participant Agent as Analysis Agent (2차 분석)
    participant Report as Report Worker (리포트 배치)

    Scheduler->>Job: 1. 배치 구동 (12시간 주기)
    activate Job
    
    Note over Job, GitHub: Step 1: 수집 (Collector Step)
    Job->>GitHub: 레포지토리 후보/metadata/README 요청
    GitHub-->>Job: 수집 데이터 반환
    Job->>DB: 레포지토리 metadata 및 snapshot 저장
    
    Note over Job, LLM: Step 2: 요약 (Summary Step)
    Job->>DB: 수집된 README, shallow file tree 조회
    activate DB
    DB-->>Job: 데이터 반환
    deactivate DB
    Job->>LLM: 1차 요약 생성 요청 (LLM Chain)
    activate LLM
    LLM-->>Job: 요약 데이터 반환
    deactivate LLM
    Job->>DB: repository_summaries 저장 (status=completed)
    
    Job->>Queue: 2. 백그라운드 분석 큐에 snapshot_id 인입
    activate Queue
    Queue-->>Job: 인입 완료
    deactivate Queue
    deactivate Job

    Note over Agent, DB: 2차 심화 분석 루프 (비동기)
    Queue->>Agent: 3. snapshot_id 디큐
    activate Agent
    Agent->>DB: 정적 파일 구조 및 설정 파일 신호 조회
    activate DB
    DB-->>Agent: 데이터 반환
    deactivate DB
    Agent->>LLM: 2차 정밀 분석 및 대조 요청
    activate LLM
    LLM-->>Agent: 분석 결과 반환
    deactivate LLM
    Agent->>DB: repository_analyses 저장 (status=completed)
    deactivate Agent

    Scheduler->>Report: 4. 리포트 생성 구동 (주간/월간)
    activate Report
    Report->>DB: 분석 결과/트렌드 데이터 조회
    activate DB
    DB-->>Report: 데이터 반환
    deactivate DB
    Report->>DB: 리포트 문서(reports_documents) 저장
    deactivate Report
```

### 9.3 사용자 레포지토리 상세 조회 시퀀스

```mermaid
sequenceDiagram
    actor User
    participant UI
    participant API
    participant Repo as Repository Service
    participant Analysis as Analysis Service
    participant Community as Community Service
    participant DB

    User->>UI: 레포지토리 상세 진입
    UI->>API: GET /repositories/{id}
    API->>Repo: 레포지토리 기본 정보 요청
    Repo->>DB: repository 조회
    DB-->>Repo: repository 반환

    API->>Analysis: 최신 분석 결과 요청
    Analysis->>DB: repository_analysis 조회
    DB-->>Analysis: 분석 결과/상태 반환

    API->>Community: 커뮤니티 요약 요청
    Community->>DB: 게시글/댓글/후기 요약 조회
    DB-->>Community: 커뮤니티 요약 반환

    API-->>UI: 레포지토리 카드 응답
    UI-->>User: Claim, 구현 근거, Risk, 팔로우업 가이드 표시
```

### 9.4 북마크 변경 알림 시퀀스

```mermaid
sequenceDiagram
    participant Detector as Change Detection (변화 감지 모듈)
    participant DB
    participant Noti as Notification Service
    actor User
    participant UI

    Detector->>DB: change event 저장
    Detector->>Noti: 변경 알림 생성 요청
    Noti->>DB: 해당 레포지토리 북마크 사용자 조회
    DB-->>Noti: 사용자 목록 반환
    Noti->>DB: notification 생성

    User->>UI: 알림함 조회
    UI->>Noti: GET /notifications
    Noti->>DB: 사용자 알림 조회
    DB-->>Noti: 알림 목록 반환
    Noti-->>UI: 알림 응답
    UI-->>User: 변경 알림 표시
```

### 9.5 신고 및 관리자 처리 시퀀스

```mermaid
sequenceDiagram
    actor User
    participant UI
    participant API
    participant Report as Report Service
    participant Admin as Admin Service
    participant DB
    actor Manager as 관리자

    User->>UI: 신고 또는 분석 오류 제보
    UI->>API: POST /reports
    API->>Report: 신고 저장 요청
    Report->>DB: report 저장
    DB-->>Report: 저장 완료
    API-->>UI: 접수 완료

    Manager->>Admin: 신고 목록 조회
    Admin->>DB: pending reports 조회
    DB-->>Admin: 신고 목록 반환
    Manager->>Admin: 숨김/삭제/재분석 조치
    Admin->>DB: 대상 상태 변경
    Admin->>DB: admin_action_log 저장
    Admin-->>Manager: 처리 결과 반환
```

---

## 10. 보안 설계

### 10.1 보안 기본 원칙

|원칙|설명|
|---|---|
|인증된 사용자만 쓰기 가능|커뮤니티 작성, 북마크, 신고, 알림 조회는 로그인 사용자만 가능|
|역할 기반 권한 분리|비로그인, 로그인 사용자, 관리자 권한을 분리|
|자동 분석과 커뮤니티 신호 분리|사용자 제보가 원본 분석 결과를 자동 덮어쓰지 않도록 분리|
|민감 정보 암호화|OAuth Token, 세션 관련 정보는 안전하게 암호화|
|관리자 행위 추적|숨김, 삭제, 재분석 요청은 감사 로그로 기록 `[추정]`|
|외부 API 호출 통제|GitHub API, AI API 호출량과 실패를 관리|

### 10.2 보안 항목

|보안 항목|설계 내용|적용 위치|확인 필요 여부|
|---|---|---|---|
|인증 방식|GitHub OAuth 기반 로그인, JWT 기반 세션 처리|Auth 모듈|세부 OAuth Scope 확인 필요|
|권한 관리|Role: GUEST, USER, ADMIN `[추정]`|API Layer, Admin 모듈|역할 세부 권한 확인 필요|
|접근 제어|쓰기 기능은 USER 이상, 관리자 기능은 ADMIN만 허용|Community, Interest, Admin API|확인 필요|
|JWT 관리|Access Token(1시간) 및 Refresh Token(14일) 만료 및 재발급 정책 적용(쿠키 저장)|Auth 모듈|반영 완료|
|OAuth Token 보호|AES-256-GCM 양방향 암호화 적용 및 KMS 연동|user_auth_tokens|반영 완료|
|데이터 암호화|전송 구간 HTTPS, 저장 구간 민감 정보 암호화|전체 시스템|인프라 방식 확인 필요|
|개인정보 보호|GitHub ID, login, 프로필 정보 최소 저장|User 모듈|개인정보 처리방침 필요|
|관리자 감사 로그|삭제, 숨김, 재분석, 사용자 제한 조치 기록|AdminActionLog|보관 기간 확인 필요|
|커뮤니티 어뷰징 대응|신고, 숨김/삭제, 반복 어뷰저 제한|Community, Admin|제재 기준 확인 필요|
|AI 분석 신뢰성|실패/근거 부족/불확실 상태 저장 및 표시|Analysis 모듈|표시 정책 확인 필요|
|Rate Limit 보호|GitHub API 호출량 제한, 재시도, 캐싱|Collector|호출 예산 확인 필요|
|입력 검증|게시글, 댓글, 검색어, 신고 내용 검증|API Layer|XSS 방어 방식 확인 필요|
|로그 관리|민감 정보 마스킹 후 로그 저장|운영/보안|로그 포맷 확인 필요|

### 10.3 보안 위협 및 대응 방안

|위협|영향|대응 방안|
|---|---|---|
|JWT 탈취|사용자 계정 도용|HTTPS, 짧은 만료 시간, Refresh 정책, Secure HttpOnly 쿠키 저장|
|OAuth Token 유출|GitHub 계정 정보 접근 위험|암호화 저장, 최소 Scope, 로그 마스킹|
|비인가 관리자 접근|콘텐츠 삭제/숨김 오남용|관리자 Role 검증, 감사 로그, 관리자 계정 관리|
|커뮤니티 스팸/도배|서비스 신뢰도 저하|신고, 숨김, 삭제, 반복 사용자 제한|
|AI 분석 오류|잘못된 기술 판단 유도|불확실성 상태 표시, 오류 제보, 관리자 재분석|
|GitHub API Rate Limit 초과|수집 실패, 데이터 지연|내부 Dataset, 캐싱, 증분 갱신, 재시도|
|XSS/Injection|사용자 피해, 데이터 변조|입력 검증, 출력 escape, Content Security Policy `[추정]`|
|민감 정보 로그 노출|개인정보 유출|로그 마스킹, 접근 권한 제한|
|외부 API 장애|분석/수집 지연|실패 상태 저장, 재시도, 배치 재실행|

---

## 11. 성능 설계

### 11.1 성능 목표

|성능 항목|목표 기준|설계 내용|확인 필요 여부|
|---|---|---|---|
|레포지토리 검색 응답 시간|3초 이내|PostgreSQL GIN 인덱스 및 Redis 캐싱 활용|완료|
|레포지토리 상세 응답 시간|`[확인 필요]`|GitHub API 실시간 호출 없이 DB 조회 기반 제공|확인 필요|
|리포트 조회 응답 시간|`[확인 필요]`|주간/월간 리포트 사전 생성 후 조회|확인 필요|
|동시 접속자 수|`[확인 필요]`|API 서버 수평 확장 가능 구조 `[추정]`|확인 필요|
|처리량|`[확인 필요]`|읽기 API와 배치 작업 분리|확인 필요|
|AI 분석 처리 시간|`[확인 필요]`|비동기 Analysis Agent 처리 및 상태 저장|확인 필요|
|GitHub 수집 처리량|`[확인 필요]`|Rate Limit 기반 호출량 제어|확인 필요|
|UI Depth|핵심 기능 3클릭 이내|메인 → 상세 → 원본/커뮤니티 흐름 구성|확인 필요|
|반응형 성능|PC/모바일 지원|카드형 UI, 비교 화면 모바일 대응 `[추정]`|확인 필요|

### 11.2 캐싱 전략

|대상|캐싱 방식|목적|비고|
|---|---|---|---|
|레포지토리 검색 결과|Redis Query Cache|3초 이내 응답|도구 완료|
|트렌드/팔로우업 목록|사전 계산 결과 저장|메인 화면 응답 개선|랭킹 산식 확인 필요|
|주간/월간 리포트|리포트 문서 저장|조회 시 AI 재생성 방지|반영|
|레포지토리 상세 분석|최신 분석 결과 DB 저장|AI API 실시간 호출 방지|반영|
|GitHub API 응답|내부 Snapshot 저장|Rate Limit 대응|반영|
|알림 목록|DB 조회 + pagination `[추정]`|사용자 알림 조회|확인 필요|

### 11.3 병목 가능 지점

|병목 지점|원인|개선 방안|
|---|---|---|
|GitHub API 호출|Rate Limit, 네트워크 지연|증분 갱신, 큐 기반 수집, 호출량 제한|
|AI 분석|토큰 비용, 모델 응답 지연|신규/변경 레포지토리 우선, 입력 범위 제한, 실패 상태 저장|
|검색 API|데이터 증가, 복합 필터|PostgreSQL GIN 인덱스 도입, pagination|
|레포지토리 비교|여러 레포지토리 분석 결과 동시 조회|분석 결과 사전 저장, 병렬 조회 `[추정]`|
|커뮤니티 목록|게시글/댓글 증가|pagination, 인덱스, 숨김 상태 필터|
|리포트 생성|다수 레포지토리 분석 집계|배치 처리, 사전 생성|
|알림 생성|북마크 사용자 증가|이벤트 기반 비동기 생성 `[추정]`|

---

## 12. 장애 대응 설계

### 12.1 장애 대응 기본 원칙

|원칙|설명|
|---|---|
|사용자 요청과 외부 API 의존 분리|화면 조회 시 GitHub API를 직접 호출하지 않아 외부 장애 영향을 줄인다.|
|실패 상태 저장|AI 분석 실패, 근거 부족, 재분석 필요 상태를 구조화하여 저장한다.|
|재시도와 중단 기준 분리|GitHub API/AI API 장애 시 제한된 재시도 후 실패 상태로 전환한다.|
|관리자 재실행 지원|배치 실패 시 관리자 화면에서 상태 조회 및 재실행 가능하도록 한다.|
|데이터 손실 방지|DB 백업 및 중요 작업 로그 보관 정책을 마련한다.|

### 12.2 장애 상황별 대응

|장애 상황|원인|대응 방식|복구 절차|담당 영역|
|---|---|---|---|---|
|GitHub API Rate Limit 초과|호출량 초과|호출 중단, 재시도 예약, 다음 배치로 이월|Rate Limit 회복 후 재실행|Collector|
|GitHub API 장애|외부 API 오류|실패 로그 저장, 재시도, 기존 Dataset 제공|장애 해소 후 증분 재수집|Collector|
|README 없음|레포지토리 구조상 README 부재|분석 상태 `근거 부족` 저장|추후 README 생성 시 재분석|Summary Step / Analysis Agent|
|AI API 실패|외부 모델 오류, timeout|제한 재시도 후 `분석 실패` 저장|관리자 또는 자동 재분석|Summary Step / Analysis Agent|
|AI 응답 형식 오류|모델 출력 불일치|파싱 실패 상태 저장, 재시도|프롬프트/파서 수정 후 재분석|Summary Step / Analysis Agent|
|DB 장애|DB 연결 실패|API 오류 반환, 배치 중단|백업/복구 절차 수행|Infra/DB|
|검색 인덱스 장애|인덱스 서버 장애 `[추정]`|DB fallback 또는 오류 반환 `[추정]`|인덱스 재생성|Search|
|배치 작업 실패|Worker 오류|job status `FAILED`, error_message 저장|관리자 재실행|Batch|
|알림 생성 실패|이벤트 처리 오류|실패 로그 저장, 재처리 큐 `[추정]`|이벤트 재처리|Notification|
|커뮤니티 어뷰징|스팸/부적절 콘텐츠|신고, 숨김, 삭제, 사용자 제한|관리자 검토|Admin|
|관리자 오조치|잘못된 숨김/삭제|감사 로그 확인, 상태 복구 `[추정]`|복구 정책 필요|Admin|

### 12.3 백업 정책

|대상|백업 방식|주기|보관 기간|확인 필요|
|---|---|---|---|---|
|Database|정기 백업 `[추정]`|`[확인 필요]`|`[확인 필요]`|필요|
|분석 결과|DB 백업에 포함 `[추정]`|`[확인 필요]`|`[확인 필요]`|필요|
|README/File Snapshot|Object Storage 또는 DB 백업 `[추정]`|`[확인 필요]`|`[확인 필요]`|필요|
|로그|중앙 로그 저장 `[추정]`|실시간/일 단위 `[확인 필요]`|`[확인 필요]`|필요|
|설정값|환경 변수/Secret 관리 백업 `[추정]`|변경 시|`[확인 필요]`|필요|

### 12.4 재시도 정책

|대상|재시도 조건|재시도 방식|중단 조건|
|---|---|---|---|
|GitHub API|일시적 5xx, 네트워크 오류|최대 3회 지수 백오프 적용 (초기 2초 대기 후 배수 대기)|Rate Limit 감지 또는 최대 3회 실패 시 작업 이월|
|AI API|timeout, 5xx, 응답 형식 오류|최대 2회 재시도 (1회 실패 시 5초 대기 후 재시도)|입력 토큰 초과, 최대 2회 실패 시 '분석 실패' 상태 기록|
|배치 작업|Worker 오류|관리자 재실행 또는 자동 재시도 `[확인 필요]`|반복 실패|
|알림 생성|DB 일시 오류|이벤트 재처리 `[추정]`|대상 데이터 없음|
|리포트 생성|분석 데이터 부족|재시도 또는 부분 생성 `[추정]`|필수 데이터 부재|

---

## 13. 운영 설계

### 13.1 운영 항목

|운영 항목|설계 내용|도구/방식|비고|
|---|---|---|---|
|배포 방식|`[확인 필요]`|CI/CD `[추정]`|GitHub Actions 등 여부 확인 필요|
|환경 구성|개발/스테이징/운영 환경 분리 `[추정]`|환경 변수 관리|확인 필요|
|설정 관리|GitHub API Key, OAuth Secret, AI API Key 등 Secret 분리|Secret Manager `[확인 필요]`|민감 정보|
|모니터링|API 상태, 배치 상태, DB 상태, 외부 API 실패율 모니터링|`[확인 필요]`|운영자 확인|
|로그 수집|API 로그, 배치 로그, 관리자 로그, 오류 로그 수집|중앙 로그 시스템 `[확인 필요]`|민감 정보 마스킹|
|알림|배치 실패, 외부 API 장애, 오류율 증가 시 운영자 알림|`[확인 필요]`|Slack/Email 등 미정|
|배치 운영|수집, 변화 감지, AI 분석, 리포트 생성 작업 상태 관리|collection_jobs 테이블|관리자 화면 제공|
|장애 대응|실패 상태 저장, 재시도, 관리자 재실행|Admin UI|Runbook 필요|
|관리자 운영|신고 처리, 숨김/삭제, 재분석 요청|Admin UI|감사 로그 필요|
|데이터 갱신|신규 레포지토리 발견과 기존 레포지토리 갱신 분리|Scheduler/Worker|12시간 주기 증분 수집 실행|
|비용 관리|AI 분석 토큰 비용, GitHub API 호출량 관리|작업량 제한 및 Rate Limiter|일일 최대 분석 쿼터 100개 제한 적용|

### 13.2 운영자 확인 항목

|확인 항목|설명|
|---|---|
|API 오류율|사용자 API 오류 증가 여부|
|검색 응답 시간|NF01 3초 이내 준수 여부|
|GitHub API 사용량|Rate Limit 접근 여부|
|AI 분석 실패율|분석 실패/근거 부족/불확실 상태 증가 여부|
|배치 작업 상태|수집, 변화 감지, AI 분석, 리포트 생성 성공 여부|
|신고 대기 건수|커뮤니티 운영 리스크|
|재분석 대기열|관리자 재분석 요청 처리 지연 여부|
|알림 생성 실패|북마크 변경 알림 누락 여부|
|DB 용량|Snapshot, 분석 결과, 커뮤니티 데이터 증가|
|비용 지표|AI API 비용, 인프라 비용 `[확인 필요]`|

### 13.3 배포 및 롤백

|항목|설계 내용|
|---|---|
|배포 단위|Web UI, API Server, Worker 분리 배포 `[추정]`|
|롤백 기준|배포 후 오류율 증가, 핵심 API 장애, 데이터 마이그레이션 실패|
|롤백 방식|이전 버전 재배포 `[확인 필요]`|
|DB Migration|배포 전/후 migration 검증 필요 `[추정]`|
|Feature Flag|AI 분석 기능 또는 랭킹 기능 단계적 활성화 `[추정]`|

---

## 14. 기술 스택

> 문서에 구체적인 언어, 프레임워크, DB, 인프라가 명시되어 있지 않으므로 확정하지 않는다.

|구분|기술|사용 목적|선택 이유|확인 필요 여부|
|---|---|---|---|---|
|Frontend|`[확인 필요]`|사용자 Web UI, 관리자 UI|반응형 웹 필요|필요|
|Backend Language|Java / Kotlin|API 서버 및 도메인 로직|구현팀 표준 스택|완료|
|Backend Framework|Spring Boot|REST API, 인증, 권한 처리|REST API, 인증 및 배치 제공|완료|
|Database|`[확인 필요]`|내부 Explore Dataset, 사용자, 커뮤니티, 분석 결과 저장|관계형/문서형 여부 결정 필요|필요|
|Search Engine|[확인 필요] (DBMS 확정 후 결정. PostgreSQL 채택 시 Full-Text Search GIN 인덱스 검토)|레포지토리 검색 3초 이내 응답 보장|RDBMS 기본 기능을 활용한 텍스트 인덱싱 성능 최적화|GIN 인덱싱 적용|
|Cache|Redis|검색 쿼리 결과 캐싱, 세션 관리 및 Rate Limit 관리|인메모리 캐싱을 통한 API 검색 레이턴시 단축|Redis 도입|
|Queue/Worker|RabbitMQ (또는 DB 기반 큐)|수집, AI 분석, 리포트 생성 비동기 처리|2차 심화 분석 비동기 큐|완료|
|Scheduler|Spring Scheduler / Spring Batch|정기 수집/갱신/리포트 생성|12시간 주기 수집 및 요약 배치 구동|완료|
|GitHub API|GitHub API|레포지토리 metadata, README, file tree 수집|요구사항 명시|일부 필요|
|GitHub OAuth|GitHub OAuth|개발자 소셜 로그인|요구사항 명시|Scope 확인 필요|
|인증 토큰|JWT|세션 처리|요구사항 명시|만료/재발급 정책 필요|
|AI Model/API|GPT-4o mini, GPT-4o, GPT-5.4 mini 하이브리드|README 요약, Claim 추출, 구조 분석, Risk 분석|AI 분석 요구사항|완료|
|Object Storage|`[추정]`|README/File Snapshot 저장|원문 또는 snapshot 저장 시 필요|필요|
|Monitoring|`[확인 필요]`|API/배치/DB 상태 모니터링|24시간 운영 요구|필요|
|Logging|`[확인 필요]`|오류, 감사, 배치 로그 관리|장애 대응 및 보안|필요|
|CI/CD|`[확인 필요]`|자동 빌드/배포|운영 효율|필요|
|Infra|`[확인 필요]`|서비스 운영 환경|배포 방식 미정|필요|

---

## 15. 제약사항 및 전제조건

### 15.1 제약사항

|구분|내용|영향 범위|대응 방안|
|---|---|---|---|
|기술적 제약|GitHub API Rate Limit 준수 필요|수집/갱신|내부 Dataset, 증분 갱신, 호출량 제어|
|기술적 제약|AI 분석 비용 및 토큰 제한|AI 분석|모든 레포지토리 전체 재분석 금지, 신규/변경 레포지토리 우선|
|기술적 제약|MVP는 정적 신호 대조 수준이며 완전한 코드 분석 수준이 아님|분석 결과 신뢰도|구현 근거를 정적 신호로 표시, 불확실성 상태 제공|
|기술적 제약|실제 benchmark 실행 제외|Risk/Eval 분석|정적 신호 기반 Eval/Harness 탐지로 제한|
|업무적 제약|초기 우선 사용자는 개인 개발자|UX/기능 우선순위|빠른 탐색, 카드형 요약 중심|
|업무적 제약|커뮤니티 신호는 자동 분석 결과와 분리|데이터/화면|별도 테이블 및 별도 UI 영역|
|외부 시스템 제약|GitHub API 장애 또는 변경|Collector|실패 상태 저장, 재시도, 기존 Dataset 제공|
|외부 시스템 제약|AI Provider 장애 또는 비용 증가|Summary Step / Analysis Agent|분석 실패 상태 저장, 재분석 대기, 비용 제한|
|운영 환경 제약|배포 인프라 미정|운영/장애 대응|기술 스택 확정 필요|
|운영 환경 제약|배치 주기와 API 예산 (12시간 증분 수집 및 일일 최대 분석 쿼터 100개 제한)|데이터 신선도 / 비용|12시간 주기 증분 수집 및 일일 최대 분석 쿼터 100개 제한을 적용한다.|
|제품 제약|인기 랭킹 기준 (단일 점수 폐지 및 5대 목적별 추천 버킷 개별 단일 지표 정렬 정책)|랭킹/추천|단일 점수를 폐지하고 5대 목적별 추천 버킷 개별 단일 지표 정렬 정책을 적용한다.|
|제품 제약|다국어 지원 범위 (영어 및 한국어 동시 지원(i18n 리소스 및 AI 요약 국문/영문 쌍 보관))|UI/커뮤니티 / 데이터|영어 및 한국어 동시 지원(i18n 리소스 및 AI 요약 국문/영문 쌍 보관)을 적용한다.|
|외부 시스템 제약|AI Model/API|AI 분석 / Summary Step 및 Analysis Agent|GPT-4o mini, GPT-4o, GPT-5.4 mini 하이브리드 모델 선택을 반영한다.|
|제품 제약|레포지토리 비교 기능 MVP 포함 시점|Repository|해결 완료: MVP에 포함하되 우선순위는 낮게 설정하고, 초기 핵심 지표 단순 비교를 지원한다. (낮음)|

### 15.2 전제조건

|구분|내용|영향 범위|대응 방안|
|---|---|---|---|
|전제조건|사용자는 GitHub OAuth로 로그인한다.|Auth/User|OAuth 설정 필요|
|전제조건|사용자 화면은 내부 Explore Dataset을 기준으로 제공한다.|API/성능|GitHub 실시간 호출 지양|
|전제조건|AI 분석 결과는 구조 신호 대조이며 팔로우업 근거 신호이다.|Analysis/UI|화면에 한계와 상태 표시|
|전제조건|비로그인 사용자는 조회 중심, 로그인 사용자는 쓰기 가능하다.|권한|RBAC 적용|
|전제조건|관리자는 커뮤니티 신뢰도와 분석 품질을 관리한다.|Admin|감사 로그 및 운영 정책 필요|
|전제조건|MVP에서는 복잡한 점수 산식을 확정하지 않는다.|Trend/Ranking|신호 분리 표시|

---

## 16. 테스트 고려사항

|테스트 유형|테스트 대상|테스트 목적|주요 시나리오|성공 기준|
|---|---|---|---|---|
|기능 테스트|로그인|GitHub OAuth 및 JWT 발급 검증|OAuth 로그인 성공/실패, JWT 만료|정상 로그인, 실패 메시지|
|기능 테스트|레포지토리 검색|검색/필터 기능 검증|키워드, 언어, 토픽, 기간 검색|조건에 맞는 결과 반환|
|기능 테스트|레포지토리 상세|레포지토리 카드와 분석 결과 표시 검증|분석 완료/실패/근거 부족 상태 조회|상태별 UI 표시|
|기능 테스트|레포지토리 비교|최대 2개 비교 검증|1~2개 비교, 3개 선택 시 오류|비교표 출력, 제한 오류|
|기능 테스트|북마크/읽음|관심 레포지토리 관리 검증|북마크 추가/삭제, 읽음 처리|내 관심 목록 반영|
|기능 테스트|알림|변경 알림 검증|북마크 레포지토리 변경 이벤트 발생|사이트 내 알림 생성|
|기능 테스트|자유게시판|게시글 CRUD 검증|작성, 수정, 삭제, 조회|권한에 맞는 처리|
|기능 테스트|레포지토리 토론방|레포지토리별 커뮤니티 검증|레포지토리 상세에서 댓글/후기 작성|레포지토리에 연결된 글 표시|
|기능 테스트|신고|신고 접수 검증|게시글/댓글/분석 오류 신고|신고 상태 `SUBMITTED`|
|기능 테스트|관리자|숨김/삭제/재분석 검증|신고 처리, 카드 숨김, 재분석 요청|상태 변경 및 로그 저장|
|API 테스트|인증 API|보안 토큰 검증|유효/만료/위조 JWT|200/401/403 구분|
|API 테스트|Repository API|응답 형식 검증|목록, 상세, 비교 API|스키마 일치|
|API 테스트|Community API|권한 검증|비로그인 작성, 타인 글 수정|401/403 처리|
|데이터 정합성 테스트|Repository/Analysis|레포지토리와 분석 결과 연결 검증|레포지토리 삭제/숨김/재분석|참조 무결성 유지|
|데이터 정합성 테스트|Bookmark/Notification|북마크와 알림 연결 검증|변경 이벤트 발생|대상 사용자에게만 알림|
|데이터 정합성 테스트|Report/AdminLog|신고 처리 이력 검증|관리자 조치|신고 상태와 로그 일치|
|권한 테스트|Role 기반 접근|비로그인/사용자/관리자 권한 검증|Admin API 일반 사용자 접근|403 반환|
|성능 테스트|레포지토리 검색|NF01 검증|대량 레포지토리 데이터 검색|3초 이내 응답|
|성능 테스트|메인/리포트 조회|빠른 탐색 검증|트렌드 목록 조회|목표 응답 시간 `[확인 필요]`|
|성능 테스트|배치 처리|수집/분석 처리량 검증|다수 레포지토리 수집/분석|Rate Limit 내 완료|
|장애 복구 테스트|GitHub API 장애|외부 API 장애 대응 검증|API timeout/429/5xx|실패 상태 저장, 재시도|
|장애 복구 테스트|AI API 장애|분석 실패 대응 검증|AI timeout/응답 오류|분석 실패 상태 저장|
|장애 복구 테스트|배치 실패|운영자 재실행 검증|Worker 실패|관리자 화면에서 상태 확인/재실행|
|보안 테스트|입력 검증|XSS/Injection 방어|게시글/댓글 악성 입력|escape 또는 차단|
|보안 테스트|민감 정보|토큰/로그 보호 검증|로그 확인|토큰 미노출|

---

## 17. 변경 이력

|버전|변경일|작성자|변경 내용|
|---|---|---|---|
|v0.1|`[확인 필요]`|`[확인 필요]`|최초 작성|

---

## 18. 확인 필요 사항

|번호|확인 필요 항목|필요한 이유|관련 설계 영역|우선순위|
|---|---|---|---|---|
|1|Frontend 기술 스택|화면 구현 및 배포 방식 결정 필요|기술 스택, 운영|높음|
|2|Backend 언어/프레임워크|API 서버 및 Worker 구현 기준 필요|기술 스택, 아키텍처|높음|
|3|Database 종류|논리 모델의 물리 스키마 확정 필요|데이터 설계|높음|
|4|Search Index 도입 여부|[확인 필요] (DBMS 확정 결과에 따라 적합한 Full-Text 검색 인덱스 적용 예정)|성능, 기술 스택|높음|
|5|Queue/Worker/Scheduler 기술|수집·분석·리포트 비동기 처리 필요|아키텍처, 운영|높음|
|6|GitHub API 방식|REST/GraphQL, 검색 쿼리, topic 목록 확정 필요|인터페이스, 수집|높음|
|7|GitHub OAuth Scope|최소 권한 원칙 적용 필요|보안, 인증|높음|
|8|AI Provider 및 모델|분석 품질, 비용, 토큰 제한 결정 필요|AI 분석, 운영|높음|
|9|AI 분석 프롬프트 및 출력 스키마|안정적인 분석 결과 저장 필요|Analysis Agent (2차 분석)|높음|
|10|분석 상태 기준|완료/근거 부족/불확실/실패/재분석 필요 판단 기준 필요|AI 분석, UI|높음|
|11|구현 근거 신호 기준|README Claim과 구현 근거 구분 품질 확보 필요|AI 분석, 데이터|높음|
|12|Risk 분석 기준|Deprecated, 유지보수 위험 판단 기준 필요|AI 분석|중간|
|13|트렌드 점수 공식|해결 완료: CHAOSS Project Popularity 등을 참고하여 Star, Fork, 최근 업데이트 여부를 조합한 기본 기준 적용|Trend/Ranking|높음|
|14|Follow-up 목록 선정 기준|팔로우업 추천의 투명성 필요|Explore/Trend|높음|
|15|배치 실행 주기|데이터 신선도와 API 비용 균형 필요|운영, 수집|높음|
|16|GitHub API 호출 예산|Rate Limit 대응 및 비용 통제 필요|운영, 성능|높음|
|17|AI 분석 일일 처리량|AI 비용 통제 필요|운영, 성능|높음|
|18|README/File Snapshot 저장 범위|해결 완료: README 및 주요 설정 파일 텍스트만 최소 보관하여 저작권 리스크 차단|데이터|중간|
|19|알림 정책|해결 완료: MVP에서는 새 Release 등록, Star 급증만 적용(Issue/PR은 후속 확장)|Notification|중간|
|20|커뮤니티 제재 기준|신고, 숨김, 삭제, 사용자 제한 기준 필요|커뮤니티, 관리자|높음|
|21|관리자 감사 로그 보관 기간|운영 추적과 개인정보 보관 정책 필요|보안, 운영|중간|
|22|개인정보 처리방침|GitHub 사용자 정보 저장에 필요|보안, 운영|높음|
|23|배포 인프라|서비스 운영 방식 확정 필요|운영, 기술 스택|높음|
|24|모니터링/로그 도구|24시간 안정성 요구 충족 필요|운영|높음|
|25|백업 주기와 보관 기간|장애 복구 가능성 확보 필요|장애 대응|높음|
|26|SLA/SLO 수치|24시간 서비스 안정성 검증 기준 필요|성능, 운영|중간|
|27|반응형 UI 기준|PC/모바일 지원 검증 필요|화면, 테스트|중간|
|28|다국어 지원 범위|커뮤니티 언어 정책과 UI 범위 결정 필요|UI, 커뮤니티|낮음|
|29|레포지토리 비교 기능 MVP 포함 시점|해결 완료: MVP 포함하되 우선순위는 낮게 설정, 초기 핵심 지표 단순 비교 지원|Repository|낮음|
|30|자유게시판과 레포지토리 토론방 댓글 연동|해결 완료: comments 테이블에 post_type 추가로 물리/논리 설계 무결성 확보|데이터|중간|

=== FILE: DB_SCHEMA.md ===
# AgentHub DB 물리 스키마 초안

> 상태: 초안이며 검토 필요  
> 기준 문서: `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `시스템설계서.md`  
> 전제: 기존 시스템설계서에서 DB는 최종 확정되지 않았으므로, 본 문서는 **PostgreSQL 채택 가정 초안**이다.  
> 원칙: 문서에 명시되지 않은 항목은 `[추정]`, 결정이 필요한 항목은 `[확인 필요]`로 표시한다.

---

## 1. 문서 목적

본 문서는 AgentHub의 기존 논리 데이터 모델을 실제 PostgreSQL 기반 물리 스키마 초안으로 구체화하기 위한 문서이다.

AgentHub는 GitHub 기반 AI Agent 관련 오픈소스 레포지토리를 수집하고, 1차 Summary 결과와 2차 Analysis 결과를 분리 저장하며, 사용자 관심 관리 및 커뮤니티 신호를 함께 제공하는 서비스이다. 본 문서는 이 요구사항을 구현하기 위해 필요한 테이블, 컬럼, 제약조건, 인덱스, JSONB 사용 정책, 데이터 보관 정책, 마이그레이션 전략을 정의한다.

본 문서는 최종 DDL이 아니라 MVP 구현을 위한 출발점이며, 실제 구현 전 다음 사항은 추가 검토가 필요하다.

- 최종 DBMS 확정
- JPA/MyBatis 선택
- 원문 파일 저장 위치
- 검색 방식
- 운영 백업 및 보관 정책

---

## 2. 설계 원칙

### 2.1 내부 Explore Dataset 기반 조회

사용자 요청마다 GitHub API를 직접 호출하지 않고, Spring Batch가 수집한 내부 Explore Dataset을 기준으로 목록, 상세, 검색, 리포트를 제공한다.

- `repositories`: 레포지토리 기본 정보
- `repository_snapshots`: 시점별 GitHub 메타데이터
- `repository_summaries`: 1차 요약 결과
- `repository_analyses`: 2차 분석 결과
- `reports_documents`: 주간/월간 리포트

### 2.2 사용자 요청 시 GitHub API 직접 호출 지양

GitHub API는 데이터 수집 및 갱신 파이프라인에서 주로 사용한다. 서비스 조회 API는 DB 조회를 우선한다.

단, 다음은 `[확인 필요]`이다.

- 사용자가 신규 레포지토리 URL을 제보했을 때 즉시 GitHub API를 호출할지 여부
- 관리자가 수동 재분석을 요청했을 때 최신 메타데이터를 즉시 갱신할지 여부

### 2.3 Summary와 Analysis 분리 저장

1차 Summary와 2차 Analysis는 책임과 상태가 다르므로 분리 저장한다.

- `repository_summaries`: README, 메타데이터, shallow file tree 기반의 1차 요약
- `repository_analyses`: 정적 파일/디렉토리 신호 기반의 Claims 대조, Agent 유형 분류, Risk 후보 진단

### 2.4 자동 분석 결과와 커뮤니티 신호 분리

AI 자동 분석 결과는 `repository_summaries`, `repository_analyses`, `analysis_claims`, `evidence_signals`, `risk_signals`에 저장한다.

사용자 반응, 댓글, 신고, 실행 경험 등 커뮤니티 신호는 `bookmarks`, `read_statuses`, `free_posts`, `repository_posts`, `comments`, `reactions`, `reports`에 분리 저장한다.

### 2.5 AI 분석 상태와 한계 저장

AI 결과는 완료 여부만 저장하지 않고, 입력 부족, 근거 부족, 분류 불확실, 실패, 재분석 필요 상태를 명시한다.

- Summary 상태: `completed`, `insufficient_context`, `failed`
- Analysis 상태: `not_requested`, `queued`, `running`, `completed`, `insufficient_evidence`, `uncertain_classification`, `failed`, `reanalysis_needed`
- 한계/주의사항: `summary_limitations`, `analysis_limitations`, `error_message`

### 2.6 soft delete / hidden status 활용

커뮤니티와 운영 데이터는 물리 삭제보다 상태 변경을 우선한다.

- 사용자 탈퇴: `users.status = 'WITHDRAWN'`
- 게시글/댓글 숨김: `status = 'HIDDEN'`
- 게시글/댓글 삭제: `status = 'DELETED'`, 필요 시 본문 비식별화
- 레포지토리 카드 숨김: `repositories.visibility_status = 'HIDDEN'`

### 2.7 다국어 필드는 JSONB 사용 가능

영문/국문 동시 제공 데이터쌍은 다음 형태의 JSONB를 기본 후보로 둔다.

```json
{
  "ko": "한국어 설명",
  "en": "English description"
}
```

대상 예시는 다음과 같다.

- `one_line_summary`
- `readme_summary`
- `project_purpose`
- `follow_up_guide`
- `reports_documents.title`
- `reports_documents.body`
- `notifications.title`
- `notifications.body`

### 2.8 대용량 원문 저장 최소화

README 및 주요 파일 전체 원문을 DB에 무조건 저장하지 않는다.

MVP에서는 다음 수준을 우선한다.

- `repository_files.path`
- `repository_files.file_role`
- `repository_files.content_hash`
- `repository_files.content_excerpt` `[추정]`
- `repository_files.raw_storage_uri` `[확인 필요]`

대용량 원문, 압축 파일, 전체 레포지토리 텍스트는 Object Storage 또는 별도 문서 저장소 사용 여부를 후속 결정한다.

---

## 3. 주요 엔티티 그룹

### 3.1 User/Auth

사용자, GitHub OAuth 인증 정보, 권한, 계정 상태를 관리한다.

- `users`
- `user_auth_tokens`

### 3.2 Repository Dataset

GitHub API 기반으로 수집한 레포지토리 기본 정보, 시점별 스냅샷, 주요 파일 신호를 저장한다.

- `repositories`
- `repository_snapshots`
- `repository_files`
- `change_events`

### 3.3 Summary/Analysis

1차 요약 서비스와 2차 분석 에이전트의 결과를 분리 저장한다.

- `repository_summaries`
- `repository_analyses`
- `analysis_claims`
- `evidence_signals`
- `risk_signals`

### 3.4 Trend/Report

주간/월간 탐색 리포트 및 추천 버킷 기반 표시 데이터를 저장한다.

- `reports_documents`
- `repository_snapshots`
- `change_events`

### 3.5 Interest/Notification

사용자별 관심 레포지토리, 읽음 상태, 사이트 내 알림을 저장한다.

- `bookmarks`
- `read_statuses`
- `notifications`

### 3.6 Community

자유게시판, 레포지토리별 토론방, 댓글, 반응을 저장한다.

- `free_posts`
- `repository_posts`
- `comments`
- `reactions`

### 3.7 Report/Admin

신고, 분석 오류 제보, 관리자 조치 로그를 저장한다.

- `reports`
- `admin_action_logs`

### 3.8 Batch/Operation

수집, 요약, 분석, 리포트 생성, 알림 생성 등 운영 배치 상태를 저장한다.

- `collection_jobs`
- `change_events`

---

## 4. 테이블 목록

| 테이블명 | 그룹 | 설명 | 기존 문서 대비 보완 |
|---|---|---|---|
| users | User/Auth | GitHub OAuth 로그인 사용자 | `last_login_at`, `avatar_url`, `profile_url` 추가 `[추정]` |
| user_auth_tokens | User/Auth | GitHub OAuth 토큰 저장 | JWT는 DB 저장하지 않고 OAuth 토큰 중심으로 설계 |
| repositories | Repository Dataset | GitHub 레포지토리 기본 정보 | 검색/정렬을 위해 star/fork 최신값 일부 중복 저장 `[추정]` |
| repository_snapshots | Repository Dataset | 시점별 메타데이터 스냅샷 | 5대 추천 버킷 정렬을 위해 `commits_30d`, release 정보 추가 `[추정]` |
| repository_files | Repository Dataset | README 및 주요 파일 신호 | 원문 저장 최소화 원칙에 따라 excerpt/hash/storage URI 분리 |
| repository_summaries | Summary/Analysis | 1차 요약 결과 | 다국어 텍스트 JSONB, prompt/model 버전 추가 `[추정]` |
| repository_analyses | Summary/Analysis | 2차 분석 결과 | Analysis 상태/한계/모델 버전 추적 추가 |
| analysis_claims | Summary/Analysis | README Claim 추출 결과 | Claim별 evidence 상태 추가 `[추정]` |
| evidence_signals | Summary/Analysis | 구현 근거 신호 | claim 연결용 `claim_id` nullable 추가 `[추정]` |
| risk_signals | Summary/Analysis | Risk 후보 신호 | severity/check constraint 적용 |
| reports_documents | Trend/Report | 주간/월간 탐색 리포트 | 제목/본문 다국어 JSONB 적용 |
| bookmarks | Interest/Notification | 사용자 북마크 | `(user_id, repository_id)` unique 적용 |
| read_statuses | Interest/Notification | 레포지토리 읽음 상태 | `(user_id, repository_id)` unique 적용 |
| notifications | Interest/Notification | 사이트 내 알림 | MVP 알림 타입을 release/star 중심으로 제한 |
| free_posts | Community | 자유게시판 게시글 | soft delete/hidden status 컬럼 반영 |
| repository_posts | Community | 레포지토리별 토론 게시글 | `repository_id, created_at` 인덱스 필요 |
| comments | Community | 댓글 | 다형성 대상 구조이므로 `post_type`, `post_id` 사용 |
| reactions | Community | 반응 | 다형성 대상 구조와 중복 방지 unique 적용 |
| reports | Report/Admin | 신고/제보/분석 오류 제보 | 신고 대상 다형성 구조 적용 |
| admin_action_logs | Report/Admin | 관리자 조치 로그 | 감사 로그 목적의 append-only 성격 |
| collection_jobs | Batch/Operation | 배치 작업 상태 | Spring Batch Job 상태 조회용 |
| change_events | Batch/Operation | 레포지토리 변경 이벤트 | 알림/재분석 트리거용 |

---

## 5. 테이블별 물리 컬럼 정의

### 5.1 users

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| user_id | uuid | N | gen_random_uuid() | 사용자 PK |  |
| github_user_id | bigint | N |  | GitHub 사용자 ID | unique |
| github_login | varchar(100) | N |  | GitHub login | unique |
| display_name | varchar(100) | Y |  | 표시 이름 |  |
| avatar_url | text | Y |  | GitHub avatar URL | `[추정]` |
| profile_url | text | Y |  | GitHub profile URL | `[추정]` |
| role | varchar(20) | N | 'USER' | 사용자 역할 | check |
| status | varchar(20) | N | 'ACTIVE' | 사용자 상태 | check |
| last_login_at | timestamptz | Y |  | 마지막 로그인 시각 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 | application update |

### 5.2 user_auth_tokens

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| token_id | uuid | N | gen_random_uuid() | 토큰 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| provider | varchar(30) | N | 'GITHUB' | 인증 제공자 | check |
| token_type | varchar(30) | N |  | 토큰 유형 | access/refresh |
| encrypted_token | text | N |  | 암호화 토큰 | OAuth 토큰 저장 |
| scopes | text | Y |  | OAuth scope |  |
| expires_at | timestamptz | Y |  | 만료 시각 |  |
| revoked_at | timestamptz | Y |  | 폐기 시각 | 탈퇴/연동 해제 시 설정 |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.3 repositories

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| repository_id | uuid | N | gen_random_uuid() | 레포지토리 PK |  |
| github_repo_id | bigint | N |  | GitHub repository ID | unique |
| full_name | varchar(255) | N |  | owner/repo | unique |
| owner_name | varchar(120) | N |  | GitHub owner |  |
| repo_name | varchar(120) | N |  | GitHub repo name |  |
| github_url | text | N |  | GitHub URL |  |
| description | text | Y |  | GitHub description |  |
| primary_language | varchar(80) | Y |  | 주 언어 | index |
| topics | jsonb | N | '[]'::jsonb | GitHub topics | GIN index |
| license_name | varchar(120) | Y |  | 라이선스명 | `[추정]` |
| homepage_url | text | Y |  | 홈페이지 URL | `[추정]` |
| default_branch | varchar(120) | Y |  | 기본 브랜치 | `[추정]` |
| is_archived | boolean | N | false | archived 여부 |  |
| is_fork | boolean | N | false | fork 여부 |  |
| visibility_status | varchar(20) | N | 'VISIBLE' | 서비스 노출 상태 | check |
| stars_total | integer | N | 0 | 최신 star 수 캐시 | 목록 정렬용 `[추정]` |
| forks_total | integer | N | 0 | 최신 fork 수 캐시 | `[추정]` |
| stars_7d | integer | N | 0 | 최근 7일 star 증가량 캐시 | `[추정]` |
| open_issues_count | integer | N | 0 | 최신 open issue 수 캐시 | `[추정]` |
| watchers_count | integer | N | 0 | 최신 watcher 수 캐시 | `[추정]` |
| run_reports_count | integer | N | 0 | 실행 보고 횟수 캐시 | `[추정]` |
| pushed_at | timestamptz | Y |  | GitHub pushed_at |  |
| github_created_at | timestamptz | Y |  | GitHub 생성 시각 |  |
| github_updated_at | timestamptz | Y |  | GitHub updated_at | stale 판단 |
| first_seen_at | timestamptz | N | now() | 서비스 최초 수집 시각 |  |
| last_collected_at | timestamptz | Y |  | 마지막 수집 시각 |  |
| hidden_at | timestamptz | Y |  | 숨김 처리 시각 |  |
| hidden_reason | text | Y |  | 숨김 사유 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.4 repository_snapshots

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| snapshot_id | uuid | N | gen_random_uuid() | 스냅샷 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| collection_job_id | uuid | Y |  | 수집 작업 FK | collection_jobs |
| stars | integer | N | 0 | star 수 |  |
| forks | integer | N | 0 | fork 수 |  |
| open_issues | integer | N | 0 | open issue 수 |  |
| watchers | integer | N | 0 | watcher 수 |  |
| commits_30d | integer | Y |  | 최근 30일 commit 수 | `[추정]` |
| releases_count | integer | Y |  | release 수 | `[추정]` |
| latest_release_tag | varchar(255) | Y |  | 최신 release tag | `[추정]` |
| latest_release_published_at | timestamptz | Y |  | 최신 release 시각 | F12 알림 후보 |
| pushed_at | timestamptz | Y |  | GitHub pushed_at |  |
| github_updated_at | timestamptz | Y |  | GitHub updated_at |  |
| captured_at | timestamptz | N | now() | 수집 시각 | index |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.5 repository_files

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| file_id | uuid | N | gen_random_uuid() | 파일 신호 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | Y |  | 스냅샷 FK | repository_snapshots |
| path | text | N |  | 파일 경로 |  |
| file_role | varchar(30) | N | 'OTHER' | README/CONFIG/SKILL 등 역할 | check |
| file_type | varchar(80) | Y |  | 확장자 또는 유형 |  |
| content_hash | varchar(128) | Y |  | 파일 내용 hash | 원문 중복 방지 |
| byte_size | integer | Y |  | 파일 크기 |  |
| content_excerpt | text | Y |  | 분석용 짧은 발췌 | 대용량 원문 저장 지양 |
| raw_storage_uri | text | Y |  | 원문 외부 저장 위치 | `[확인 필요]` |
| collected_at | timestamptz | N | now() | 수집 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.6 repository_summaries

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| summary_id | uuid | N | gen_random_uuid() | 요약 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | N |  | 스냅샷 FK | repository_snapshots |
| status | varchar(40) | N |  | 요약 상태 | check |
| one_line_summary | jsonb | Y |  | 한 줄 요약 | 다국어 JSONB |
| readme_summary | jsonb | Y |  | README 요약 | 다국어 JSONB |
| project_purpose | jsonb | Y |  | 프로젝트 목적 | 다국어 JSONB |
| target_users | jsonb | N | '[]'::jsonb | 대상 사용자 | JSONB |
| possible_agent_relevance | jsonb | Y |  | AgentHub 연관성 힌트 | level/reason |
| followup_hints | jsonb | Y |  | 후속 탐색 힌트 | files/directories/questions |
| summary_limitations | jsonb | Y |  | 요약 한계 |  |
| model_name | varchar(120) | Y |  | 사용 모델 | `[추정]` |
| prompt_version | varchar(80) | Y |  | 프롬프트 버전 | `[추정]` |
| generated_at | timestamptz | Y |  | 요약 생성 시각 |  |
| error_message | text | Y |  | 실패 사유 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.7 repository_analyses

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| analysis_id | uuid | N | gen_random_uuid() | 분석 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | N |  | 스냅샷 FK | repository_snapshots |
| status | varchar(40) | N | 'not_requested' | 분석 상태 | check |
| agent_type | varchar(30) | N | 'Unknown' | 대표 Agent 유형 | check |
| classification_confidence | numeric(4,3) | Y |  | 분류 신뢰도 | 0~1 |
| tech_stack_summary | jsonb | Y |  | 기술 스택 요약 | JSONB |
| follow_up_guide | jsonb | Y |  | 팔로우업 가이드 | 다국어 JSONB |
| analysis_limitations | jsonb | Y |  | 분석 한계 | `[추정]` |
| model_name | varchar(120) | Y |  | 사용 모델 | `[추정]` |
| prompt_version | varchar(80) | Y |  | 프롬프트 버전 | `[추정]` |
| analysis_started_at | timestamptz | Y |  | 분석 시작 시각 |  |
| analysis_completed_at | timestamptz | Y |  | 분석 완료 시각 |  |
| error_message | text | Y |  | 실패 사유 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.8 analysis_claims

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| claim_id | uuid | N | gen_random_uuid() | Claim PK |  |
| analysis_id | uuid | N |  | 분석 FK | repository_analyses |
| claim_text | text | N |  | README Claim 원문 또는 요약 |  |
| claim_source_path | text | Y |  | Claim 출처 파일 | `[추정]` |
| evidence_status | varchar(30) | N | 'unknown' | 근거 대조 상태 | check |
| confidence | numeric(4,3) | Y |  | 신뢰도 | 0~1 |
| position | integer | Y |  | 표시 순서 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.9 evidence_signals

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| evidence_id | uuid | N | gen_random_uuid() | Evidence PK |  |
| analysis_id | uuid | N |  | 분석 FK | repository_analyses |
| claim_id | uuid | Y |  | Claim FK | analysis_claims |
| signal_type | varchar(80) | N |  | 신호 유형 | MCP/SKILL/EVAL 등 `[추정]` |
| path | text | Y |  | 근거 파일 경로 |  |
| summary | jsonb | Y |  | 근거 요약 | 다국어 가능 |
| confidence | numeric(4,3) | Y |  | 신뢰도 | 0~1 |
| metadata | jsonb | Y |  | 추가 정적 신호 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.10 risk_signals

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| risk_id | uuid | N | gen_random_uuid() | Risk PK |  |
| analysis_id | uuid | N |  | 분석 FK | repository_analyses |
| risk_type | varchar(80) | N |  | Risk 유형 | deprecated/maintenance 등 |
| summary | jsonb | Y |  | Risk 요약 | 다국어 가능 |
| severity | varchar(20) | N | 'Suggestion' | 심각도 | check |
| evidence_path | text | Y |  | 근거 파일 경로 | `[추정]` |
| confidence | numeric(4,3) | Y |  | 신뢰도 | 0~1 |
| metadata | jsonb | Y |  | 추가 정보 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.11 reports_documents

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| report_doc_id | uuid | N | gen_random_uuid() | 리포트 PK |  |
| period_type | varchar(20) | N |  | 주간/월간 | check |
| period_start | date | N |  | 기간 시작일 |  |
| period_end | date | N |  | 기간 종료일 |  |
| title | jsonb | N |  | 리포트 제목 | 다국어 JSONB |
| body | jsonb | N |  | 리포트 본문 | 다국어 JSONB |
| status | varchar(20) | N | 'DRAFT' | 리포트 상태 | check |
| generated_at | timestamptz | Y |  | 자동 생성 시각 |  |
| published_at | timestamptz | Y |  | 발행 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.12 bookmarks

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| bookmark_id | uuid | N | gen_random_uuid() | 북마크 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| created_at | timestamptz | N | now() | 생성 시각 | unique(user_id, repository_id) |

### 5.13 read_statuses

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| read_status_id | uuid | N | gen_random_uuid() | 읽음 상태 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| status | varchar(20) | N | 'READ' | 읽음 상태 | check |
| read_at | timestamptz | Y |  | 읽은 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 | unique(user_id, repository_id) |

### 5.14 notifications

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| notification_id | uuid | N | gen_random_uuid() | 알림 PK |  |
| user_id | uuid | N |  | 수신 사용자 FK | users |
| repository_id | uuid | Y |  | 관련 레포지토리 FK | repositories |
| type | varchar(40) | N |  | 알림 유형 | check |
| title | jsonb | N |  | 알림 제목 | 다국어 JSONB |
| body | jsonb | Y |  | 알림 본문 | 다국어 JSONB |
| target_url | text | Y |  | 이동 URL | `[추정]` |
| is_read | boolean | N | false | 읽음 여부 |  |
| read_at | timestamptz | Y |  | 읽은 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |

### 5.15 free_posts

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| post_id | uuid | N | gen_random_uuid() | 자유게시글 PK |  |
| user_id | uuid | Y |  | 작성자 FK | 탈퇴 후 null 가능 |
| title | varchar(300) | N |  | 제목 |  |
| body | text | N |  | 본문 |  |
| status | varchar(20) | N | 'PUBLISHED' | 게시글 상태 | check |
| view_count | integer | N | 0 | 조회수 | `[추정]` |
| hidden_at | timestamptz | Y |  | 숨김 시각 |  |
| deleted_at | timestamptz | Y |  | 삭제 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.16 repository_posts

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| post_id | uuid | N | gen_random_uuid() | 레포 토론글 PK |  |
| user_id | uuid | Y |  | 작성자 FK | 탈퇴 후 null 가능 |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| title | varchar(300) | N |  | 제목 |  |
| body | text | N |  | 본문 |  |
| status | varchar(20) | N | 'PUBLISHED' | 게시글 상태 | check |
| view_count | integer | N | 0 | 조회수 | `[추정]` |
| hidden_at | timestamptz | Y |  | 숨김 시각 |  |
| deleted_at | timestamptz | Y |  | 삭제 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.17 comments

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| comment_id | uuid | N | gen_random_uuid() | 댓글 PK |  |
| user_id | uuid | Y |  | 작성자 FK | 탈퇴 후 null 가능 |
| post_type | varchar(20) | N |  | 게시글 유형 | FREE/REPOSITORY |
| post_id | uuid | N |  | 게시글 ID | 다형성 참조 |
| parent_comment_id | uuid | Y |  | 부모 댓글 | 대댓글 `[추정]` |
| body | text | N |  | 댓글 본문 |  |
| status | varchar(20) | N | 'PUBLISHED' | 댓글 상태 | check |
| hidden_at | timestamptz | Y |  | 숨김 시각 |  |
| deleted_at | timestamptz | Y |  | 삭제 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.18 reactions

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| reaction_id | uuid | N | gen_random_uuid() | 반응 PK |  |
| user_id | uuid | N |  | 사용자 FK | users |
| target_type | varchar(30) | N |  | 대상 유형 | check |
| target_id | uuid | N |  | 대상 ID | 다형성 참조 |
| reaction_type | varchar(30) | N |  | 반응 유형 | check |
| created_at | timestamptz | N | now() | 생성 시각 | unique(user_id, target_type, target_id, reaction_type) |

### 5.19 reports

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| report_id | uuid | N | gen_random_uuid() | 신고/제보 PK |  |
| reporter_id | uuid | Y |  | 신고자 FK | 탈퇴 후 null 가능 |
| target_type | varchar(40) | N |  | 대상 유형 | check |
| target_id | uuid | Y |  | 대상 ID | 레포 제보 등은 null 가능 `[추정]` |
| reason_type | varchar(40) | N |  | 사유 유형 | check |
| description | text | Y |  | 상세 내용 |  |
| status | varchar(20) | N | 'PENDING' | 처리 상태 | check |
| handled_by | uuid | Y |  | 처리 관리자 FK | users |
| handled_at | timestamptz | Y |  | 처리 시각 |  |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.20 admin_action_logs

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| log_id | uuid | N | gen_random_uuid() | 로그 PK |  |
| admin_id | uuid | Y |  | 관리자 FK | users |
| report_id | uuid | Y |  | 관련 신고 FK | reports |
| action_type | varchar(40) | N |  | 조치 유형 | check |
| target_type | varchar(40) | N |  | 조치 대상 유형 |  |
| target_id | uuid | Y |  | 조치 대상 ID |  |
| reason | text | Y |  | 조치 사유 |  |
| metadata | jsonb | Y |  | 추가 정보 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 | append-only |

### 5.21 collection_jobs

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| job_id | uuid | N | gen_random_uuid() | 배치 작업 PK |  |
| job_type | varchar(50) | N |  | 작업 유형 | check |
| status | varchar(30) | N | 'QUEUED' | 작업 상태 | check |
| trigger_type | varchar(30) | N | 'SCHEDULED' | 실행 트리거 | scheduled/manual/retry |
| started_at | timestamptz | Y |  | 시작 시각 |  |
| ended_at | timestamptz | Y |  | 종료 시각 |  |
| total_count | integer | N | 0 | 전체 처리 수 | `[추정]` |
| success_count | integer | N | 0 | 성공 수 | `[추정]` |
| failed_count | integer | N | 0 | 실패 수 | `[추정]` |
| error_message | text | Y |  | 실패 메시지 |  |
| metadata | jsonb | Y |  | 추가 실행 정보 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |
| updated_at | timestamptz | N | now() | 수정 시각 |  |

### 5.22 change_events

| 컬럼명 | 타입 | Null | 기본값 | 설명 | 비고 |
|---|---|---|---|---|---|
| event_id | uuid | N | gen_random_uuid() | 변경 이벤트 PK |  |
| repository_id | uuid | N |  | 레포지토리 FK | repositories |
| snapshot_id | uuid | Y |  | 관련 스냅샷 FK | repository_snapshots |
| collection_job_id | uuid | Y |  | 생성 배치 FK | collection_jobs |
| event_type | varchar(50) | N |  | 이벤트 유형 | check |
| before_value | jsonb | Y |  | 변경 전 값 |  |
| after_value | jsonb | Y |  | 변경 후 값 |  |
| detected_at | timestamptz | N | now() | 감지 시각 |  |
| processed_at | timestamptz | Y |  | 알림/재분석 처리 시각 | `[추정]` |
| created_at | timestamptz | N | now() | 생성 시각 |  |

---

## 6. Enum / Check Constraint 정책

### 6.1 권장 방식

MVP에서는 **PostgreSQL enum 타입보다 check constraint를 우선 권장**한다.

이유는 다음과 같다.

1. MVP 단계에서 상태값이 자주 바뀔 가능성이 높다.
2. PostgreSQL enum은 값 추가는 가능하지만 삭제/이름 변경이 번거롭다.
3. check constraint는 Flyway migration으로 변경 이력을 관리하기 쉽다.
4. Java/Spring 애플리케이션 enum과 DB check constraint를 함께 두면 도메인 규칙을 이중 방어할 수 있다.

단, 운영 안정화 이후 상태값 변경 가능성이 낮은 항목은 PostgreSQL enum 전환을 검토할 수 있다.

### 6.2 상태값 후보

| 구분 | 값 | 적용 테이블/컬럼 |
|---|---|---|
| user_role | GUEST, USER, ADMIN | users.role |
| user_status | ACTIVE, WITHDRAWN, SUSPENDED | users.status |
| auth_provider | GITHUB | user_auth_tokens.provider |
| token_type | ACCESS, REFRESH | user_auth_tokens.token_type |
| repository_visibility_status | VISIBLE, HIDDEN, EXCLUDED | repositories.visibility_status |
| summary_status | completed, insufficient_context, failed | repository_summaries.status |
| analysis_status | not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed | repository_analyses.status |
| agent_type | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | repository_analyses.agent_type |
| evidence_status | supported, partially_supported, unsupported, unknown | analysis_claims.evidence_status |
| risk_severity | Critical, Major, Minor, Suggestion | risk_signals.severity |
| report_document_status | DRAFT, PUBLISHED, ARCHIVED, HIDDEN | reports_documents.status |
| period_type | WEEKLY, MONTHLY | reports_documents.period_type |
| post_status | PUBLISHED, HIDDEN, DELETED | free_posts.status, repository_posts.status, comments.status |
| post_type | FREE, REPOSITORY | comments.post_type |
| notification_type | RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM | notifications.type |
| reaction_target_type | FREE_POST, REPOSITORY_POST, COMMENT | reactions.target_type |
| reaction_type | LIKE, HELPFUL, TRIED, INSIGHTFUL | reactions.reaction_type |
| report_target_type | FREE_POST, REPOSITORY_POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | reports.target_type |
| report_status | PENDING, REVIEWING, RESOLVED, REJECTED | reports.status |
| job_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | collection_jobs.status |
| job_type | COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS | collection_jobs.job_type |
| change_event_type | NEW_REPOSITORY, RELEASE_CREATED, STAR_SPIKE, METADATA_CHANGED, PUSHED, REANALYSIS_NEEDED | change_events.event_type |

---

## 7. Index 설계

| 인덱스명 | 테이블 | 컬럼 | 목적 | 비고 |
|---|---|---|---|---|
| uq_repositories_github_repo_id | repositories | github_repo_id | GitHub repo ID unique 조회 | unique |
| uq_repositories_full_name | repositories | full_name | full_name unique 조회 | unique |
| idx_repositories_language_visible | repositories | primary_language, visibility_status | 언어 필터 + 노출 상태 |  |
| idx_repositories_topics_gin | repositories | topics | topic 필터 | GIN |
| idx_repositories_search_trgm | repositories | full_name, description | 레포지토리 검색 | pg_trgm `[추정]` |
| idx_repositories_first_seen | repositories | first_seen_at DESC | 새로 발견된 레포지토리 |  |
| idx_repositories_stars | repositories | stars_total DESC | 검증된 인기 |  |
| idx_repositories_pushed | repositories | pushed_at DESC | 활발한 개발 |  |
| idx_snapshots_repo_captured | repository_snapshots | repository_id, captured_at DESC | 최신 snapshot 조회 |  |
| idx_snapshots_stars_captured | repository_snapshots | captured_at DESC, stars DESC | 트렌드 후보 정렬 | `[추정]` |
| idx_summaries_repo_generated | repository_summaries | repository_id, generated_at DESC | 최신 summary 조회 |  |
| idx_summaries_completed | repository_summaries | repository_id, generated_at DESC | completed summary 우선 조회 | partial index |
| idx_analyses_repo_completed | repository_analyses | repository_id, analysis_completed_at DESC | 최신 analysis 조회 |  |
| idx_analyses_status | repository_analyses | status, created_at | 분석 큐/상태 조회 |  |
| idx_claims_analysis | analysis_claims | analysis_id, position | 분석 Claim 표시 |  |
| idx_evidence_analysis | evidence_signals | analysis_id | Evidence 조회 |  |
| idx_risk_analysis | risk_signals | analysis_id, severity | Risk 조회 |  |
| idx_reports_documents_period | reports_documents | period_type, period_start DESC | 주간/월간 리포트 조회 |  |
| idx_bookmarks_user_created | bookmarks | user_id, created_at DESC | 북마크 목록 조회 |  |
| idx_read_statuses_user | read_statuses | user_id, updated_at DESC | 읽음 상태 목록 조회 |  |
| idx_notifications_user_created | notifications | user_id, created_at DESC | 알림 목록 조회 |  |
| idx_notifications_user_unread | notifications | user_id, created_at DESC | 미확인 알림 조회 | partial index |
| idx_free_posts_status_created | free_posts | status, created_at DESC | 자유게시판 목록 조회 |  |
| idx_repository_posts_repo_created | repository_posts | repository_id, status, created_at DESC | 레포지토리 토론 조회 |  |
| idx_comments_post | comments | post_type, post_id, created_at | 댓글 목록 조회 |  |
| idx_reactions_target | reactions | target_type, target_id | 반응 집계 |  |
| idx_reports_status_created | reports | status, created_at DESC | 신고 대기 목록 조회 |  |
| idx_admin_logs_target | admin_action_logs | target_type, target_id, created_at DESC | 관리자 조치 이력 조회 |  |
| idx_collection_jobs_status | collection_jobs | status, started_at DESC | 배치 작업 상태 조회 |  |
| idx_change_events_repo_detected | change_events | repository_id, detected_at DESC | 레포지토리 변경 이력 |  |
| idx_change_events_unprocessed | change_events | event_type, detected_at | 미처리 이벤트 조회 | partial index |

---

## 8. Unique 제약

| 제약명 | 테이블 | 컬럼 | 목적 |
|---|---|---|---|
| uq_users_github_user_id | users | github_user_id | GitHub 사용자 중복 가입 방지 |
| uq_users_github_login | users | github_login | 로그인 식별자 중복 방지 |
| uq_repositories_github_repo_id | repositories | github_repo_id | GitHub repo ID 중복 방지 |
| uq_repositories_full_name | repositories | full_name | owner/repo 중복 방지 |
| uq_bookmarks_user_repository | bookmarks | user_id, repository_id | 동일 레포 중복 북마크 방지 |
| uq_read_statuses_user_repository | read_statuses | user_id, repository_id | 사용자별 레포 읽음 상태 단일화 |
| uq_reactions_user_target_type_id_type | reactions | user_id, target_type, target_id, reaction_type | 동일 대상 동일 반응 중복 방지 |
| uq_repository_summaries_repo_snapshot | repository_summaries | repository_id, snapshot_id | 스냅샷별 요약 1개 원칙 |
| uq_repository_analyses_repo_snapshot | repository_analyses | repository_id, snapshot_id | 스냅샷별 분석 1개 원칙 |
| uq_reports_documents_period | reports_documents | period_type, period_start, period_end | 같은 기간 리포트 중복 방지 |

---

## 9. JSONB 필드 정책

| 필드 | 테이블 | JSONB 사용 여부 | 이유 | 예시 |
|---|---|---|---|---|
| topics | repositories | 사용 | GitHub topics 배열 필터링 | `["agent", "mcp"]` |
| target_users | repository_summaries | 사용 | 배열 구조가 자연스러움 | `["AI developers"]` |
| possible_agent_relevance | repository_summaries | 사용 | level/reason 구조 | `{ "level": "high", "reason": "..." }` |
| followup_hints | repository_summaries | 사용 | files/directories/questions 구조 | `{ "files": [], "questions": [] }` |
| summary_limitations | repository_summaries | 사용 | 한계 사유를 구조화 | `{ "input_missing": ["README"] }` |
| tech_stack_summary | repository_analyses | 사용 | framework/db/queue 등 가변 구조 | `{ "frameworks": ["LangGraph"] }` |
| follow_up_guide | repository_analyses | 사용 | 다국어 및 단계형 가이드 | `{ "ko": "...", "en": "..." }` |
| analysis_limitations | repository_analyses | 사용 | 근거 부족/불확실성 기록 | `{ "insufficient_files": true }` |
| 다국어 텍스트 | summaries/reports/notifications | 사용 | `{ "ko": "...", "en": "..." }` 동시 제공 | `{ "ko": "요약", "en": "Summary" }` |
| before_value/after_value | change_events | 사용 | 변경 전후 값을 유연하게 저장 | `{ "stars": 100 }` |
| metadata | 여러 테이블 | 제한적 사용 | 운영 보조 정보 저장 | 스키마 고정 전 임시 확장 |

JSONB 사용 시 주의사항은 다음과 같다.

- 검색/정렬 핵심 필드는 JSONB 내부에만 두지 않는다.
- `primary_language`, `stars_total`, `pushed_at`, `status`처럼 자주 조회되는 필드는 일반 컬럼으로 분리한다.
- JSONB 필드는 응답 구조 유연성이 필요한 결과 데이터와 다국어 텍스트에 우선 적용한다.

---

## 10. 데이터 보관 및 삭제 정책

### 10.1 사용자 탈퇴

- `users.status = 'WITHDRAWN'`으로 변경한다.
- `display_name`, `avatar_url`, `profile_url` 등 식별성 표시 정보는 비식별화한다. `[추정]`
- 작성한 게시글/댓글은 서비스 정책에 따라 유지하되 작성자 참조를 null 처리하거나 비식별 표시한다. `[확인 필요]`

### 10.2 OAuth Token 삭제

- 탈퇴 또는 GitHub 연동 해제 시 `user_auth_tokens.revoked_at`을 설정한다.
- 보안 요구가 강하면 `encrypted_token` 값을 즉시 null 또는 폐기 문자열로 대체한다. `[확인 필요]`
- JWT 세션 토큰은 DB에 저장하지 않는 방향을 기본 후보로 둔다.

### 10.3 커뮤니티 콘텐츠 비식별화

- 게시글/댓글은 `status = 'DELETED'`로 soft delete한다.
- 본문은 `deleted_by_user` 또는 `deleted_by_admin` 같은 대체 문구로 치환할 수 있다. `[확인 필요]`
- 신고/관리자 감사 로그는 운영상 보관하되 개인정보 노출을 최소화한다.

### 10.4 Repository Metadata 보관

- GitHub 공개 레포지토리 메타데이터는 서비스 탐색 데이터셋으로 보관한다.
- 삭제/비공개 전환/부적합 판정 레포지토리는 `visibility_status = 'EXCLUDED'` 또는 `HIDDEN`으로 관리한다.

### 10.5 README/File Snapshot 최소 보관

- 전체 원문 저장은 최소화한다.
- 파일 경로, 역할, hash, 짧은 excerpt를 우선 저장한다.
- 대용량 원문은 Object Storage 사용 여부를 별도 결정한다. `[확인 필요]`

### 10.6 분석 결과 이력 보관

- `repository_summaries(repository_id, snapshot_id)`와 `repository_analyses(repository_id, snapshot_id)`를 유지하여 스냅샷 기준 분석 이력을 보관한다.
- 최신 상세 화면은 최신 completed 결과를 우선 표시하되, GitHub `updated_at`이 분석 완료 이후라면 `reanalysis_needed` 경고를 표시한다.

### 10.7 Batch log 보관 기간

- `collection_jobs`, `change_events` 보관 기간은 `[확인 필요]`이다.
- MVP 후보: 최근 90일 상세 보관, 이후 월 단위 집계 또는 archive. `[추정]`

---

## 11. Migration 전략

### 11.1 후보

| 도구 | 장점 | 단점 |
|---|---|---|
| Flyway | 단순함, SQL 기반, Spring Boot 연동 쉬움, MVP에 적합 | 복잡한 diff/rollback 자동화는 제한적 |
| Liquibase | 변경 추적 기능 강함, XML/YAML/JSON/SQL 지원, rollback 관리 유리 | 초기 설정과 문법 부담이 큼 |

### 11.2 MVP 권장안

MVP에서는 **Flyway**를 권장한다.

이유는 다음과 같다.

1. 현재 산출물은 PostgreSQL DDL 초안 중심이다.
2. 복잡한 DB 형상 관리보다 빠른 구현 가능성이 중요하다.
3. Spring Boot에서 `db/migration/V1__init_schema.sql` 형태로 적용하기 쉽다.
4. check constraint, index, extension 추가를 SQL로 명확하게 관리할 수 있다.

단, 운영 이후 다수 환경에서 rollback 및 변경 영향 분석이 중요해지면 Liquibase 전환 또는 병행 검토가 가능하다. `[확인 필요]`

---

## 12. 후속 확인 필요 사항

1. 최종 DB 확정
   - PostgreSQL을 최종 채택할지 결정 필요
2. JPA/MyBatis 선택
   - 단순 CRUD 중심이면 JPA, 복잡한 검색/집계 쿼리 중심이면 MyBatis 또는 혼합 전략 검토
3. 원문 파일 저장 위치
   - DB 저장, Object Storage 저장, 저장하지 않고 hash/excerpt만 저장 중 결정 필요
4. Object Storage 사용 여부
   - README, repomix/gitingest 결과, 분석 입력 원문 저장 시 필요 가능
5. 검색 인덱스 방식
   - PostgreSQL GIN/pg_trgm으로 MVP 처리할지, OpenSearch/Meilisearch 등을 도입할지 결정 필요
6. backup/retention 정책
   - 사용자 데이터, 커뮤니티 데이터, 배치 로그, 분석 이력별 보관 기간 결정 필요
7. OAuth 토큰 저장 범위
   - GitHub API 수집이 서버 공용 토큰으로 충분한지, 사용자 OAuth 토큰 저장이 필요한지 결정 필요
8. 다형성 참조 무결성
   - `comments`, `reactions`, `reports`의 `target_type + target_id` 구조를 유지할지, 대상별 테이블을 분리할지 결정 필요
9. Summary/Analysis 재생성 정책
   - 동일 snapshot 재생성 허용 여부, prompt_version 변경 시 이력 관리 방식 결정 필요
10. 알림 생성 정책
    - Star 급증 기준, 새 Release 기준, 중복 알림 방지 방식 결정 필요


=== FILE: API_SPEC.md ===
# AgentHub API 계약 명세 초안

## 1. 문서 목적

본 문서는 AgentHub의 프론트엔드, 백엔드, 배치, AI 분석 서비스 간 API 계약을 명확히 하기 위한 초안 문서이다. 기존 시스템설계서의 API 예시를 구체적인 계약 명세로 확장한다. 본 문서는 구현 코드가 아니라 API 계약과 OpenAPI 초안을 정리하기 위한 산출물이다.

---

## 2. API 설계 원칙

| 원칙 | 내용 |
|---|---|
| REST 기반 | 리소스 중심 URI와 HTTP Method 사용 |
| JSON 요청/응답 | 요청/응답 본문은 JSON 사용 |
| 내부 Explore Dataset 기반 조회 | 사용자 조회 요청은 내부 DB/Search Index 조회 |
| GitHub API 직접 호출 지양 | GitHub API 호출은 Batch/Collector/Admin 운영 흐름으로 제한 |
| 공개/로그인 API 분리 | 조회는 GUEST 가능, 작성/관심/신고는 USER 필요 |
| 관리자 API 분리 | `/api/admin/**` 사용 |
| 공통 에러 응답 | `ErrorResponse` 사용 |
| pagination 기본 적용 | `page`, `size`, `sort` 사용 |
| sort/filter 명시 | 허용 정렬과 필터를 API별 명시 |
| 저장된 AI 결과 조회 | Summary/Analysis 조회 API는 실시간 생성하지 않음 |
| 2차 분석 상태 조회 | Analysis는 비동기 상태 기반으로 조회 |
| 자동 분석과 커뮤니티 분리 | `summary`, `analysis`, `communitySummary` 분리 |

---

## 3. 인증/권한 정책

| 역할 | 설명 | 가능 작업 |
|---|---|---|
| GUEST | 비로그인 사용자 | 레포지토리 목록/상세/요약/분석 조회, 트렌드/리포트 조회, 커뮤니티 조회 |
| USER | 로그인 사용자 | 북마크, 읽음 처리, 제보, 게시글/댓글 작성, 반응, 신고, 알림 조회 |
| ADMIN | 관리자 | 신고 처리, 재분석 요청, 카드 숨김, 배치 상태 조회, 배치 재시도 |

인증 방식은 GitHub OAuth 기반을 우선 후보로 둔다. 세션 전달 방식은 `[확인 필요]`이다.

---

## 4. 공통 요청/응답 규칙

| 항목 | 규칙 |
|---|---|
| Base URL | Local: `http://localhost:8080` `[추정]`, Prod: `[확인 필요]` |
| Prefix | `/api` |
| Content-Type | `application/json; charset=utf-8` |
| DateTime | ISO-8601 |
| 다국어 필드 | `{ ko: string, en: string }` 형태의 `LocalizedText` 후보 |
| nullable | 모르는 값은 `null`, 빈 목록은 `[]` |

### Pagination

| Query Parameter | 타입 | 기본값 | 설명 |
|---|---:|---:|---|
| `page` | integer | 0 | 0-base page index |
| `size` | integer | 20 | 최대 100 `[추정]` |
| `sort` | string | API별 기본값 | 예: `stars7d,desc` |

### Error Response

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": {}
  }
}
```

---

## 5. API 그룹 목록

| 그룹 | Prefix | 설명 | 기본 권한 | MVP |
|---|---|---|---|---|
| Auth API | `/api/auth` | GitHub OAuth 로그인/로그아웃 | GUEST/USER | 포함 |
| User API | `/api/users` | 내 정보 | USER | 포함 |
| Repository API | `/api/repositories` | 목록/상세/비교/제보 | GUEST/USER | 일부 포함 |
| Explore/Trend API | `/api/explore` | 추천 버킷/리포트 | GUEST | 포함 |
| Summary API | `/api/repositories/{id}/summary` | 1차 Summary 조회 | GUEST | 포함 |
| Analysis API | `/api/repositories/{id}/analysis` | 2차 Analysis 조회 | GUEST | 포함 |
| Interest API | `/api/users/me/bookmarks` | 북마크/읽음 | USER | 포함 |
| Notification API | `/api/notifications` | 알림 | USER | 후속 또는 MVP 일부 |
| Community API | `/api/community` | 게시글/댓글/반응 | GUEST/USER | 포함 |
| Report API | `/api/reports` | 신고/오류 제보 | USER | 포함 |
| Admin API | `/api/admin` | 운영 관리 | ADMIN | 포함 |
| Batch Management API | `/api/admin/batch` | 배치 관리 | ADMIN | MVP 일부 |

---

## 6. Endpoint 상세 명세

### Auth

#### GitHub OAuth 로그인 시작
- Method: `GET`
- Endpoint: `/api/auth/github/login`
- 권한: GUEST
- MVP 여부: MVP
- 설명: GitHub OAuth 인증 시작 정보를 반환한다.
- Request Path Parameters: 없음
- Request Query Parameters: `redirectUri?: string`
- Request Body: 없음
- Response Body: `{ authorizationUrl, state }`
- Error Codes: `AUTH_001`, `AUTH_002`
- 관련 요구사항: F01, NF04, NF05
- 관련 유즈케이스: UC-01, UC-04
- 비고: 실제 redirect 방식은 `[확인 필요]`.

#### GitHub OAuth Callback
- Method: `GET`
- Endpoint: `/api/auth/github/callback`
- 권한: GUEST
- MVP 여부: MVP
- 설명: OAuth code/state 검증 후 내부 사용자 세션을 생성한다.
- Request Path Parameters: 없음
- Request Query Parameters: `code`, `state`
- Request Body: 없음
- Response Body: `AuthSessionResponse`
- Error Codes: `AUTH_101`, `AUTH_102`, `AUTH_103`
- 관련 요구사항: F01, NF04, NF05
- 관련 유즈케이스: UC-04, UC-05
- 비고: 세션 전달 방식은 `[확인 필요]`.

#### 로그아웃
- Method: `POST`
- Endpoint: `/api/auth/logout`
- 권한: USER
- MVP 여부: MVP
- 설명: 현재 세션을 종료한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`
- 관련 요구사항: F01
- 관련 유즈케이스: UC-04
- 비고: 세션 무효화 정책은 `[확인 필요]`.

#### 내 정보 조회
- Method: `GET`
- Endpoint: `/api/users/me`
- 권한: USER
- MVP 여부: MVP
- 설명: 현재 로그인한 사용자 정보를 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `UserResponse`
- Error Codes: `AUTH_401`
- 관련 요구사항: F01
- 관련 유즈케이스: UC-04
- 비고: 관리자 화면 진입은 `role` 기준.

### Repository

#### 레포지토리 목록/검색 조회
- Method: `GET`
- Endpoint: `/api/repositories`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 내부 Explore Dataset에서 레포지토리 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `keyword`, `language`, `topic`, `agentType`, `bucket`, `period`, `from`, `to`, `summaryStatus`, `analysisStatus`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<RepositoryListItem>`
- Error Codes: `REPO_001`, `REPO_002`
- 관련 요구사항: F03, F04, F05, NF01
- 관련 유즈케이스: UC-01, UC-02
- 비고: 사용자 요청마다 GitHub API를 직접 호출하지 않는다.

#### 레포지토리 상세 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 레포지토리 기본 정보, 최신 스냅샷, Summary/Analysis 요약, 커뮤니티 요약을 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `include?` `[추정]`
- Request Body: 없음
- Response Body: `RepositoryDetailResponse`
- Error Codes: `REPO_101`, `REPO_102`
- 관련 요구사항: F05, F07, F08, F09, F10
- 관련 유즈케이스: UC-02, UC-03
- 비고: 전체 Summary/Analysis는 별도 API로 조회한다.

#### 레포지토리 비교
- Method: `POST`
- Endpoint: `/api/repositories/compare`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 최대 2개 레포지토리를 비교한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `RepositoryCompareRequest`
- Response Body: `RepositoryCompareResponse`
- Error Codes: `REPO_201`, `REPO_202`
- 관련 요구사항: F06
- 관련 유즈케이스: UC-09
- 비고: MVP는 핵심 지표 중심.

#### 레포지토리 제보
- Method: `POST`
- Endpoint: `/api/repositories/suggest`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 후반
- 설명: 사용자가 새로운 Agent 관련 GitHub 레포지토리 URL을 수집 후보로 제보한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `RepositorySuggestRequest`
- Response Body: `RepositorySuggestResponse`
- Error Codes: `AUTH_401`, `SUGGEST_400`, `SUGGEST_409`
- 관련 요구사항: F25
- 관련 유즈케이스: UC-06, UC-07
- 비고: 제보 즉시 외부 API를 동기 호출하지 않는다.

### Explore/Trend

#### 트렌드 버킷 조회
- Method: `GET`
- Endpoint: `/api/explore/trends`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 급상승, 활발한 개발, 새로 발견, 검증된 인기, 커뮤니티 검증 버킷을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `period`, `bucket`, `agentType`, `language`, `limit`
- Request Body: 없음
- Response Body: `TrendBucketsResponse`
- Error Codes: `EXPLORE_001`, `EXPLORE_002`
- 관련 요구사항: F02, F03, F04
- 관련 유즈케이스: UC-01, UC-02
- 비고: 버킷별 단일 정렬 기준을 우선한다.

#### 탐색 리포트 목록 조회
- Method: `GET`
- Endpoint: `/api/explore/reports`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 주간/월간 탐색 리포트 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `periodType`, `status`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<ReportDocumentResponse>`
- Error Codes: `REPORT_DOC_001`
- 관련 요구사항: F02
- 관련 유즈케이스: UC-01
- 비고: 리포트는 사전 생성된다.

#### 탐색 리포트 상세 조회
- Method: `GET`
- Endpoint: `/api/explore/reports/{reportId}`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 탐색 리포트 상세를 조회한다.
- Request Path Parameters: `reportId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `ReportDocumentResponse`
- Error Codes: `REPORT_DOC_404`
- 관련 요구사항: F02
- 관련 유즈케이스: UC-01
- 비고: 자동 분석과 커뮤니티 신호를 분리한다.

### Summary

#### 레포지토리 1차 Summary 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}/summary`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 저장된 1차 Summary Service 결과를 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `snapshotId`, `lang` `[확인 필요]`
- Request Body: 없음
- Response Body: `RepositorySummaryResponse`
- Error Codes: `REPO_101`, `SUMMARY_404`, `SUMMARY_409`
- 관련 요구사항: F07, F18, NF10
- 관련 유즈케이스: UC-03
- 비고: 요청 시 새 Summary를 생성하지 않는다.

### Analysis

#### 레포지토리 2차 Analysis 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}/analysis`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 저장된 2차 Analysis Agent 결과를 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `analysisId`, `snapshotId`, `lang` `[확인 필요]`
- Request Body: 없음
- Response Body: `RepositoryAnalysisResponse`
- Error Codes: `REPO_101`, `ANALYSIS_404`, `ANALYSIS_409`
- 관련 요구사항: F08, F09, F10, F20, NF10
- 관련 유즈케이스: UC-03
- 비고: MVP는 정적 신호 기반 대조/후보 진단 수준.

#### 레포지토리 2차 Analysis 상태 조회
- Method: `GET`
- Endpoint: `/api/repositories/{repositoryId}/analysis/status`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 2차 Analysis Agent의 최신 상태를 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `AnalysisStatusResponse`
- Error Codes: `REPO_101`, `ANALYSIS_404`
- 관련 요구사항: F08, F20, NF10
- 관련 유즈케이스: UC-03
- 비고: 프론트엔드는 비동기 진행 상태를 표시한다.

### Interest

#### 북마크 생성
- Method: `POST`
- Endpoint: `/api/users/me/bookmarks`
- 권한: USER
- MVP 여부: MVP
- 설명: 관심 레포지토리를 북마크한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateBookmarkRequest`
- Response Body: `BookmarkResponse`
- Error Codes: `AUTH_401`, `REPO_101`, `BOOKMARK_409`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: 중복 처리 방식은 `[확인 필요]`.

#### 북마크 삭제
- Method: `DELETE`
- Endpoint: `/api/users/me/bookmarks/{repositoryId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 북마크를 삭제한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`, `BOOKMARK_404`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: 없음.

#### 내 북마크 목록 조회
- Method: `GET`
- Endpoint: `/api/users/me/bookmarks`
- 권한: USER
- MVP 여부: MVP
- 설명: 내 북마크 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<BookmarkResponse>`
- Error Codes: `AUTH_401`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: RepositoryListItem 포함 후보.

#### 읽음 상태 저장
- Method: `POST`
- Endpoint: `/api/users/me/read-status`
- 권한: USER
- MVP 여부: MVP
- 설명: 레포지토리 읽음 상태를 저장한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `UpdateReadStatusRequest`
- Response Body: `ReadStatusResponse`
- Error Codes: `AUTH_401`, `REPO_101`
- 관련 요구사항: F11
- 관련 유즈케이스: UC-04
- 비고: 상태 값은 `[확인 필요]`.

### Notification

#### 알림 목록 조회
- Method: `GET`
- Endpoint: `/api/notifications`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 일부
- 설명: 변경 알림을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `unreadOnly`, `page`, `size`
- Request Body: 없음
- Response Body: `PageResponse<NotificationResponse>`
- Error Codes: `AUTH_401`
- 관련 요구사항: F12
- 관련 유즈케이스: UC-04
- 비고: MVP 알림 조건은 새 Release, Star 급증으로 제한한다.

#### 알림 읽음 처리
- Method: `PATCH`
- Endpoint: `/api/notifications/{notificationId}/read`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 일부
- 설명: 단일 알림을 읽음 처리한다.
- Request Path Parameters: `notificationId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `NotificationResponse`
- Error Codes: `AUTH_401`, `NOTIFICATION_404`
- 관련 요구사항: F12
- 관련 유즈케이스: UC-04
- 비고: 본인 알림만 수정 가능.

#### 모든 알림 읽음 처리
- Method: `PATCH`
- Endpoint: `/api/notifications/read-all`
- 권한: USER
- MVP 여부: 후속 확장
- 설명: 모든 알림을 읽음 처리한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `{ updatedCount }`
- Error Codes: `AUTH_401`
- 관련 요구사항: F12
- 관련 유즈케이스: UC-04
- 비고: 대량 업데이트 제한 정책은 `[확인 필요]`.

### Community

#### 게시글 목록 조회
- Method: `GET`
- Endpoint: `/api/community/posts`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 커뮤니티 게시글 목록을 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `boardType`, `repositoryId`, `keyword`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<CommunityPostResponse>`
- Error Codes: `COMMUNITY_001`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: 숨김/삭제 게시글 제외.

#### 게시글 작성
- Method: `POST`
- Endpoint: `/api/community/posts`
- 권한: USER
- MVP 여부: MVP
- 설명: 자유게시판 또는 레포지토리별 토론방 게시글을 작성한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateCommunityPostRequest`
- Response Body: `CommunityPostResponse`
- Error Codes: `AUTH_401`, `COMMUNITY_101`, `COMMUNITY_102`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: 자유게시판이면 repositoryId는 null 가능.

#### 게시글 상세 조회
- Method: `GET`
- Endpoint: `/api/community/posts/{postId}`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 게시글 상세와 댓글 목록을 조회한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: `CommunityPostResponse`
- Error Codes: `COMMUNITY_404`, `COMMUNITY_403`
- 관련 요구사항: F13, F14, F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: 댓글 pagination은 `[확인 필요]`.

#### 게시글 수정
- Method: `PATCH`
- Endpoint: `/api/community/posts/{postId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 게시글을 수정한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: `UpdateCommunityPostRequest`
- Response Body: `CommunityPostResponse`
- Error Codes: `AUTH_401`, `COMMUNITY_403`, `COMMUNITY_404`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: 부분 수정.

#### 게시글 삭제
- Method: `DELETE`
- Endpoint: `/api/community/posts/{postId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 게시글을 삭제한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`, `COMMUNITY_403`, `COMMUNITY_404`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05, UC-08
- 비고: soft delete 여부 `[확인 필요]`.

#### 레포지토리별 게시글 목록 조회
- Method: `GET`
- Endpoint: `/api/community/repositories/{repositoryId}/posts`
- 권한: GUEST
- MVP 여부: MVP
- 설명: 특정 레포지토리의 토론 게시글을 조회한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<CommunityPostResponse>`
- Error Codes: `REPO_101`
- 관련 요구사항: F14
- 관련 유즈케이스: UC-03, UC-05
- 비고: 중복 endpoint 정리 필요 `[확인 필요]`.

#### 댓글 작성
- Method: `POST`
- Endpoint: `/api/community/posts/{postId}/comments`
- 권한: USER
- MVP 여부: MVP
- 설명: 게시글에 댓글을 작성한다.
- Request Path Parameters: `postId`
- Request Query Parameters: 없음
- Request Body: `CreateCommentRequest`
- Response Body: `CommentResponse`
- Error Codes: `AUTH_401`, `COMMUNITY_404`, `COMMENT_101`
- 관련 요구사항: F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: 대댓글은 후속 확장.

#### 댓글 수정
- Method: `PATCH`
- Endpoint: `/api/community/comments/{commentId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 댓글을 수정한다.
- Request Path Parameters: `commentId`
- Request Query Parameters: 없음
- Request Body: `UpdateCommentRequest`
- Response Body: `CommentResponse`
- Error Codes: `AUTH_401`, `COMMENT_403`, `COMMENT_404`
- 관련 요구사항: F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: 수정 이력은 `[확인 필요]`.

#### 댓글 삭제
- Method: `DELETE`
- Endpoint: `/api/community/comments/{commentId}`
- 권한: USER
- MVP 여부: MVP
- 설명: 작성자가 댓글을 삭제한다.
- Request Path Parameters: `commentId`
- Request Query Parameters: 없음
- Request Body: 없음
- Response Body: 없음
- Error Codes: `AUTH_401`, `COMMENT_403`, `COMMENT_404`
- 관련 요구사항: F15
- 관련 유즈케이스: UC-05, UC-08
- 비고: soft delete 권장.

#### 반응 생성
- Method: `POST`
- Endpoint: `/api/community/reactions`
- 권한: USER
- MVP 여부: 후속 확장 또는 MVP 일부
- 설명: 게시글 또는 댓글에 반응을 남긴다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateReactionRequest`
- Response Body: `ReactionResponse`
- Error Codes: `AUTH_401`, `REACTION_400`
- 관련 요구사항: F13, F14
- 관련 유즈케이스: UC-05
- 비고: 취소 방식은 `[확인 필요]`.

### Report

#### 신고/오류 제보 생성
- Method: `POST`
- Endpoint: `/api/reports`
- 권한: USER
- MVP 여부: MVP
- 설명: 게시글, 댓글, 분석 오류, 레포지토리 카드 오류, 구현 근거 보완 제안을 제출한다.
- Request Path Parameters: 없음
- Request Query Parameters: 없음
- Request Body: `CreateReportRequest`
- Response Body: `ReportResponse`
- Error Codes: `AUTH_401`, `REPORT_001`, `REPORT_002`, `REPORT_003`
- 관련 요구사항: F16
- 관련 유즈케이스: UC-06
- 비고: 신고와 분석 오류 제보는 reasonType으로 구분한다.

### Admin

#### 관리자 신고 목록 조회
- Method: `GET`
- Endpoint: `/api/admin/reports`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 신고/제보 목록을 관리자가 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `status`, `targetType`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<AdminReportResponse>`
- Error Codes: `AUTH_401`, `AUTH_403`
- 관련 요구사항: F16, F22
- 관련 유즈케이스: UC-10
- 비고: 신고자 정보 노출 범위는 `[확인 필요]`.

#### 관리자 신고 처리
- Method: `PATCH`
- Endpoint: `/api/admin/reports/{reportId}`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 신고 상태를 변경하고 조치 결과를 기록한다.
- Request Path Parameters: `reportId`
- Request Query Parameters: 없음
- Request Body: `UpdateAdminReportRequest`
- Response Body: `AdminReportResponse`
- Error Codes: `AUTH_403`, `REPORT_404`, `REPORT_409`
- 관련 요구사항: F22
- 관련 유즈케이스: UC-10
- 비고: 감사 로그 저장 권장 `[추정]`.

#### 관리자 재분석 요청
- Method: `POST`
- Endpoint: `/api/admin/repositories/{repositoryId}/reanalyze`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 특정 레포지토리의 Summary 또는 Analysis 재생성을 비동기 작업으로 요청한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: `ReanalyzeRequest`
- Response Body: `BatchJobResponse`
- Error Codes: `AUTH_403`, `REPO_101`, `JOB_001`
- 관련 요구사항: F23
- 관련 유즈케이스: UC-11, UC-12
- 비고: 조회 API와 재분석 요청 API는 분리한다.

#### 레포지토리 카드 표시/숨김 처리
- Method: `PATCH`
- Endpoint: `/api/admin/repositories/{repositoryId}/visibility`
- 권한: ADMIN
- MVP 여부: MVP
- 설명: 잘못된 레포지토리 카드를 숨김 또는 표시 상태로 변경한다.
- Request Path Parameters: `repositoryId`
- Request Query Parameters: 없음
- Request Body: `UpdateRepositoryVisibilityRequest`
- Response Body: `RepositoryDetailResponse`
- Error Codes: `AUTH_403`, `REPO_101`, `REPO_409`
- 관련 요구사항: F24
- 관련 유즈케이스: UC-11
- 비고: 사용자 조회 목록에서는 공개 상태만 노출한다.

#### 배치 Job 목록 조회
- Method: `GET`
- Endpoint: `/api/admin/batch/jobs`
- 권한: ADMIN
- MVP 여부: MVP 일부
- 설명: 수집, 요약, 분석, 리포트 생성 배치 작업 상태를 조회한다.
- Request Path Parameters: 없음
- Request Query Parameters: `jobType`, `status`, `page`, `size`, `sort`
- Request Body: 없음
- Response Body: `PageResponse<BatchJobResponse>`
- Error Codes: `AUTH_403`
- 관련 요구사항: F17, F18, F20, F21
- 관련 유즈케이스: UC-12
- 비고: Spring Batch JobExecution 매핑은 `[확인 필요]`.

#### 배치 Job 재시도
- Method: `POST`
- Endpoint: `/api/admin/batch/jobs/{jobId}/retry`
- 권한: ADMIN
- MVP 여부: MVP 일부
- 설명: 실패한 배치 또는 분석 작업을 재시도한다.
- Request Path Parameters: `jobId`
- Request Query Parameters: 없음
- Request Body: `RetryBatchJobRequest`
- Response Body: `BatchJobResponse`
- Error Codes: `AUTH_403`, `JOB_404`, `JOB_409`
- 관련 요구사항: F17, F18, F20, F21
- 관련 유즈케이스: UC-12
- 비고: 실행 중 Job은 재시도할 수 없다.

---

## 7. 주요 DTO 정의

### UserResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `userId` | string | false | 내부 사용자 ID | |
| `githubId` | string | true | GitHub 사용자 ID | 노출 필요성 `[확인 필요]` |
| `githubLogin` | string | false | GitHub login | |
| `displayName` | string | true | 표시명 | |
| `avatarUrl` | string | true | 프로필 이미지 URL | |
| `role` | enum | false | GUEST, USER, ADMIN | |
| `status` | enum | false | ACTIVE, WITHDRAWN, SUSPENDED | |
| `createdAt` | datetime | false | 가입 시각 | |

### RepositoryListItem
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | 내부 Repository ID | |
| `fullName` | string | false | owner/repo | |
| `githubUrl` | string | false | GitHub 원본 URL | |
| `description` | string | true | 설명 | |
| `primaryLanguage` | string | true | 주요 언어 | |
| `topics` | string[] | false | topic 목록 | |
| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
| `starsTotal` | integer | false | 전체 star 수 | |
| `forksTotal` | integer | false | 전체 fork 수 | |
| `stars7d` | integer | true | 최근 7일 star 증가량 | `[추정]` |
| `commits30d` | integer | true | 최근 30일 commit 수 | `[추정]` |
| `pushedAt` | datetime | true | GitHub pushed_at | |
| `firstSeenAt` | datetime | false | 최초 수집 시각 | |
| `summaryStatus` | enum | true | Summary 상태 | |
| `analysisStatus` | enum | true | Analysis 상태 | |
| `oneLineSummary` | LocalizedText | true | 한 줄 요약 | |
| `riskLevel` | enum | true | Risk 레벨 | `[추정]` |
| `communitySummary` | object | false | 커뮤니티 요약 | 자동 분석과 분리 |

### RepositoryDetailResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | 내부 Repository ID | |
| `githubRepoId` | string | true | GitHub Repo ID | |
| `fullName` | string | false | owner/repo | |
| `githubUrl` | string | false | GitHub URL | |
| `description` | string | true | 설명 | |
| `primaryLanguage` | string | true | 주요 언어 | |
| `topics` | string[] | false | topic 목록 | |
| `visibilityStatus` | enum | false | VISIBLE, HIDDEN, EXCLUDED | |
| `latestSnapshot` | object | true | 최신 메트릭 snapshot | |
| `summary` | RepositorySummaryResponse | true | 최신 Summary | include 정책 `[확인 필요]` |
| `analysis` | RepositoryAnalysisResponse | true | 최신 Analysis | include 정책 `[확인 필요]` |
| `communitySummary` | object | false | 커뮤니티 요약 | |
| `userState` | object | true | 로그인 사용자의 관심 상태 | GUEST면 null |
| `firstCollectedAt` | datetime | false | 최초 수집 시각 | |
| `lastCollectedAt` | datetime | true | 마지막 수집 시각 | |

### RepositorySummaryResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `summaryId` | string | false | Summary ID | |
| `repositoryId` | string | false | Repository ID | |
| `snapshotId` | string | false | 기준 snapshot ID | |
| `status` | enum | false | completed, insufficient_context, failed | |
| `statusReason` | string | true | 상태 이유 | |
| `oneLineSummary` | LocalizedText | true | 한 줄 요약 | |
| `readmeSummary` | LocalizedText | true | README 요약 | |
| `projectPurpose` | LocalizedText | true | 프로젝트 목적 | `[추정]` |
| `targetUsers` | string[] | false | 대상 사용자 | |
| `possibleAgentRelevance` | object | true | AgentHub 연관성 힌트 | |
| `followupHints` | object | true | 후속 확인 힌트 | |
| `summaryLimitations` | string[] | false | 요약 한계 | |
| `generatedAt` | datetime | true | 생성 완료 시각 | |
| `stale` | boolean | false | 오래된 결과 여부 | |

### RepositoryAnalysisResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `analysisId` | string | false | Analysis ID | |
| `repositoryId` | string | false | Repository ID | |
| `snapshotId` | string | false | 기준 snapshot ID | |
| `status` | enum | false | queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed | |
| `statusReason` | string | true | 상태 이유 | |
| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
| `techStackSummary` | LocalizedText | true | 기술 스택 요약 | |
| `claims` | AnalysisClaimDto[] | false | README Claim 목록 | |
| `evidenceSignals` | EvidenceSignalDto[] | false | 구현 근거 신호 | |
| `riskSignals` | RiskSignalDto[] | false | Risk 후보 신호 | |
| `followUpGuide` | LocalizedText | true | 팔로우업 가이드 | |
| `analysisStartedAt` | datetime | true | 분석 시작 시각 | |
| `analysisCompletedAt` | datetime | true | 분석 완료 시각 | |
| `stale` | boolean | false | 재분석 필요 여부 | |

### AnalysisClaimDto
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `claimId` | string | false | Claim ID | |
| `claimText` | LocalizedText | false | README에서 추출한 주장 | |
| `claimType` | enum | true | FEATURE, ARCHITECTURE, INTEGRATION, PERFORMANCE, OTHER | `[추정]` |
| `confidence` | number | true | 추출 신뢰도 | 0~1 |
| `evidenceStatus` | enum | true | supported, partially_supported, unsupported, unknown | `[추정]` |

### EvidenceSignalDto
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `evidenceId` | string | false | Evidence ID | |
| `signalType` | enum | false | FILE, DIRECTORY, CONFIG, DEPENDENCY, DOC, TEST | `[추정]` |
| `path` | string | true | 근거 파일/디렉토리 경로 | |
| `summary` | LocalizedText | false | 근거 요약 | |
| `confidence` | number | true | 신뢰도 | 0~1 |
| `relatedClaimIds` | string[] | false | 연결된 Claim ID 목록 | |

### RiskSignalDto
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `riskId` | string | false | Risk ID | |
| `riskType` | enum | false | MAINTENANCE, DEPRECATED, LOW_ACTIVITY, MISSING_README, UNCLEAR_LICENSE, OTHER | `[추정]` |
| `severity` | enum | false | Critical, Major, Minor, Suggestion | |
| `summary` | LocalizedText | false | Risk 후보 요약 | |
| `evidencePath` | string | true | 근거 경로 | |
| `confidence` | number | true | 신뢰도 | 0~1 |

### RepositoryCompareRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryIds` | string[] | false | 비교 대상 Repository ID 목록 (최대 2개) | |

### RepositoryCompareResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `items` | RepositoryCompareItem[] | false | 비교 대상 레포지토리들의 정보 목록 | |

### RepositoryCompareItem
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | 내부 Repository ID | |
| `fullName` | string | false | owner/repo | |
| `agentType` | enum | true | MCP, Skill, Eval, ToolUse, Framework, Other, Unknown | |
| `claims` | string[] | false | README Claim 목록 | |
| `evidenceSignals` | string[] | false | 구현 근거 신호 목록 | |
| `riskSignals` | string[] | false | Risk 후보 신호 목록 | |
| `communitySummary` | string | true | 커뮤니티 피드백 요약 | |

### TrendBucketResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `period` | string | false | 기간 | |
| `bucket` | enum | false | trending, active, new, popular, community | |
| `title` | LocalizedText | false | 버킷명 | |
| `description` | LocalizedText | false | 버킷 설명 | |
| `sort` | string | false | 적용 정렬 | |
| `items` | RepositoryListItem[] | false | 레포지토리 목록 | |

### ReportDocumentResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `reportId` | string | false | 리포트 ID | |
| `periodType` | enum | false | weekly, monthly | |
| `periodStart` | date | false | 기간 시작 | |
| `periodEnd` | date | false | 기간 종료 | |
| `title` | LocalizedText | false | 제목 | |
| `body` | LocalizedText | false | 본문 | |
| `highlightRepositories` | RepositoryListItem[] | false | 주요 레포지토리 | |
| `trendKeywords` | string[] | false | 키워드 | |
| `generatedAt` | datetime | true | 생성 시각 | |
| `publishedAt` | datetime | true | 게시 시각 | |
| `status` | enum | false | draft, published, archived | |

### BookmarkResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `bookmarkId` | string | false | 북마크 ID | |
| `repositoryId` | string | false | Repository ID | |
| `repository` | RepositoryListItem | true | 레포지토리 카드 | 목록 조회 시 포함 |
| `bookmarked` | boolean | false | 북마크 여부 | |
| `createdAt` | datetime | false | 생성 시각 | |

### CreateBookmarkRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | Repository ID | |

### UpdateReadStatusRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | Repository ID | |
| `status` | enum | false | UNREAD, READ, FOLLOW_UP | |

### ReadStatusResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `repositoryId` | string | false | Repository ID | |
| `status` | enum | false | UNREAD, READ, FOLLOW_UP | |
| `readAt` | datetime | true | 읽음 완료 시각 | |

### NotificationResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `notificationId` | string | false | 알림 ID | |
| `repositoryId` | string | true | 관련 Repository ID | |
| `type` | enum | false | RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM | `[추정]` |
| `title` | LocalizedText | false | 제목 | |
| `body` | LocalizedText | false | 본문 | |
| `readAt` | datetime | true | 읽음 시각 | |
| `createdAt` | datetime | false | 생성 시각 | |

### CommunityPostResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `postId` | string | false | 게시글 ID | |
| `boardType` | enum | false | FREE, REPOSITORY | |
| `repositoryId` | string | true | 연결 Repository ID | |
| `title` | string | false | 제목 | 사용자 작성 원문 |
| `body` | string | false | 본문 | |
| `author` | UserResponse | false | 작성자 | 민감 정보 제외 |
| `status` | enum | false | PUBLISHED, HIDDEN, DELETED | |
| `comments` | CommentResponse[] | false | 댓글 목록 | 상세 조회 시 포함 |
| `commentsCount` | integer | false | 댓글 수 | |
| `createdAt` | datetime | false | 작성 시각 | |
| `updatedAt` | datetime | true | 수정 시각 | |

### CreateCommunityPostRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `boardType` | enum | false | FREE, REPOSITORY | |
| `repositoryId` | string | true | 연결 Repository ID | |
| `title` | string | false | 게시글 제목 | |
| `body` | string | false | 게시글 본문 | |

### UpdateCommunityPostRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `title` | string | true | 수정 게시글 제목 | |
| `body` | string | true | 수정 게시글 본문 | |

### CreateCommentRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `body` | string | false | 댓글 본문 | |

### UpdateCommentRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `body` | string | false | 수정 댓글 본문 | |

### CommentResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `commentId` | string | false | 댓글 ID | |
| `postId` | string | false | 게시글 ID | |
| `body` | string | false | 댓글 본문 | |
| `author` | UserResponse | false | 작성자 | |
| `status` | enum | false | PUBLISHED, HIDDEN, DELETED | |
| `createdAt` | datetime | false | 작성 시각 | |
| `updatedAt` | datetime | true | 수정 시각 | |

### CreateReactionRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `targetType` | enum | false | FREE_POST, REPOSITORY_POST, COMMENT | |
| `targetId` | string | false | 대상 ID | |
| `reactionType` | enum | false | LIKE, HELPFUL, TRIED, INSIGHTFUL | |

### ReactionResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `targetType` | enum | false | FREE_POST, REPOSITORY_POST, COMMENT | |
| `targetId` | string | false | 대상 ID | |
| `reactionType` | enum | false | LIKE, HELPFUL, TRIED, INSIGHTFUL | |
| `active` | boolean | false | 반응 활성화 여부 | |

### ReportResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `reportId` | string | false | 신고 ID | |
| `targetType` | enum | false | POST, COMMENT, ANALYSIS, REPOSITORY_CARD | |
| `targetId` | string | false | 대상 ID | |
| `reasonType` | enum | false | ABUSE, SPAM, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER | |
| `description` | string | true | 상세 설명 | |
| `createdAt` | datetime | false | 신고 시각 | |

### CreateReportRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `targetType` | enum | false | POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM | |
| `targetId` | string | false | 대상 ID | |
| `reasonType` | enum | false | ABUSE, SPAM, OFF_TOPIC, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER | |
| `description` | string | true | 상세 신고 설명 | |

### AdminReportResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `reportId` | string | false | 신고 ID | |
| `reporter` | UserResponse | true | 신고자 | 노출 범위 `[확인 필요]` |
| `targetType` | enum | false | 대상 유형 | |
| `targetId` | string | false | 대상 ID | |
| `reasonType` | enum | false | 신고 유형 | |
| `description` | string | true | 신고 내용 | |
| `status` | enum | false | 처리 상태 | |
| `actionType` | enum | true | 처리 조치 | |
| `adminMemo` | string | true | 관리자 메모 | |
| `createdAt` | datetime | false | 신고 시각 | |
| `resolvedAt` | datetime | true | 처리 시각 | |

### BatchJobResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `jobId` | string | false | Job ID | |
| `jobType` | enum | false | COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS | |
| `targetId` | string | true | 대상 Repository/Report ID | |
| `status` | enum | false | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS | |
| `requestedBy` | string | true | 요청 사용자/Admin ID | |
| `reason` | string | true | 요청 사유 | |
| `startedAt` | datetime | true | 시작 시각 | |
| `completedAt` | datetime | true | 완료 시각 | |
| `errorMessage` | string | true | 실패 메시지 | 내부 메시지 노출 주의 |

### ReanalyzeRequest
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `target` | enum | false | SUMMARY, ANALYSIS, ALL | |
| `reason` | string | false | 재분석 요청 사유 | |
| `force` | boolean | false | 강제 재분석 실행 여부 | |

### ErrorResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `error.code` | string | false | 에러 코드 | |
| `error.message` | string | false | 에러 메시지 | |
| `error.details` | object | true | 상세 정보 | validation errors 등 |

### PageResponse
| 필드명 | 타입 | nullable | 설명 | 비고 |
|---|---|---:|---|---|
| `items` | array | false | 현재 page 데이터 | |
| `page` | integer | false | 0-base page index | |
| `size` | integer | false | page size | |
| `totalElements` | integer | false | 전체 데이터 수 | |
| `totalPages` | integer | false | 전체 page 수 | |
| `hasNext` | boolean | false | 다음 page 존재 여부 | |

---

## 8. 상태 코드 정책

| Status | 사용 상황 |
|---|---|
| 200 | 조회/수정 성공 |
| 201 | 생성 성공 |
| 204 | 삭제 성공 |
| 400 | 잘못된 요청 |
| 401 | 인증 필요 |
| 403 | 권한 없음 |
| 404 | 리소스 없음 |
| 409 | 중복/상태 충돌 |
| 422 | 유효성 검증 실패 |
| 429 | Rate Limit |
| 500 | 서버 오류 |
| 503 | 외부 API/AI 서비스 장애 |

---

## 9. MVP API와 후속 API 구분

| API | MVP 포함 여부 | 이유 | 후속 확장 |
|---|---|---|---|
| Auth/User API | 포함 | 로그인과 권한 판단 필요 | 세션 방식 고도화 |
| Repository 목록/상세 | 포함 | 핵심 탐색 기능 | 검색 인덱스/고급 필터 |
| Repository 비교 | 포함 | MVP 요구사항 반영 | 상세 비교/차트 |
| Repository 제보 | 후속 또는 MVP 후반 | 중간 우선순위 | 후보 검수 워크플로우 |
| Explore/Trend | 포함 | 5대 버킷 핵심 | 개인화 추천 |
| Explore Reports | 포함 | 주간/월간 리포트 | topic별 리포트 |
| Summary 조회 | 포함 | 1차 요약 핵심 | 이력 조회 |
| Analysis 조회/상태 | 포함 | 2차 분석 핵심 | 버전 비교/SSE |
| Interest API | 포함 | 북마크/읽음 핵심 | 컬렉션/태그 |
| Notification API | MVP 일부 또는 후속 | F12 중간 우선순위 | 이메일/푸시 |
| Community API | 포함 | 커뮤니티 필수 | 대댓글/첨부 |
| Report API | 포함 | 신고/오류 제보 | evidence suggestion workflow |
| Admin API | 포함 | 신고 처리/재분석/숨김 | 세부 권한 분리 |
| Batch Management API | MVP 일부 | 운영 확인 필요 | StepExecution 상세 |

---

## 10. OpenAPI 작성 기준

- OpenAPI 3.0.3 기준으로 작성한다.
- 핵심 MVP endpoint는 request/response schema까지 작성한다.
- 후속 API는 path와 간단한 schema 수준으로 작성 가능하다.
- `components.schemas`에 주요 DTO를 정의한다.
- `components.responses`에 공통 에러 응답을 정의한다.
- `components.securitySchemes`에 인증 방식 후보를 정의한다.
- 인증 방식이 미정이면 주석으로 `[확인 필요]` 표시한다.
- YAML 문법이 깨지지 않게 작성한다.

---

## 11. 후속 확인 필요 사항

| 항목 | 확인 필요 내용 | 영향 |
|---|---|---|
| 세션 전달 방식 | Header 방식 vs Cookie 방식 | 인증/CSRF/CORS/OpenAPI security |
| pagination 방식 | page 방식 vs cursor 방식 | 목록 API 응답 구조 |
| 다국어 응답 방식 | LocalizedText 전체 반환 vs `lang` 단일 반환 | DTO 크기, 프론트 처리 |
| 관리자 API 세부 권한 | ADMIN 단일 권한 vs MODERATOR/ADMIN 분리 | 권한 모델 |
| Rate Limit 정책 | 사용자 API, Admin API, 제보/신고 API 제한값 | 429 응답, Abuse 방지 |
| API versioning | `/api/v1` 도입 여부 | 장기 호환성 |
| OpenAPI 자동 생성 여부 | Springdoc 기반 자동 생성 vs 수동 계약 우선 | 문서 유지보수 |
| 프론트엔드 기술 스택 | SPA/SSR, OAuth Callback 처리 방식 | 인증 플로우 |
| Repository ID 정책 | 내부 UUID vs GitHub repo id 기반 | URL 안정성 |
| Summary/Analysis history | 최신 결과만 조회 vs 이력 조회 | API 확장 |
| Batch Job ID 매핑 | Spring Batch JobExecution ID 노출 여부 | 운영 API 설계 |
| 숨김/삭제 정책 | soft delete 기준, 관리자 복구 가능 여부 | 커뮤니티/Admin API |
| 알림 MVP 포함 범위 | 사이트 내 알림만 MVP 포함할지 | Notification API 우선순위 |
| 사용자 재분석 요청 | ADMIN 전용 유지 vs USER 제한적 요청 허용 | 비용/운영 정책 |


=== FILE: openapi_draft.yaml ===
openapi: 3.0.3
info:
  title: AgentHub OpenAPI 3.0 초안
  version: 0.1.0
  description: |
    AgentHub API 계약 초안이다.
    사용자 조회 API는 GitHub API를 직접 호출하지 않고 내부 Explore Dataset을 조회한다.
    Summary 조회와 Analysis 조회는 분리하며, 재분석 요청은 Admin 비동기 Job API로 분리한다.
servers:
  - url: http://localhost:8080
    description: Local [추정]
  - url: https://api.agenthub.example.com
    description: Production [확인 필요]

tags:
  - name: Auth
  - name: User
  - name: Repository
  - name: Explore
  - name: Summary
  - name: Analysis
  - name: Interest
  - name: Notification
  - name: Community
  - name: Report
  - name: Admin
  - name: BatchManagement

paths:
  /api/auth/github/login:
    get:
      tags: [Auth]
      summary: GitHub OAuth 로그인 시작
      security: []
      parameters:
        - $ref: '#/components/parameters/RedirectUri'
      responses:
        '200':
          description: OAuth 로그인 시작 정보
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OAuthLoginResponse'
        '400':
          $ref: '#/components/responses/BadRequest'

  /api/auth/github/callback:
    get:
      tags: [Auth]
      summary: GitHub OAuth Callback
      security: []
      parameters:
        - name: code
          in: query
          required: true
          schema:
            type: string
        - name: state
          in: query
          required: true
          schema:
            type: string
      responses:
        '200':
          description: 인증 세션 정보
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AuthSessionResponse'
        '400':
          $ref: '#/components/responses/BadRequest'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/auth/logout:
    post:
      tags: [Auth]
      summary: 로그아웃
      security:
        - bearerAuth: []
      responses:
        '204':
          description: 로그아웃 성공
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/users/me:
    get:
      tags: [User]
      summary: 내 정보 조회
      security:
        - bearerAuth: []
      responses:
        '200':
          description: 현재 사용자
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UserResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/repositories:
    get:
      tags: [Repository]
      summary: 레포지토리 목록/검색 조회
      description: 내부 Explore Dataset 기반 조회 API이다.
      security: []
      parameters:
        - $ref: '#/components/parameters/Keyword'
        - $ref: '#/components/parameters/Language'
        - $ref: '#/components/parameters/Topic'
        - name: agentType
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/AgentType'
        - name: bucket
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/TrendBucketType'
        - name: period
          in: query
          required: false
          schema:
            type: string
            enum: [daily, weekly, monthly, custom]
        - name: summaryStatus
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/SummaryStatus'
        - name: analysisStatus
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/AnalysisStatus'
        - name: from
          in: query
          required: false
          schema:
            type: string
            format: date
        - name: to
          in: query
          required: false
          schema:
            type: string
            format: date
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
        - $ref: '#/components/parameters/Sort'
      responses:
        '200':
          description: 레포지토리 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositoryListPageResponse'
        '400':
          $ref: '#/components/responses/BadRequest'

  /api/repositories/{repositoryId}:
    get:
      tags: [Repository]
      summary: 레포지토리 상세 조회
      security: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
        - name: include
          in: query
          required: false
          description: summary, analysis, community, userState 포함 여부 [확인 필요]
          schema:
            type: string
      responses:
        '200':
          description: 레포지토리 상세
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositoryDetailResponse'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/repositories/compare:
    post:
      tags: [Repository]
      summary: 레포지토리 비교
      security: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/RepositoryCompareRequest'
      responses:
        '200':
          description: 비교 결과
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositoryCompareResponse'
        '400':
          $ref: '#/components/responses/BadRequest'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/repositories/suggest:
    post:
      tags: [Repository]
      summary: 레포지토리 제보
      description: 제보 즉시 외부 API를 동기 호출하지 않고 수집 후보로 저장한다.
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/RepositorySuggestRequest'
      responses:
        '201':
          description: 제보 접수
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositorySuggestResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/explore/trends:
    get:
      tags: [Explore]
      summary: 트렌드 버킷 조회
      security: []
      parameters:
        - name: period
          in: query
          required: false
          schema:
            type: string
            enum: [daily, weekly, monthly]
            default: weekly
        - name: bucket
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/TrendBucketType'
        - name: agentType
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/AgentType'
        - $ref: '#/components/parameters/Language'
      responses:
        '200':
          description: 트렌드 버킷 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TrendBucketsResponse'
        '400':
          $ref: '#/components/responses/BadRequest'

  /api/explore/reports:
    get:
      tags: [Explore]
      summary: 탐색 리포트 목록 조회
      security: []
      parameters:
        - name: periodType
          in: query
          required: false
          schema:
            type: string
            enum: [weekly, monthly]
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
        - $ref: '#/components/parameters/Sort'
      responses:
        '200':
          description: 리포트 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReportDocumentPageResponse'

  /api/explore/reports/{reportId}:
    get:
      tags: [Explore]
      summary: 탐색 리포트 상세 조회
      security: []
      parameters:
        - $ref: '#/components/parameters/ReportId'
      responses:
        '200':
          description: 리포트 상세
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReportDocumentResponse'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/repositories/{repositoryId}/summary:
    get:
      tags: [Summary]
      summary: 1차 Summary 조회
      description: 저장된 Summary 결과를 조회하며, 요청 시 새 Summary를 생성하지 않는다.
      security: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
        - name: snapshotId
          in: query
          required: false
          schema:
            type: string
        - name: lang
          in: query
          required: false
          schema:
            type: string
            enum: [ko, en]
      responses:
        '200':
          description: Summary 결과
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositorySummaryResponse'
        '404':
          $ref: '#/components/responses/NotFound'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/repositories/{repositoryId}/analysis:
    get:
      tags: [Analysis]
      summary: 2차 Analysis 조회
      description: 저장된 Analysis 결과를 조회하며, 요청 시 새 Analysis를 생성하지 않는다.
      security: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
        - name: analysisId
          in: query
          required: false
          schema:
            type: string
        - name: snapshotId
          in: query
          required: false
          schema:
            type: string
        - name: lang
          in: query
          required: false
          schema:
            type: string
            enum: [ko, en]
      responses:
        '200':
          description: Analysis 결과
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositoryAnalysisResponse'
        '404':
          $ref: '#/components/responses/NotFound'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/repositories/{repositoryId}/analysis/status:
    get:
      tags: [Analysis]
      summary: 2차 Analysis 상태 조회
      security: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
      responses:
        '200':
          description: Analysis 상태
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AnalysisStatusResponse'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/users/me/bookmarks:
    get:
      tags: [Interest]
      summary: 내 북마크 목록 조회
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
        - $ref: '#/components/parameters/Sort'
      responses:
        '200':
          description: 북마크 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BookmarkPageResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
    post:
      tags: [Interest]
      summary: 북마크 생성
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateBookmarkRequest'
      responses:
        '201':
          description: 북마크 생성
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BookmarkResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/users/me/bookmarks/{repositoryId}:
    delete:
      tags: [Interest]
      summary: 북마크 삭제
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
      responses:
        '204':
          description: 삭제 성공
        '401':
          $ref: '#/components/responses/Unauthorized'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/users/me/read-status:
    post:
      tags: [Interest]
      summary: 읽음 상태 저장
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateReadStatusRequest'
      responses:
        '200':
          description: 읽음 상태
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReadStatusResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/notifications:
    get:
      tags: [Notification]
      summary: 알림 목록 조회
      security:
        - bearerAuth: []
      parameters:
        - name: unreadOnly
          in: query
          required: false
          schema:
            type: boolean
            default: false
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
      responses:
        '200':
          description: 알림 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationPageResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/notifications/{notificationId}/read:
    patch:
      tags: [Notification]
      summary: 알림 읽음 처리
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/NotificationId'
      responses:
        '200':
          description: 알림
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/notifications/read-all:
    patch:
      tags: [Notification]
      summary: 모든 알림 읽음 처리
      security:
        - bearerAuth: []
      responses:
        '200':
          description: 처리 결과
          content:
            application/json:
              schema:
                type: object
                properties:
                  updatedCount:
                    type: integer
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/community/posts:
    get:
      tags: [Community]
      summary: 게시글 목록 조회
      security: []
      parameters:
        - name: boardType
          in: query
          required: false
          schema:
            type: string
            enum: [FREE, REPOSITORY]
        - name: repositoryId
          in: query
          required: false
          schema:
            type: string
        - $ref: '#/components/parameters/Keyword'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
      responses:
        '200':
          description: 게시글 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommunityPostPageResponse'
    post:
      tags: [Community]
      summary: 게시글 작성
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateCommunityPostRequest'
      responses:
        '201':
          description: 게시글
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommunityPostResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '422':
          $ref: '#/components/responses/ValidationError'

  /api/community/posts/{postId}:
    get:
      tags: [Community]
      summary: 게시글 상세 조회
      security: []
      parameters:
        - $ref: '#/components/parameters/PostId'
      responses:
        '200':
          description: 게시글
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommunityPostResponse'
        '404':
          $ref: '#/components/responses/NotFound'
    patch:
      tags: [Community]
      summary: 게시글 수정
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/PostId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateCommunityPostRequest'
      responses:
        '200':
          description: 게시글
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommunityPostResponse'
        '403':
          $ref: '#/components/responses/Forbidden'
        '404':
          $ref: '#/components/responses/NotFound'
    delete:
      tags: [Community]
      summary: 게시글 삭제
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/PostId'
      responses:
        '204':
          description: 삭제 성공
        '403':
          $ref: '#/components/responses/Forbidden'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/community/repositories/{repositoryId}/posts:
    get:
      tags: [Community]
      summary: 레포지토리별 게시글 목록 조회
      security: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
      responses:
        '200':
          description: 게시글 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommunityPostPageResponse'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/community/posts/{postId}/comments:
    post:
      tags: [Community]
      summary: 댓글 작성
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/PostId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateCommentRequest'
      responses:
        '201':
          description: 댓글
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommentResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '422':
          $ref: '#/components/responses/ValidationError'

  /api/community/comments/{commentId}:
    patch:
      tags: [Community]
      summary: 댓글 수정
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/CommentId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateCommentRequest'
      responses:
        '200':
          description: 댓글
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CommentResponse'
        '403':
          $ref: '#/components/responses/Forbidden'
        '404':
          $ref: '#/components/responses/NotFound'
    delete:
      tags: [Community]
      summary: 댓글 삭제
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/CommentId'
      responses:
        '204':
          description: 삭제 성공
        '403':
          $ref: '#/components/responses/Forbidden'
        '404':
          $ref: '#/components/responses/NotFound'

  /api/community/reactions:
    post:
      tags: [Community]
      summary: 반응 생성/변경
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateReactionRequest'
      responses:
        '200':
          description: 반응 상태
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReactionResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'

  /api/reports:
    post:
      tags: [Report]
      summary: 신고/분석 오류 제보 생성
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateReportRequest'
      responses:
        '201':
          description: 신고 접수
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReportResponse'
        '401':
          $ref: '#/components/responses/Unauthorized'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/admin/reports:
    get:
      tags: [Admin]
      summary: 관리자 신고 목록 조회
      security:
        - bearerAuth: []
      parameters:
        - name: status
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/ReportStatus'
        - name: targetType
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/ReportTargetType'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
      responses:
        '200':
          description: 관리자 신고 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AdminReportPageResponse'
        '403':
          $ref: '#/components/responses/Forbidden'

  /api/admin/reports/{reportId}:
    patch:
      tags: [Admin]
      summary: 관리자 신고 처리
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/ReportId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateAdminReportRequest'
      responses:
        '200':
          description: 관리자 신고 처리 결과
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AdminReportResponse'
        '403':
          $ref: '#/components/responses/Forbidden'
        '404':
          $ref: '#/components/responses/NotFound'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/admin/repositories/{repositoryId}/reanalyze:
    post:
      tags: [Admin]
      summary: 관리자 재분석 요청
      description: Summary/Analysis 조회 API와 분리된 비동기 Job 생성 API이다.
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ReanalyzeRequest'
      responses:
        '202':
          description: 재분석 Job 생성
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BatchJobResponse'
        '403':
          $ref: '#/components/responses/Forbidden'
        '409':
          $ref: '#/components/responses/Conflict'

  /api/admin/repositories/{repositoryId}/visibility:
    patch:
      tags: [Admin]
      summary: 레포지토리 카드 표시 상태 변경
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/RepositoryId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateRepositoryVisibilityRequest'
      responses:
        '200':
          description: 레포지토리 상세
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/RepositoryDetailResponse'
        '403':
          $ref: '#/components/responses/Forbidden'

  /api/admin/batch/jobs:
    get:
      tags: [BatchManagement]
      summary: 배치 Job 목록 조회
      security:
        - bearerAuth: []
      parameters:
        - name: jobType
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/BatchJobType'
        - name: status
          in: query
          required: false
          schema:
            $ref: '#/components/schemas/BatchJobStatus'
        - $ref: '#/components/parameters/Page'
        - $ref: '#/components/parameters/Size'
      responses:
        '200':
          description: 배치 Job 목록
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BatchJobPageResponse'
        '403':
          $ref: '#/components/responses/Forbidden'

  /api/admin/batch/jobs/{jobId}/retry:
    post:
      tags: [BatchManagement]
      summary: 배치 Job 재시도
      security:
        - bearerAuth: []
      parameters:
        - $ref: '#/components/parameters/JobId'
      requestBody:
        required: false
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/RetryBatchJobRequest'
      responses:
        '202':
          description: 재시도 Job 생성
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BatchJobResponse'
        '403':
          $ref: '#/components/responses/Forbidden'
        '409':
          $ref: '#/components/responses/Conflict'

components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      description: '[확인 필요] 로그인 사용자/관리자 API 인증 방식 후보'

  parameters:
    RepositoryId:
      name: repositoryId
      in: path
      required: true
      schema:
        type: string
    ReportId:
      name: reportId
      in: path
      required: true
      schema:
        type: string
    PostId:
      name: postId
      in: path
      required: true
      schema:
        type: string
    CommentId:
      name: commentId
      in: path
      required: true
      schema:
        type: string
    NotificationId:
      name: notificationId
      in: path
      required: true
      schema:
        type: string
    JobId:
      name: jobId
      in: path
      required: true
      schema:
        type: string
    RedirectUri:
      name: redirectUri
      in: query
      required: false
      schema:
        type: string
    Keyword:
      name: keyword
      in: query
      required: false
      schema:
        type: string
    Language:
      name: language
      in: query
      required: false
      schema:
        type: string
    Topic:
      name: topic
      in: query
      required: false
      schema:
        type: string
    Page:
      name: page
      in: query
      required: false
      schema:
        type: integer
        default: 0
        minimum: 0
    Size:
      name: size
      in: query
      required: false
      schema:
        type: integer
        default: 20
        minimum: 1
        maximum: 100
    Sort:
      name: sort
      in: query
      required: false
      schema:
        type: string

  responses:
    BadRequest:
      description: 잘못된 요청
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'
    Unauthorized:
      description: 인증 필요
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'
    Forbidden:
      description: 권한 없음
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'
    NotFound:
      description: 리소스 없음
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'
    Conflict:
      description: 중복 또는 상태 충돌
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'
    ValidationError:
      description: 유효성 검증 실패
      content:
        application/json:
          schema:
            $ref: '#/components/schemas/ErrorResponse'

  schemas:
    LocalizedText:
      type: object
      properties:
        ko:
          type: string
          nullable: true
        en:
          type: string
          nullable: true

    Role:
      type: string
      enum: [GUEST, USER, ADMIN]
    AgentType:
      type: string
      enum: [MCP, Skill, Eval, ToolUse, Framework, Other, Unknown]
    SummaryStatus:
      type: string
      enum: [completed, insufficient_context, failed]
    AnalysisStatus:
      type: string
      enum: [not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed]
    TrendBucketType:
      type: string
      enum: [trending, active, new, popular, community]
    ReportTargetType:
      type: string
      enum: [FREE_POST, REPOSITORY_POST, COMMENT, ANALYSIS, REPOSITORY_CARD, USER, SYSTEM]
    ReportReasonType:
      type: string
      enum: [ABUSE, SPAM, OFF_TOPIC, ANALYSIS_ERROR, EVIDENCE_SUGGESTION, OTHER]
    ReportStatus:
      type: string
      enum: [PENDING, REVIEWING, RESOLVED, REJECTED]
    BatchJobType:
      type: string
      enum: [COLLECT, SUMMARY, ANALYSIS, REPORT, REANALYSIS]
    BatchJobStatus:
      type: string
      enum: [QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, PARTIAL_SUCCESS]

    OAuthLoginResponse:
      type: object
      required: [authorizationUrl, state]
      properties:
        authorizationUrl:
          type: string
        state:
          type: string

    AuthSessionResponse:
      type: object
      required: [sessionMode, user]
      properties:
        sessionMode:
          type: string
          enum: [HEADER, COOKIE]
          description: '[확인 필요]'
        user:
          $ref: '#/components/schemas/UserResponse'

    UserResponse:
      type: object
      required: [userId, githubLogin, role, status, createdAt]
      properties:
        userId:
          type: string
        githubId:
          type: string
          nullable: true
        githubLogin:
          type: string
        displayName:
          type: string
          nullable: true
        avatarUrl:
          type: string
          nullable: true
        role:
          $ref: '#/components/schemas/Role'
        status:
          type: string
          enum: [ACTIVE, WITHDRAWN, SUSPENDED]
        createdAt:
          type: string
          format: date-time

    RepositoryListItem:
      type: object
      required: [repositoryId, fullName, githubUrl, topics, starsTotal, forksTotal, firstSeenAt, communitySummary]
      properties:
        repositoryId:
          type: string
        fullName:
          type: string
        githubUrl:
          type: string
        description:
          type: string
          nullable: true
        primaryLanguage:
          type: string
          nullable: true
        topics:
          type: array
          items:
            type: string
        agentType:
          $ref: '#/components/schemas/AgentType'
        starsTotal:
          type: integer
        forksTotal:
          type: integer
        stars7d:
          type: integer
          nullable: true
        commits30d:
          type: integer
          nullable: true
        pushedAt:
          type: string
          format: date-time
          nullable: true
        firstSeenAt:
          type: string
          format: date-time
        summaryStatus:
          $ref: '#/components/schemas/SummaryStatus'
        analysisStatus:
          $ref: '#/components/schemas/AnalysisStatus'
        oneLineSummary:
          $ref: '#/components/schemas/LocalizedText'
        riskLevel:
          type: string
          nullable: true
        communitySummary:
          $ref: '#/components/schemas/CommunitySummary'

    RepositoryDetailResponse:
      type: object
      properties:
        repositoryId:
          type: string
        githubRepoId:
          type: string
          nullable: true
        fullName:
          type: string
        githubUrl:
          type: string
        description:
          type: string
          nullable: true
        primaryLanguage:
          type: string
          nullable: true
        topics:
          type: array
          items:
            type: string
        visibilityStatus:
          type: string
          enum: [VISIBLE, HIDDEN, EXCLUDED]
        latestSnapshot:
          type: object
          nullable: true
        summary:
          $ref: '#/components/schemas/RepositorySummaryResponse'
        analysis:
          $ref: '#/components/schemas/RepositoryAnalysisResponse'
        communitySummary:
          $ref: '#/components/schemas/CommunitySummary'
        userState:
          type: object
          nullable: true
        firstCollectedAt:
          type: string
          format: date-time
        lastCollectedAt:
          type: string
          format: date-time
          nullable: true

    RepositorySummaryResponse:
      type: object
      required: [summaryId, repositoryId, snapshotId, status, targetUsers, summaryLimitations, stale]
      properties:
        summaryId:
          type: string
        repositoryId:
          type: string
        snapshotId:
          type: string
        status:
          $ref: '#/components/schemas/SummaryStatus'
        statusReason:
          type: string
          nullable: true
        oneLineSummary:
          $ref: '#/components/schemas/LocalizedText'
        readmeSummary:
          $ref: '#/components/schemas/LocalizedText'
        projectPurpose:
          $ref: '#/components/schemas/LocalizedText'
        targetUsers:
          type: array
          items:
            type: string
        possibleAgentRelevance:
          type: object
          nullable: true
        followupHints:
          type: object
          nullable: true
        summaryLimitations:
          type: array
          items:
            type: string
        generatedAt:
          type: string
          format: date-time
          nullable: true
        stale:
          type: boolean

    RepositoryAnalysisResponse:
      type: object
      required: [analysisId, repositoryId, snapshotId, status, claims, evidenceSignals, riskSignals, stale]
      properties:
        analysisId:
          type: string
        repositoryId:
          type: string
        snapshotId:
          type: string
        status:
          $ref: '#/components/schemas/AnalysisStatus'
        statusReason:
          type: string
          nullable: true
        agentType:
          $ref: '#/components/schemas/AgentType'
        techStackSummary:
          $ref: '#/components/schemas/LocalizedText'
        claims:
          type: array
          items:
            $ref: '#/components/schemas/AnalysisClaimDto'
        evidenceSignals:
          type: array
          items:
            $ref: '#/components/schemas/EvidenceSignalDto'
        riskSignals:
          type: array
          items:
            $ref: '#/components/schemas/RiskSignalDto'
        followUpGuide:
          $ref: '#/components/schemas/LocalizedText'
        analysisStartedAt:
          type: string
          format: date-time
          nullable: true
        analysisCompletedAt:
          type: string
          format: date-time
          nullable: true
        stale:
          type: boolean

    AnalysisClaimDto:
      type: object
      properties:
        claimId:
          type: string
        claimText:
          $ref: '#/components/schemas/LocalizedText'
        claimType:
          type: string
          nullable: true
        confidence:
          type: number
          nullable: true
        evidenceStatus:
          type: string
          nullable: true

    EvidenceSignalDto:
      type: object
      properties:
        evidenceId:
          type: string
        signalType:
          type: string
        path:
          type: string
          nullable: true
        summary:
          $ref: '#/components/schemas/LocalizedText'
        confidence:
          type: number
          nullable: true
        relatedClaimIds:
          type: array
          items:
            type: string

    RiskSignalDto:
      type: object
      properties:
        riskId:
          type: string
        riskType:
          type: string
        severity:
          type: string
          enum: [Critical, Major, Minor, Suggestion]
        summary:
          $ref: '#/components/schemas/LocalizedText'
        evidencePath:
          type: string
          nullable: true
        confidence:
          type: number
          nullable: true

    TrendBucketResponse:
      type: object
      properties:
        period:
          type: string
        bucket:
          $ref: '#/components/schemas/TrendBucketType'
        title:
          $ref: '#/components/schemas/LocalizedText'
        description:
          $ref: '#/components/schemas/LocalizedText'
        sort:
          type: string
        items:
          type: array
          items:
            $ref: '#/components/schemas/RepositoryListItem'

    TrendBucketsResponse:
      type: object
      properties:
        period:
          type: string
        buckets:
          type: array
          items:
            $ref: '#/components/schemas/TrendBucketResponse'

    ReportDocumentResponse:
      type: object
      properties:
        reportId:
          type: string
        periodType:
          type: string
          enum: [weekly, monthly]
        periodStart:
          type: string
          format: date
        periodEnd:
          type: string
          format: date
        title:
          $ref: '#/components/schemas/LocalizedText'
        body:
          $ref: '#/components/schemas/LocalizedText'
        highlightRepositories:
          type: array
          items:
            $ref: '#/components/schemas/RepositoryListItem'
        trendKeywords:
          type: array
          items:
            type: string
        status:
          type: string
          enum: [draft, published, archived]

    BookmarkResponse:
      type: object
      properties:
        bookmarkId:
          type: string
        repositoryId:
          type: string
        repository:
          $ref: '#/components/schemas/RepositoryListItem'
        bookmarked:
          type: boolean
        createdAt:
          type: string
          format: date-time

    NotificationResponse:
      type: object
      properties:
        notificationId:
          type: string
        repositoryId:
          type: string
          nullable: true
        type:
          type: string
          enum: [RELEASE, STAR_SURGE, REANALYSIS_COMPLETED, SYSTEM]
        title:
          $ref: '#/components/schemas/LocalizedText'
        body:
          $ref: '#/components/schemas/LocalizedText'
        readAt:
          type: string
          format: date-time
          nullable: true
        createdAt:
          type: string
          format: date-time

    CommunityPostResponse:
      type: object
      properties:
        postId:
          type: string
        boardType:
          type: string
          enum: [FREE, REPOSITORY]
        repositoryId:
          type: string
          nullable: true
        title:
          type: string
        body:
          type: string
        author:
          $ref: '#/components/schemas/UserResponse'
        status:
          type: string
          enum: [PUBLISHED, HIDDEN, DELETED]
        comments:
          type: array
          items:
            $ref: '#/components/schemas/CommentResponse'
        commentsCount:
          type: integer
        reactionsCount:
          type: integer
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
          nullable: true

    CommentResponse:
      type: object
      properties:
        commentId:
          type: string
        postId:
          type: string
        postType:
          type: string
          enum: [FREE, REPOSITORY]
        body:
          type: string
        author:
          $ref: '#/components/schemas/UserResponse'
        status:
          type: string
          enum: [PUBLISHED, HIDDEN, DELETED]
        reactionsCount:
          type: integer
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
          nullable: true

    ReportResponse:
      type: object
      properties:
        reportId:
          type: string
        targetType:
          $ref: '#/components/schemas/ReportTargetType'
        targetId:
          type: string
        reasonType:
          $ref: '#/components/schemas/ReportReasonType'
        description:
          type: string
          nullable: true
        status:
          $ref: '#/components/schemas/ReportStatus'
        createdAt:
          type: string
          format: date-time

    AdminReportResponse:
      allOf:
        - $ref: '#/components/schemas/ReportResponse'
        - type: object
          properties:
            reporter:
              $ref: '#/components/schemas/UserResponse'
            actionType:
              type: string
              nullable: true
              enum: [HIDE, DELETE, RESTORE, RESOLVE_REPORT, REQUEST_REANALYSIS, HIDE_REPOSITORY, UPDATE_STATUS]
            adminMemo:
              type: string
              nullable: true
            resolvedAt:
              type: string
              format: date-time
              nullable: true

    BatchJobResponse:
      type: object
      properties:
        jobId:
          type: string
        jobType:
          $ref: '#/components/schemas/BatchJobType'
        targetId:
          type: string
          nullable: true
        status:
          $ref: '#/components/schemas/BatchJobStatus'
        requestedBy:
          type: string
          nullable: true
        reason:
          type: string
          nullable: true
        startedAt:
          type: string
          format: date-time
          nullable: true
        completedAt:
          type: string
          format: date-time
          nullable: true
        errorMessage:
          type: string
          nullable: true

    ErrorResponse:
      type: object
      required: [error]
      properties:
        error:
          type: object
          required: [code, message]
          properties:
            code:
              type: string
            message:
              type: string
            details:
              type: object
              nullable: true

    PageResponse:
      type: object
      properties:
        items:
          type: array
          items:
            type: object
        page:
          type: integer
        size:
          type: integer
        totalElements:
          type: integer
        totalPages:
          type: integer
        hasNext:
          type: boolean

    RepositoryListPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/RepositoryListItem'
    ReportDocumentPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/ReportDocumentResponse'
    BookmarkPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/BookmarkResponse'
    NotificationPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/NotificationResponse'
    CommunityPostPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/CommunityPostResponse'
    AdminReportPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/AdminReportResponse'
    BatchJobPageResponse:
      allOf:
        - $ref: '#/components/schemas/PageResponse'
        - type: object
          properties:
            items:
              type: array
              items:
                $ref: '#/components/schemas/BatchJobResponse'

    RepositoryCompareRequest:
      type: object
      required: [repositoryIds]
      properties:
        repositoryIds:
          type: array
          minItems: 2
          maxItems: 2
          items:
            type: string
    RepositoryCompareResponse:
      type: object
      properties:
        items:
          type: array
          items:
            $ref: '#/components/schemas/RepositoryCompareItem'
    RepositoryCompareItem:
      type: object
      properties:
        repositoryId:
          type: string
        fullName:
          type: string
        agentType:
          $ref: '#/components/schemas/AgentType'
        claims:
          type: array
          items:
            type: string
        evidenceSignals:
          type: array
          items:
            type: string
        riskSignals:
          type: array
          items:
            type: string
        communitySummary:
          type: string
          nullable: true
    RepositorySuggestRequest:
      type: object
      required: [repositoryUrl]
      properties:
        repositoryUrl:
          type: string
        reason:
          type: string
          nullable: true
    RepositorySuggestResponse:
      type: object
      properties:
        suggestId:
          type: string
        status:
          type: string
          enum: [SUBMITTED, ACCEPTED, REJECTED, COLLECTED]
    AnalysisStatusResponse:
      type: object
      properties:
        repositoryId:
          type: string
        analysisId:
          type: string
          nullable: true
        status:
          $ref: '#/components/schemas/AnalysisStatus'
        statusReason:
          type: string
          nullable: true
        queuedAt:
          type: string
          format: date-time
          nullable: true
        startedAt:
          type: string
          format: date-time
          nullable: true
        completedAt:
          type: string
          format: date-time
          nullable: true
        stale:
          type: boolean
    CreateBookmarkRequest:
      type: object
      required: [repositoryId]
      properties:
        repositoryId:
          type: string
    UpdateReadStatusRequest:
      type: object
      required: [repositoryId, status]
      properties:
        repositoryId:
          type: string
        status:
          type: string
          enum: [UNREAD, READ, FOLLOW_UP]
    ReadStatusResponse:
      type: object
      properties:
        repositoryId:
          type: string
        status:
          type: string
          enum: [UNREAD, READ, FOLLOW_UP]
        readAt:
          type: string
          format: date-time
          nullable: true
    CreateCommunityPostRequest:
      type: object
      required: [boardType, title, body]
      properties:
        boardType:
          type: string
          enum: [FREE, REPOSITORY]
        repositoryId:
          type: string
          nullable: true
        title:
          type: string
        body:
          type: string
    UpdateCommunityPostRequest:
      type: object
      properties:
        title:
          type: string
        body:
          type: string
    CreateCommentRequest:
      type: object
      required: [body]
      properties:
        body:
          type: string
    UpdateCommentRequest:
      type: object
      required: [body]
      properties:
        body:
          type: string
    CreateReactionRequest:
      type: object
      required: [targetType, targetId, reactionType]
      properties:
        targetType:
          type: string
          enum: [FREE_POST, REPOSITORY_POST, COMMENT]
        targetId:
          type: string
        reactionType:
          type: string
          enum: [LIKE, HELPFUL, TRIED, INSIGHTFUL]
    ReactionResponse:
      type: object
      properties:
        targetType:
          type: string
        targetId:
          type: string
        reactionType:
          type: string
        active:
          type: boolean
    CreateReportRequest:
      type: object
      required: [targetType, targetId, reasonType]
      properties:
        targetType:
          $ref: '#/components/schemas/ReportTargetType'
        targetId:
          type: string
        reasonType:
          $ref: '#/components/schemas/ReportReasonType'
        description:
          type: string
          nullable: true
    UpdateAdminReportRequest:
      type: object
      required: [status]
      properties:
        status:
          $ref: '#/components/schemas/ReportStatus'
        actionType:
          type: string
          nullable: true
          enum: [HIDE, DELETE, RESTORE, RESOLVE_REPORT, REQUEST_REANALYSIS, HIDE_REPOSITORY, UPDATE_STATUS]
        adminMemo:
          type: string
          nullable: true
    ReanalyzeRequest:
      type: object
      required: [target, reason]
      properties:
        target:
          type: string
          enum: [SUMMARY, ANALYSIS, ALL]
        reason:
          type: string
        force:
          type: boolean
          default: false
    UpdateRepositoryVisibilityRequest:
      type: object
      required: [visibilityStatus, reason]
      properties:
        visibilityStatus:
          type: string
          enum: [VISIBLE, HIDDEN, EXCLUDED]
        reason:
          type: string
    RetryBatchJobRequest:
      type: object
      properties:
        reason:
          type: string
          nullable: true
    CommunitySummary:
      type: object
      properties:
        postsCount:
          type: integer
        commentsCount:
          type: integer
        bookmarksCount:
          type: integer
        reportsCount:
          type: integer


=== FILE: schema_draft.sql ===
-- AgentHub PostgreSQL DDL 초안
-- 상태: 초안이며 검토 필요
-- 전제: 기존 문서에서 DB가 최종 확정되지 않았으므로 PostgreSQL 채택 가정으로 작성한다.
-- 주의: updated_at 자동 갱신 trigger는 MVP 초안에서 제외한다. 애플리케이션 계층 또는 후속 migration에서 처리한다.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- =========================================================
-- 1. User / Auth
-- =========================================================

CREATE TABLE users (
    user_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    github_user_id bigint NOT NULL,
    github_login varchar(100) NOT NULL,
    display_name varchar(100),
    avatar_url text,
    profile_url text,
    role varchar(20) NOT NULL DEFAULT 'USER',
    status varchar(20) NOT NULL DEFAULT 'ACTIVE',
    last_login_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_users_github_user_id UNIQUE (github_user_id),
    CONSTRAINT uq_users_github_login UNIQUE (github_login),
    CONSTRAINT chk_users_role CHECK (role IN ('GUEST', 'USER', 'ADMIN')),
    CONSTRAINT chk_users_status CHECK (status IN ('ACTIVE', 'WITHDRAWN', 'SUSPENDED'))
);

CREATE TABLE user_auth_tokens (
    token_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    provider varchar(30) NOT NULL DEFAULT 'GITHUB',
    token_type varchar(30) NOT NULL,
    encrypted_token text NOT NULL,
    scopes text,
    expires_at timestamptz,
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_user_auth_tokens_provider CHECK (provider IN ('GITHUB')),
    CONSTRAINT chk_user_auth_tokens_type CHECK (token_type IN ('ACCESS', 'REFRESH'))
);

CREATE INDEX idx_user_auth_tokens_user ON user_auth_tokens(user_id);
CREATE UNIQUE INDEX uq_user_auth_tokens_active
    ON user_auth_tokens(user_id, provider, token_type)
    WHERE revoked_at IS NULL;

-- =========================================================
-- 2. Batch / Operation base table
-- repository_snapshots and change_events may reference this table.
-- =========================================================

CREATE TABLE collection_jobs (
    job_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    job_type varchar(50) NOT NULL,
    status varchar(30) NOT NULL DEFAULT 'QUEUED',
    trigger_type varchar(30) NOT NULL DEFAULT 'SCHEDULED',
    started_at timestamptz,
    ended_at timestamptz,
    total_count integer NOT NULL DEFAULT 0,
    success_count integer NOT NULL DEFAULT 0,
    failed_count integer NOT NULL DEFAULT 0,
    error_message text,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_collection_jobs_type CHECK (job_type IN (
        'COLLECT',
        'SUMMARY',
        'ANALYSIS',
        'REPORT',
        'REANALYSIS'
    )),
    CONSTRAINT chk_collection_jobs_status CHECK (status IN (
        'QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED', 'PARTIAL_SUCCESS'
    )),
    CONSTRAINT chk_collection_jobs_trigger CHECK (trigger_type IN ('SCHEDULED', 'MANUAL', 'RETRY')),
    CONSTRAINT chk_collection_jobs_counts CHECK (
        total_count >= 0 AND success_count >= 0 AND failed_count >= 0
    )
);

-- =========================================================
-- 3. Repository Dataset
-- =========================================================

CREATE TABLE repositories (
    repository_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    github_repo_id bigint NOT NULL,
    full_name varchar(255) NOT NULL,
    owner_name varchar(120) NOT NULL,
    repo_name varchar(120) NOT NULL,
    github_url text NOT NULL,
    description text,
    primary_language varchar(80),
    topics jsonb NOT NULL DEFAULT '[]'::jsonb,
    license_name varchar(120),
    homepage_url text,
    default_branch varchar(120),
    is_archived boolean NOT NULL DEFAULT false,
    is_fork boolean NOT NULL DEFAULT false,
    visibility_status varchar(20) NOT NULL DEFAULT 'VISIBLE',
    stars_total integer NOT NULL DEFAULT 0,
    stars_7d integer NOT NULL DEFAULT 0,
    forks_total integer NOT NULL DEFAULT 0,
    open_issues_count integer NOT NULL DEFAULT 0,
    watchers_count integer NOT NULL DEFAULT 0,
    run_reports_count integer NOT NULL DEFAULT 0,
    pushed_at timestamptz,
    github_created_at timestamptz,
    github_updated_at timestamptz,
    first_seen_at timestamptz NOT NULL DEFAULT now(),
    last_collected_at timestamptz,
    hidden_at timestamptz,
    hidden_reason text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_repositories_github_repo_id UNIQUE (github_repo_id),
    CONSTRAINT uq_repositories_full_name UNIQUE (full_name),
    CONSTRAINT chk_repositories_visibility CHECK (visibility_status IN ('VISIBLE', 'HIDDEN', 'EXCLUDED')),
    CONSTRAINT chk_repositories_counts CHECK (
        stars_total >= 0 AND forks_total >= 0 AND open_issues_count >= 0 AND watchers_count >= 0 AND run_reports_count >= 0
    )
);

CREATE TABLE repository_snapshots (
    snapshot_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    collection_job_id uuid REFERENCES collection_jobs(job_id) ON DELETE SET NULL,
    stars integer NOT NULL DEFAULT 0,
    forks integer NOT NULL DEFAULT 0,
    open_issues integer NOT NULL DEFAULT 0,
    watchers integer NOT NULL DEFAULT 0,
    commits_30d integer,
    releases_count integer,
    latest_release_tag varchar(255),
    latest_release_published_at timestamptz,
    pushed_at timestamptz,
    github_updated_at timestamptz,
    captured_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_repository_snapshots_counts CHECK (
        stars >= 0 AND forks >= 0 AND open_issues >= 0 AND watchers >= 0
        AND (commits_30d IS NULL OR commits_30d >= 0)
        AND (releases_count IS NULL OR releases_count >= 0)
    )
);

CREATE TABLE repository_files (
    file_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    path text NOT NULL,
    file_role varchar(30) NOT NULL DEFAULT 'OTHER',
    file_type varchar(80),
    content_hash varchar(128),
    byte_size integer,
    content_excerpt text,
    raw_storage_uri text,
    collected_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_repository_files_role CHECK (file_role IN ('README', 'MANIFEST', 'CONFIG', 'SKILL', 'DOC', 'OTHER')),
    CONSTRAINT chk_repository_files_byte_size CHECK (byte_size IS NULL OR byte_size >= 0)
);

-- =========================================================
-- 4. Summary / Analysis
-- =========================================================

CREATE TABLE repository_summaries (
    summary_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    status varchar(40) NOT NULL,
    one_line_summary jsonb,
    readme_summary jsonb,
    project_purpose jsonb,
    target_users jsonb NOT NULL DEFAULT '[]'::jsonb,
    possible_agent_relevance jsonb,
    followup_hints jsonb,
    summary_limitations jsonb,
    model_name varchar(120),
    prompt_version varchar(80),
    generated_at timestamptz,
    error_message text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_repository_summaries_repo_snapshot UNIQUE (repository_id, snapshot_id),
    CONSTRAINT chk_repository_summaries_status CHECK (status IN ('completed', 'insufficient_context', 'failed'))
);

CREATE TABLE repository_analyses (
    analysis_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid NOT NULL REFERENCES repository_snapshots(snapshot_id) ON DELETE CASCADE,
    status varchar(40) NOT NULL DEFAULT 'not_requested',
    agent_type varchar(30) NOT NULL DEFAULT 'Unknown',
    classification_confidence numeric(4,3),
    tech_stack_summary jsonb,
    follow_up_guide jsonb,
    analysis_limitations jsonb,
    model_name varchar(120),
    prompt_version varchar(80),
    analysis_started_at timestamptz,
    analysis_completed_at timestamptz,
    error_message text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_repository_analyses_repo_snapshot UNIQUE (repository_id, snapshot_id),
    CONSTRAINT chk_repository_analyses_status CHECK (status IN (
        'not_requested',
        'queued',
        'running',
        'completed',
        'insufficient_evidence',
        'uncertain_classification',
        'failed',
        'reanalysis_needed'
    )),
    CONSTRAINT chk_repository_analyses_agent_type CHECK (agent_type IN (
        'MCP', 'Skill', 'Eval', 'ToolUse', 'Framework', 'Other', 'Unknown'
    )),
    CONSTRAINT chk_repository_analyses_confidence CHECK (
        classification_confidence IS NULL OR classification_confidence BETWEEN 0 AND 1
    )
);

CREATE TABLE analysis_claims (
    claim_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    claim_text text NOT NULL,
    claim_source_path text,
    evidence_status varchar(30) NOT NULL DEFAULT 'unknown',
    confidence numeric(4,3),
    position integer,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_analysis_claims_evidence_status CHECK (
        evidence_status IN ('supported', 'partially_supported', 'unsupported', 'unknown')
    ),
    CONSTRAINT chk_analysis_claims_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
    CONSTRAINT chk_analysis_claims_position CHECK (position IS NULL OR position >= 0)
);

CREATE TABLE evidence_signals (
    evidence_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    claim_id uuid REFERENCES analysis_claims(claim_id) ON DELETE SET NULL,
    signal_type varchar(80) NOT NULL,
    path text,
    summary jsonb,
    confidence numeric(4,3),
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_evidence_signals_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1)
);

CREATE TABLE risk_signals (
    risk_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id uuid NOT NULL REFERENCES repository_analyses(analysis_id) ON DELETE CASCADE,
    risk_type varchar(80) NOT NULL,
    summary jsonb,
    severity varchar(20) NOT NULL DEFAULT 'Suggestion',
    evidence_path text,
    confidence numeric(4,3),
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_risk_signals_severity CHECK (severity IN ('Critical', 'Major', 'Minor', 'Suggestion')),
    CONSTRAINT chk_risk_signals_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1)
);

-- =========================================================
-- 5. Trend / Report
-- =========================================================

CREATE TABLE reports_documents (
    report_doc_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    period_type varchar(20) NOT NULL,
    period_start date NOT NULL,
    period_end date NOT NULL,
    title jsonb NOT NULL,
    body jsonb NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'DRAFT',
    generated_at timestamptz,
    published_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_reports_documents_period UNIQUE (period_type, period_start, period_end),
    CONSTRAINT chk_reports_documents_period_type CHECK (period_type IN ('WEEKLY', 'MONTHLY')),
    CONSTRAINT chk_reports_documents_status CHECK (status IN ('DRAFT', 'PUBLISHED', 'ARCHIVED', 'HIDDEN')),
    CONSTRAINT chk_reports_documents_period CHECK (period_start <= period_end)
);

-- =========================================================
-- 6. Interest / Notification
-- =========================================================

CREATE TABLE bookmarks (
    bookmark_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_bookmarks_user_repository UNIQUE (user_id, repository_id)
);

CREATE TABLE read_statuses (
    read_status_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    status varchar(20) NOT NULL DEFAULT 'READ',
    read_at timestamptz,
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_read_statuses_user_repository UNIQUE (user_id, repository_id),
    CONSTRAINT chk_read_statuses_status CHECK (status IN ('READ', 'UNREAD', 'FOLLOW_UP'))
);

CREATE TABLE notifications (
    notification_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    repository_id uuid REFERENCES repositories(repository_id) ON DELETE SET NULL,
    type varchar(40) NOT NULL,
    title jsonb NOT NULL,
    body jsonb,
    target_url text,
    is_read boolean NOT NULL DEFAULT false,
    read_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_notifications_type CHECK (type IN (
        'RELEASE',
        'STAR_SURGE',
        'REANALYSIS_COMPLETED',
        'SYSTEM'
    ))
);

-- =========================================================
-- 7. Community
-- =========================================================

CREATE TABLE free_posts (
    post_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    title varchar(300) NOT NULL,
    body text NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PUBLISHED',
    view_count integer NOT NULL DEFAULT 0,
    hidden_at timestamptz,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_free_posts_status CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED')),
    CONSTRAINT chk_free_posts_view_count CHECK (view_count >= 0)
);

CREATE TABLE repository_posts (
    post_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    title varchar(300) NOT NULL,
    body text NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PUBLISHED',
    view_count integer NOT NULL DEFAULT 0,
    hidden_at timestamptz,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_repository_posts_status CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED')),
    CONSTRAINT chk_repository_posts_view_count CHECK (view_count >= 0)
);

CREATE TABLE comments (
    comment_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    post_type varchar(20) NOT NULL,
    post_id uuid NOT NULL,
    parent_comment_id uuid REFERENCES comments(comment_id) ON DELETE SET NULL,
    body text NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PUBLISHED',
    hidden_at timestamptz,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_comments_post_type CHECK (post_type IN ('FREE', 'REPOSITORY')),
    CONSTRAINT chk_comments_status CHECK (status IN ('PUBLISHED', 'HIDDEN', 'DELETED'))
    -- post_type + post_id is a polymorphic reference to free_posts or repository_posts.
    -- Strict FK enforcement requires either separate comment tables or application-level validation.
);

CREATE TABLE reactions (
    reaction_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    target_type varchar(30) NOT NULL,
    target_id uuid NOT NULL,
    reaction_type varchar(30) NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT uq_reactions_user_target_type_id_type UNIQUE (user_id, target_type, target_id, reaction_type),
    CONSTRAINT chk_reactions_target_type CHECK (target_type IN ('FREE_POST', 'REPOSITORY_POST', 'COMMENT')),
    CONSTRAINT chk_reactions_type CHECK (reaction_type IN ('LIKE', 'HELPFUL', 'TRIED', 'INSIGHTFUL'))
    -- target_type + target_id is a polymorphic reference. Enforce target existence in application layer for MVP.
);

-- =========================================================
-- 8. Report / Admin
-- =========================================================

CREATE TABLE reports (
    report_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    reporter_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    target_type varchar(40) NOT NULL,
    target_id uuid,
    reason_type varchar(40) NOT NULL,
    description text,
    status varchar(20) NOT NULL DEFAULT 'PENDING',
    handled_by uuid REFERENCES users(user_id) ON DELETE SET NULL,
    handled_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_reports_target_type CHECK (target_type IN (
        'FREE_POST', 'REPOSITORY_POST', 'COMMENT', 'ANALYSIS', 'REPOSITORY_CARD', 'USER', 'SYSTEM'
    )),
    CONSTRAINT chk_reports_reason_type CHECK (reason_type IN (
        'SPAM',
        'ABUSE',
        'OFF_TOPIC',
        'ANALYSIS_ERROR',
        'EVIDENCE_SUGGESTION',
        'OTHER'
    )),
    CONSTRAINT chk_reports_status CHECK (status IN ('PENDING', 'REVIEWING', 'RESOLVED', 'REJECTED'))
);

CREATE TABLE admin_action_logs (
    log_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    admin_id uuid REFERENCES users(user_id) ON DELETE SET NULL,
    report_id uuid REFERENCES reports(report_id) ON DELETE SET NULL,
    action_type varchar(40) NOT NULL,
    target_type varchar(40) NOT NULL,
    target_id uuid,
    reason text,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_admin_action_logs_action_type CHECK (action_type IN (
        'HIDE', 'DELETE', 'RESTORE', 'RESOLVE_REPORT', 'REQUEST_REANALYSIS', 'HIDE_REPOSITORY', 'UPDATE_STATUS'
    ))
);

-- =========================================================
-- 9. Change Events
-- =========================================================

CREATE TABLE change_events (
    event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repository_id uuid NOT NULL REFERENCES repositories(repository_id) ON DELETE CASCADE,
    snapshot_id uuid REFERENCES repository_snapshots(snapshot_id) ON DELETE SET NULL,
    collection_job_id uuid REFERENCES collection_jobs(job_id) ON DELETE SET NULL,
    event_type varchar(50) NOT NULL,
    before_value jsonb,
    after_value jsonb,
    detected_at timestamptz NOT NULL DEFAULT now(),
    processed_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT chk_change_events_type CHECK (event_type IN (
        'NEW_REPOSITORY',
        'RELEASE_CREATED',
        'STAR_SPIKE',
        'METADATA_CHANGED',
        'PUSHED',
        'REANALYSIS_NEEDED'
    ))
);

-- =========================================================
-- 10. Indexes
-- =========================================================

-- repositories: list/search/filter
CREATE INDEX idx_repositories_language_visible
    ON repositories(primary_language, visibility_status);

CREATE INDEX idx_repositories_topics_gin
    ON repositories USING gin (topics jsonb_path_ops);

CREATE INDEX idx_repositories_full_name_trgm
    ON repositories USING gin (full_name gin_trgm_ops);

CREATE INDEX idx_repositories_description_trgm
    ON repositories USING gin (description gin_trgm_ops)
    WHERE description IS NOT NULL;

CREATE INDEX idx_repositories_first_seen
    ON repositories(first_seen_at DESC);

CREATE INDEX idx_repositories_stars
    ON repositories(stars_total DESC);

CREATE INDEX idx_repositories_stars_7d
    ON repositories(stars_7d DESC);

CREATE INDEX idx_repositories_pushed
    ON repositories(pushed_at DESC NULLS LAST);

CREATE INDEX idx_repositories_visible_recent
    ON repositories(visibility_status, first_seen_at DESC);

-- repository_snapshots: latest snapshot and trend candidates
CREATE INDEX idx_snapshots_repo_captured
    ON repository_snapshots(repository_id, captured_at DESC);

CREATE INDEX idx_snapshots_stars_captured
    ON repository_snapshots(captured_at DESC, stars DESC);

CREATE INDEX idx_snapshots_collection_job
    ON repository_snapshots(collection_job_id);

-- repository_files: analysis input lookup
CREATE INDEX idx_repository_files_repo_path
    ON repository_files(repository_id, path);

CREATE INDEX idx_repository_files_snapshot_role
    ON repository_files(snapshot_id, file_role);

CREATE INDEX idx_repository_files_hash
    ON repository_files(content_hash)
    WHERE content_hash IS NOT NULL;

-- summaries: latest summary
CREATE INDEX idx_summaries_repo_generated
    ON repository_summaries(repository_id, generated_at DESC NULLS LAST);

CREATE INDEX idx_summaries_completed
    ON repository_summaries(repository_id, generated_at DESC NULLS LAST)
    WHERE status = 'completed';

CREATE INDEX idx_summaries_snapshot
    ON repository_summaries(snapshot_id);

-- analyses: latest analysis and queue state
CREATE INDEX idx_analyses_repo_completed
    ON repository_analyses(repository_id, analysis_completed_at DESC NULLS LAST);

CREATE INDEX idx_analyses_status
    ON repository_analyses(status, created_at);

CREATE INDEX idx_analyses_snapshot
    ON repository_analyses(snapshot_id);

CREATE INDEX idx_analyses_agent_type
    ON repository_analyses(agent_type, status);

-- claims/evidence/risk
CREATE INDEX idx_claims_analysis
    ON analysis_claims(analysis_id, position);

CREATE INDEX idx_evidence_analysis
    ON evidence_signals(analysis_id);

CREATE INDEX idx_evidence_claim
    ON evidence_signals(claim_id)
    WHERE claim_id IS NOT NULL;

CREATE INDEX idx_risk_analysis
    ON risk_signals(analysis_id, severity);

-- reports_documents
CREATE INDEX idx_reports_documents_period
    ON reports_documents(period_type, period_start DESC);

CREATE INDEX idx_reports_documents_published
    ON reports_documents(period_type, published_at DESC)
    WHERE status = 'PUBLISHED';

-- interest/notification
CREATE INDEX idx_bookmarks_user_created
    ON bookmarks(user_id, created_at DESC);

CREATE INDEX idx_bookmarks_repository
    ON bookmarks(repository_id);

CREATE INDEX idx_read_statuses_user
    ON read_statuses(user_id, updated_at DESC);

CREATE INDEX idx_notifications_user_created
    ON notifications(user_id, created_at DESC);

CREATE INDEX idx_notifications_user_unread
    ON notifications(user_id, created_at DESC)
    WHERE is_read = false;

CREATE INDEX idx_notifications_repository
    ON notifications(repository_id)
    WHERE repository_id IS NOT NULL;

-- community
CREATE INDEX idx_free_posts_status_created
    ON free_posts(status, created_at DESC);

CREATE INDEX idx_free_posts_user_created
    ON free_posts(user_id, created_at DESC)
    WHERE user_id IS NOT NULL;

CREATE INDEX idx_repository_posts_repo_created
    ON repository_posts(repository_id, status, created_at DESC);

CREATE INDEX idx_repository_posts_user_created
    ON repository_posts(user_id, created_at DESC)
    WHERE user_id IS NOT NULL;

CREATE INDEX idx_comments_post
    ON comments(post_type, post_id, created_at);

CREATE INDEX idx_comments_user_created
    ON comments(user_id, created_at DESC)
    WHERE user_id IS NOT NULL;

CREATE INDEX idx_reactions_target
    ON reactions(target_type, target_id);

-- report/admin
CREATE INDEX idx_reports_status_created
    ON reports(status, created_at DESC);

CREATE INDEX idx_reports_target
    ON reports(target_type, target_id);

CREATE INDEX idx_reports_reporter
    ON reports(reporter_id, created_at DESC)
    WHERE reporter_id IS NOT NULL;

CREATE INDEX idx_admin_logs_target
    ON admin_action_logs(target_type, target_id, created_at DESC);

CREATE INDEX idx_admin_logs_report
    ON admin_action_logs(report_id)
    WHERE report_id IS NOT NULL;

-- batch/operation
CREATE INDEX idx_collection_jobs_status
    ON collection_jobs(status, started_at DESC NULLS LAST);

CREATE INDEX idx_collection_jobs_type_created
    ON collection_jobs(job_type, created_at DESC);

CREATE INDEX idx_change_events_repo_detected
    ON change_events(repository_id, detected_at DESC);

CREATE INDEX idx_change_events_unprocessed
    ON change_events(event_type, detected_at)
    WHERE processed_at IS NULL;

CREATE INDEX idx_change_events_collection_job
    ON change_events(collection_job_id)
    WHERE collection_job_id IS NOT NULL;

-- =========================================================
-- 11. Notes
-- =========================================================

-- [확인 필요] PostgreSQL을 최종 DB로 확정할지 결정해야 한다.
-- [확인 필요] JPA/MyBatis 선택에 따라 일부 index/constraint 명명 규칙은 조정될 수 있다.
-- [확인 필요] repository_files.raw_storage_uri는 Object Storage 도입 여부에 따라 제거 또는 확정한다.
-- [확인 필요] comments/reactions/reports의 polymorphic target 구조는 MVP 단순화를 위한 선택이다.
--              엄격한 FK 무결성이 필요하면 대상별 테이블 분리를 검토한다.
-- [확인 필요] updated_at 자동 갱신은 trigger 또는 application layer 중 하나로 일관되게 처리한다.

