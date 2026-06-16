# Review Packet: run_20260616_002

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


=== FILE: AI_ANALYSIS_SPEC.md ===
# AgentHub AI 요약 및 분석 스펙

## 0. 문서 메타

| 항목 | 내용 |
|---|---|
| 문서명 | AgentHub AI 요약 및 분석 스펙 |
| 경로 | `artifacts/current/AI_ANALYSIS_SPEC.md` |
| 상태 | 초안 |
| 기준 문서 | `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `시스템설계서.md` |
| 작성 원칙 | 기존 문서의 결정과 충돌하지 않으며, 문서에 없는 내용은 `[추정]`, 결정이 필요한 내용은 `[확인 필요]`로 표시한다. |

---

## 1. 문서 목적

본 문서는 AgentHub의 **1차 Summary Service**와 **2차 Analysis Agent**가 어떤 입력을 받아 어떤 구조화 결과를 생성하고, 어떤 상태와 한계를 명시해야 하는지 정의하기 위한 AI 분석 스펙 문서이다.

이 문서는 다음 범위를 다룬다.

1. Summary Service와 Analysis Agent의 책임 분리
2. AI 요약/분석 파이프라인의 전체 흐름
3. Summary Service의 입력, 출력, 상태, 한계, 프롬프트 초안, JSON Schema 초안
4. Analysis Agent의 입력, 출력, 상태, 한계, 프롬프트 초안, JSON Schema 초안
5. API/UI에서 사용자에게 표시해야 하는 상태 및 불확실성 원칙
6. LLM 출력 품질을 확인하기 위한 평가 기준

MVP 단계의 AI 분석은 정적 입력 기반의 **대조**, **후보 진단**, **팔로우업 힌트** 수준으로 제한한다. 코드 실행, 런타임 추적, benchmark 실행, 모든 언어별 AST 분석, 취약점 판정, 성능 판정을 포함하지 않는다.

---

## 2. 전체 AI 분석 구조

AgentHub의 AI 분석은 수집 직후 동기 실행되는 **1차 Summary Service**와, 1차 요약 이후 백그라운드 큐에서 비동기로 실행되는 **2차 Analysis Agent**로 분리한다.

전체 흐름은 다음 순서를 기준으로 한다.

1. `RepositoryBatchJob - Collector Step`
2. `RepositoryBatchJob - Summary Step`
3. `Background Queue`
4. `Analysis Agent`
5. `repository_summaries` 저장
6. `repository_analyses` / `analysis_claims` / `evidence_signals` / `risk_signals` 저장
7. API/UI에서 상태 표시

```mermaid
flowchart TD
    GitHub[GitHub API] --> Collector[RepositoryBatchJob - Collector Step]

    Collector --> RepoMeta[repository metadata]
    Collector --> RepoFiles[README / 주요 설정 파일 / shallow file tree]
    Collector --> Snapshot[repository_snapshots]

    RepoMeta --> SummaryStep[RepositoryBatchJob - Summary Step]
    RepoFiles --> SummaryStep
    Snapshot --> SummaryStep

    SummaryStep --> SummaryDB[(repository_summaries)]
    SummaryStep --> Queue[Background Queue]

    Queue --> AnalysisAgent[Analysis Agent]
    RepoMeta --> AnalysisAgent
    RepoFiles --> AnalysisAgent
    Snapshot --> AnalysisAgent
    SummaryDB --> AnalysisAgent

    AnalysisAgent --> AnalysesDB[(repository_analyses)]
    AnalysisAgent --> ClaimsDB[(analysis_claims)]
    AnalysisAgent --> EvidenceDB[(evidence_signals)]
    AnalysisAgent --> RiskDB[(risk_signals)]

    SummaryDB --> API[API]
    AnalysesDB --> API
    ClaimsDB --> API
    EvidenceDB --> API
    RiskDB --> API

    API --> UI[API/UI 상태 표시]
```

### 2.1 책임 경계

| 구분 | 1차 Summary Service | 2차 Analysis Agent |
|---|---|---|
| 목적 | 레포지토리 개요를 빠르게 이해할 수 있는 요약 생성 | README Claim과 정적 파일/디렉토리/설정 신호를 대조해 팔로우업 지점 제공 |
| 실행 방식 | `RepositoryBatchJob`의 `Summary Step`에서 동기 실행 | 1차 요약 이후 `Background Queue`를 통해 비동기 실행 |
| 주요 입력 | metadata, README, topics, primary language, shallow file tree, stars/forks/pushed_at | Summary 결과, README Claim, 주요 파일 신호, shallow file tree, 설정 파일, snapshot |
| 주요 출력 | `repository_summaries` | `repository_analyses`, `analysis_claims`, `evidence_signals`, `risk_signals` |
| 사용자 가치 | “이 레포가 무엇인지” 빠르게 파악 | “어디를 더 확인해야 하는지” 파악 |
| MVP 한계 | 구현 근거 대조를 수행하지 않음 | 정적 신호 기반의 대조와 후보 진단으로 제한 |

---

## 3. 1차 Summary Service 책임

### 3.1 목적

Summary Service의 목적은 사용자가 레포지토리 상세 화면에 진입했을 때 다음 정보를 빠르게 파악할 수 있도록 **README와 메타데이터 중심 요약**을 생성하는 것이다.

- 레포지토리가 무엇을 하는 프로젝트인지
- README 기준 프로젝트 목적은 무엇인지
- 예상 대상 사용자는 누구인지
- AgentHub 관점에서 관심을 둘 만한 임시 힌트가 있는지
- 사용자가 다음에 어떤 파일, 디렉토리, 질문을 확인하면 좋은지
- 입력 부족 또는 요약 한계가 무엇인지

`possible_agent_relevance`는 최종 Agent 유형 분류가 아니라, README와 metadata만을 기준으로 한 **임시 연관성 힌트**이다. 품질 점수, 추천 순위, 프로덕션 적합성 점수로 사용하지 않으며 사용자 화면에서는 `Agent 관련 가능성` 또는 `Agent 관련 힌트`처럼 보수적인 표현으로 표시한다.

### 3.2 실행 시점

| 항목 | 내용 |
|---|---|
| 실행 위치 | `RepositoryBatchJob - Summary Step` |
| 실행 방식 | 수집 Step 완료 후 동기 실행 |
| 실행 단위 | repository + snapshot 기준 |
| 갱신 기준 | 최신 snapshot 기준으로 요약 생성 |
| 재요약 기준 | GitHub `updated_at` 또는 `repository_snapshots.snapshot_id`가 기존 Summary 기준과 달라진 경우 Stale Summary로 표시 후 재요약 대상 처리 |

### 3.3 입력 데이터

Summary Service의 입력은 Collector Step이 수집한 최소 정적 정보로 제한한다.

| 입력 | 설명 | 필수 여부 | 비고 |
|---|---|---:|---|
| repository metadata | full_name, description, github_url, created_at, updated_at 등 | 필수 | `[확인 필요]` 최종 필드 목록 |
| README text | README 본문 텍스트 | 조건부 필수 | README가 없거나 매우 짧으면 `insufficient_context` 가능 |
| topics | GitHub topics | 선택 | Agent/MCP/Skill/Eval 힌트로 사용 |
| primary language | GitHub primary language | 선택 | 기술 맥락 보조 |
| shallow file tree | 상위 디렉토리/파일 구조 | 선택 | follow-up hint 생성용. 구현 근거로 단정하지 않음 |
| stars/forks/pushed_at | 활동성 메타데이터 | 선택 | 관심도와 최신성 힌트로만 사용 |

입력 예시:

```json
{
  "repository": {
    "full_name": "example/agent-toolkit",
    "description": "A toolkit for building AI agent workflows",
    "primary_language": "Python",
    "topics": ["agent", "mcp", "langchain"],
    "stars": 1240,
    "forks": 180,
    "pushed_at": "2026-06-10T12:30:00Z"
  },
  "readme_text": "# Agent Toolkit\n...",
  "shallow_file_tree": [
    "README.md",
    "pyproject.toml",
    "src/agent_toolkit/",
    "examples/basic_agent.py"
  ]
}
```

### 3.4 출력 데이터

Summary Service는 `repository_summaries`에 저장 가능한 구조화 JSON을 생성한다.

| 출력 필드 | 설명 |
|---|---|
| `summary_status` | `completed`, `insufficient_context`, `failed` 중 하나 |
| `one_line_summary` | 한 줄 요약. 다국어 지원 대상 |
| `readme_summary` | README 기반 요약. 다국어 지원 대상 |
| `project_purpose` | 프로젝트 목적 요약. 다국어 지원 대상 |
| `target_users` | README 기준 예상 대상 사용자 목록 |
| `possible_agent_relevance` | AgentHub 관점의 임시 연관성 힌트 |
| `followup_hints` | 사용자가 다음에 확인할 파일, 디렉토리, 질문 힌트 |
| `summary_limitations` | 입력 부족, README 편향, 잘린 입력 등 요약 한계 |
| `generated_at` | 요약 생성 시각 |
| `error_message` | 실패 또는 입력 부족 원인 메시지 |

#### 3.4.1 필드별 최소 근거 기준

1차 요약은 README와 메타데이터에 근거한 빠른 이해를 돕는 결과이므로, 입력 근거보다 강한 표현을 생성하지 않는다.

| 필드/항목 | 최소 근거 | 근거 부족 시 처리 |
|---|---|---|
| `target_users` | README 또는 공식 문서에 대상 사용자가 명시됨 | 추론하지 않고 `summary_limitations.notes`에 기록 |
| Provider/Tool/MCP 지원 | README 명시, 설정 파일, adapter 경로 중 하나 이상 확인 | 지원 확정 표현을 쓰지 않고 `summary_limitations.missing_inputs` 또는 `notes`에 기록 |
| 설치 전제/지원 버전 | README, release note, package metadata에 명시 | 버전 미확인으로 표시 |
| `possible_agent_relevance` | README, topics, description, shallow file tree 중 Agent/MCP/Skill/Eval 관련 힌트 확인 | 품질 또는 추천 점수로 환산하지 않고 불확실성을 함께 표시 |

### 3.5 하지 않는 일

Summary Service는 다음을 수행하지 않는다.

- README Claim과 실제 파일/설정 신호의 상세 대조
- 최종 Agent 유형 분류
- Risk 후보 진단
- 기술 스택의 상세 식별
- 코드 실행, 테스트 실행, benchmark 실행
- 런타임 동작 추적
- 보안성, 성능, 운영 적합성에 대한 단정
- 커뮤니티 신호와 자동 요약 결과의 혼합

### 3.6 실패/입력 부족 처리

| 상황 | 상태 | 처리 방식 |
|---|---|---|
| README 없음 | `insufficient_context` | metadata와 topics만으로 제한적 요약 가능 여부를 판단하고, 한계를 `summary_limitations`에 명시 |
| README가 너무 짧음 | `insufficient_context` | 프로젝트 목적 또는 대상 사용자를 단정하지 않음 |
| LLM API 실패 | `failed` | `error_message` 저장, 재시도 또는 재요약 대상으로 관리 |
| JSON 파싱 실패 | `failed` | 원문 응답 저장 여부는 `[확인 필요]`, 재시도 대상 처리 |
| 입력 토큰 초과 | `insufficient_context` 또는 `failed` | 잘린 입력 범위를 `summary_limitations.truncated_inputs`에 명시 |

`insufficient_context` 상태에서도 최소한의 metadata 기반 힌트를 저장할지 여부는 `[확인 필요]`이다. MVP에서는 사용자 화면에 입력 부족 상태를 명확히 표시해야 한다.

### 3.7 모델 후보

| 용도 | 모델 후보 | 비고 |
|---|---|---|
| 1차 요약 기본 | GPT-4o mini 또는 비용 효율형 모델 `[확인 필요]` | 대량 요약 비용 절감 우선 |
| 1차 요약 보정 | GPT-4o 또는 상위 모델 `[확인 필요]` | 파싱 실패, 입력 복잡도 높은 경우 제한적으로 사용 |
| 2차 분석 기본 | GPT-4o / GPT-5.4 mini 하이브리드 후보 `[확인 필요]` | 기존 시스템설계서의 후보를 따르되 최종 Provider/모델명 확정 필요 |

모델명과 Provider는 외부 API 정책, 비용, structured output 안정성에 따라 변경될 수 있다.

### 3.8 비용 제한

| 항목 | 제한 방향 |
|---|---|
| 실행 단위 | repository + snapshot 기준으로 캐싱 |
| 중복 호출 방지 | 동일 snapshot에 대한 Summary 재생성 방지 |
| 입력 길이 제한 | README 최대 입력 토큰 수 `[확인 필요]` |
| 출력 길이 제한 | 한 줄 요약, README 요약, followup_hints 항목 수 제한 |
| 일일 쿼터 | 기존 설계의 일일 최대 분석 쿼터 100개 제한을 우선 고려. Summary/Analysis별 세부 배분은 `[확인 필요]` |
| 재시도 | 파싱 실패/일시 장애에 한해 제한 재시도. 재시도 횟수는 `[확인 필요]` |

---

## 4. 1차 Summary JSON Schema 초안

### 4.1 `possible_agent_relevance` 고정 형태

`possible_agent_relevance`는 다음 형태를 유지한다.

```json
{
  "level": "high | medium | low | unknown",
  "reason": "README/metadata 기준 AgentHub 연관성 힌트"
}
```

### 4.2 필드 정의

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `summary_status` | string enum | No | 요약 상태 | `completed` |
| `one_line_summary` | LocalizedText | Yes | 한 줄 요약 | `{ "ko": "AI Agent 워크플로우 도구", "en": "A toolkit for AI agent workflows." }` |
| `readme_summary` | LocalizedText | Yes | README 기반 요약 | `{ "ko": "...", "en": "..." }` |
| `project_purpose` | LocalizedText | Yes | 프로젝트 목적 | `{ "ko": "...", "en": "..." }` |
| `target_users` | string array | Yes | README 기준 대상 사용자 | `["AI agent developers", "backend developers"]` |
| `possible_agent_relevance` | object | No | AgentHub 연관성 임시 힌트 | `{ "level": "medium", "reason": "README에 tool-use 흐름이 언급됨" }` |
| `followup_hints` | object | Yes | 후속 확인 힌트 | `{ "files": ["examples/basic_agent.py"], "questions": ["tool 호출 구조는 어디에 있는가?"] }` |
| `summary_limitations` | object | Yes | 요약 한계 | `{ "missing_inputs": [], "notes": ["README 기준 요약"] }` |
| `generated_at` | string(date-time) | No | 생성 시각 | `2026-06-12T10:30:00Z` |
| `error_message` | string | Yes | 실패/입력 부족 메시지 | `README not found` |

### 4.3 JSON Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/repository-summary.schema.json",
  "title": "RepositorySummary",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "summary_status",
    "one_line_summary",
    "readme_summary",
    "project_purpose",
    "target_users",
    "possible_agent_relevance",
    "followup_hints",
    "summary_limitations",
    "generated_at",
    "error_message"
  ],
  "properties": {
    "summary_status": {
      "type": "string",
      "enum": ["completed", "insufficient_context", "failed"],
      "description": "Nullable: No. 1차 요약 상태.",
      "examples": ["completed"]
    },
    "one_line_summary": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 레포지토리를 한 문장으로 설명하는 요약. 다국어 지원 대상.",
      "examples": [
        { "ko": "AI Agent 워크플로우를 만들기 위한 도구 모음", "en": "A toolkit for building AI agent workflows." }
      ]
    },
    "readme_summary": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. README에 근거한 3~5문장 수준의 요약.",
      "examples": [
        { "ko": "README는 에이전트 워크플로우 실행기와 도구 등록 예제를 설명한다.", "en": "The README describes an agent workflow runner and tool registration examples." }
      ]
    },
    "project_purpose": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. README와 metadata 기준으로 파악한 프로젝트 목적.",
      "examples": [
        { "ko": "개발자가 에이전트 기반 작업 흐름을 빠르게 구성하도록 돕는다.", "en": "It helps developers compose agent-based workflows quickly." }
      ]
    },
    "target_users": {
      "anyOf": [
        {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 8
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. README 기준 예상 대상 사용자. 입력에서 알 수 없으면 null 또는 빈 배열을 사용한다.",
      "examples": [["AI agent developers", "workflow tool builders"]]
    },
    "possible_agent_relevance": {
      "type": "object",
      "additionalProperties": false,
      "required": ["level", "reason"],
      "description": "Nullable: No. README/metadata 기준 AgentHub 연관성 임시 힌트. 최종 Agent 유형 분류가 아니다.",
      "properties": {
        "level": {
          "type": "string",
          "enum": ["high", "medium", "low", "unknown"],
          "description": "Nullable: No. README/metadata만으로 판단한 관심도 힌트.",
          "examples": ["medium"]
        },
        "reason": {
          "type": "string",
          "description": "Nullable: No. level 판단 근거. README/metadata에 없는 내용을 단정하지 않는다.",
          "examples": ["README에 agent workflow와 tool registration이 언급되어 AgentHub 관점에서 관련성이 있다."]
        }
      },
      "examples": [
        {
          "level": "medium",
          "reason": "README에 agent workflow와 tool registration이 언급되어 AgentHub 관점에서 관련성이 있다."
        }
      ]
    },
    "followup_hints": {
      "anyOf": [
        { "$ref": "#/$defs/SummaryFollowupHints" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 사용자가 원본 레포지토리에서 다음으로 확인할 지점.",
      "examples": [
        {
          "files": ["examples/basic_agent.py", "src/agent_toolkit/tools.py"],
          "directories": ["examples/"],
          "questions": ["도구 호출 흐름은 어디에서 정의되는가?"],
          "keywords": ["agent", "tool", "workflow"]
        }
      ]
    },
    "summary_limitations": {
      "anyOf": [
        { "$ref": "#/$defs/SummaryLimitations" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 요약 결과의 입력상 한계와 주의점.",
      "examples": [
        {
          "missing_inputs": [],
          "truncated_inputs": ["README"],
          "notes": ["README 본문 일부만 사용되었으므로 상세 기능은 원본 확인 필요"]
        }
      ]
    },
    "generated_at": {
      "type": "string",
      "format": "date-time",
      "description": "Nullable: No. 요약 생성 시각.",
      "examples": ["2026-06-12T10:30:00Z"]
    },
    "error_message": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. failed 또는 insufficient_context 상태의 원인 메시지. completed인 경우 null.",
      "examples": [null, "README not found"]
    }
  },
  "$defs": {
    "LocalizedText": {
      "type": "object",
      "additionalProperties": false,
      "required": ["ko", "en"],
      "properties": {
        "ko": {
          "type": "string",
          "description": "한국어 텍스트.",
          "examples": ["AI Agent 워크플로우를 만들기 위한 도구 모음"]
        },
        "en": {
          "type": "string",
          "description": "English text.",
          "examples": ["A toolkit for building AI agent workflows."]
        }
      }
    },
    "SummaryFollowupHints": {
      "type": "object",
      "additionalProperties": false,
      "required": ["files", "directories", "questions", "keywords"],
      "properties": {
        "files": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "확인할 만한 파일 경로 후보.",
          "examples": [["examples/basic_agent.py"]]
        },
        "directories": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "확인할 만한 디렉토리 후보.",
          "examples": [["examples/", "src/"]]
        },
        "questions": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "사용자가 후속 탐색에서 던질 만한 질문.",
          "examples": [["tool 호출 구조는 어디에 정의되어 있는가?"]]
        },
        "keywords": {
          "type": "array",
          "items": { "type": "string" },
          "maxItems": 10,
          "description": "후속 탐색 키워드.",
          "examples": [["agent", "mcp", "tool-use"]]
        }
      }
    },
    "SummaryLimitations": {
      "type": "object",
      "additionalProperties": false,
      "required": ["missing_inputs", "truncated_inputs", "notes"],
      "properties": {
        "missing_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "누락된 입력 데이터 목록.",
          "examples": [["README"]]
        },
        "truncated_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "토큰 제한 등으로 일부만 사용한 입력 데이터 목록.",
          "examples": [["README"]]
        },
        "notes": {
          "type": "array",
          "items": { "type": "string" },
          "description": "요약 결과를 해석할 때의 주의사항.",
          "examples": [["README 기준 요약이며, 실제 구현 상세는 2차 분석에서 정적 신호와 대조한다."]]
        }
      }
    }
  }
}
```

---

## 5. 1차 Summary Prompt 초안

### 5.1 System Prompt 초안

```text
You are AgentHub Summary Service.

Your task is to summarize a GitHub repository using only the provided repository metadata, README text, topics, primary language, shallow file tree, and activity metadata.

You must produce structured JSON that matches the RepositorySummary schema.

Rules:
- Do not use external knowledge.
- Do not infer implementation details that are not visible from README, metadata, topics, or shallow file tree.
- Treat possible_agent_relevance as a temporary relevance hint, not a final Agent Engineering classification.
- The shallow file tree may be used for follow-up hints, but not as definitive implementation evidence.
- If README or key inputs are missing, set summary_status to insufficient_context and explain the limitation.
- If you cannot produce valid JSON, return failed with an error_message.
- Avoid overclaiming. Use cautious wording such as "README suggests", "metadata indicates", or "follow-up should check".
- Return JSON only. Do not include Markdown outside JSON.
```

### 5.2 User Prompt Template 초안

```text
Repository metadata:
{{repository_metadata_json}}

README text:
{{readme_text}}

Topics:
{{topics_json}}

Primary language:
{{primary_language}}

Shallow file tree:
{{shallow_file_tree_json}}

Activity metadata:
{{activity_metadata_json}}

Generate a RepositorySummary JSON object.

Output requirements:
- summary_status must be one of: completed, insufficient_context, failed.
- one_line_summary, readme_summary, and project_purpose must be provided as {"ko": "...", "en": "..."} when enough context exists.
- possible_agent_relevance must use this fixed shape:
  {
    "level": "high | medium | low | unknown",
    "reason": "README/metadata 기준 AgentHub 연관성 힌트"
  }
- followup_hints should focus on files, directories, questions, and keywords that help a developer decide whether to inspect the repository further.
- summary_limitations must clearly state missing inputs, truncated inputs, or README-only limitations.
```

---

## 6. 2차 Analysis Agent 책임

### 6.1 목적

Analysis Agent의 목적은 1차 Summary 이후 백그라운드에서 실행되어 README Claim과 정적 파일/디렉토리/설정 신호를 대조하고, 사용자가 팔로우업할 지점을 더 구체적으로 파악할 수 있도록 돕는 것이다.

MVP의 Analysis Agent는 다음을 제공한다.

- 정적 입력 기반 Agent 유형 후보
- README Claim 목록
- Claim별 정적 신호 대조 결과
- 기술 스택 요약 후보
- Risk 후보 진단
- 팔로우업 시작 가이드
- 분석 한계와 불확실성 상태

### 6.2 실행 시점

| 항목 | 내용 |
|---|---|
| 실행 위치 | Background Queue Worker |
| 트리거 | 1차 Summary 저장 이후 `snapshot_id` 기준 큐 인입 |
| 실행 방식 | 비동기 실행 |
| 입력 기준 | repository + snapshot + summary 기준 |
| 재분석 기준 | snapshot 변경, 관리자 재분석 요청, Analysis 실패 또는 `reanalysis_needed` 상태 |

### 6.3 입력 데이터

| 입력 | 설명 | 필수 여부 | 비고 |
|---|---|---:|---|
| repository metadata | 레포지토리 기본 정보 | 필수 | full_name, URL, description, primary_language 등 |
| repository snapshot | stars, forks, pushed_at, captured_at | 필수 | Stale 판단 기준 |
| Summary 결과 | 1차 요약 및 limitations | 필수 | Summary의 한계를 Analysis가 이어받음 |
| README text | Claim 추출 기준 | 조건부 필수 | 없으면 `insufficient_evidence` 가능 |
| shallow file tree | 디렉토리/파일 패턴 대조 | 필수에 가까움 | `[확인 필요]` 최소 depth |
| 주요 설정 파일 텍스트 | package.json, pyproject.toml, pom.xml 등 | 선택 | 기술 스택 후보 식별 |
| 주요 파일 신호 | `tools/`, `skills/`, `eval/`, `benchmarks/`, `mcp/` 등 | 선택 | evidence_signals 후보 |

### 6.4 출력 데이터

| 저장 위치 | 주요 필드 | 설명 |
|---|---|---|
| `repository_analyses` | `status`, `agent_type`, `tech_stack_summary`, `follow_up_guide`, `analysis_started_at`, `analysis_completed_at`, `error_message` | 분석 실행 단위의 대표 결과 |
| `analysis_claims` | `claim_text`, `confidence` | README에서 추출한 주요 주장 |
| `evidence_signals` | `signal_type`, `path`, `summary`, `confidence` | Claim과 연결 가능한 정적 신호 |
| `risk_signals` | `risk_type`, `summary`, `severity` | 유지보수, 문서 부족, activity 저하 등 Risk 후보 |

사용자 화면에서는 내부 필드명을 그대로 노출하지 않는다.

| 내부 필드 | 사용자 표시명 | 표시 원칙 |
|---|---|---|
| `analysis_claims` | README 주장 | README에서 추출한 주장임을 표시하고 구현 검증 완료로 표현하지 않는다. |
| `evidence_signals` | 관련 구현 근거 또는 구현 흔적 | 검증 완료 증거가 아니라 정적 입력에서 확인한 근거 후보로 표시한다. |
| `risk_signals` | 미확인·주의사항 | 확정 위험 판정이 아니라 추가 확인이 필요한 항목으로 표시한다. |
| `follow_up_guide` | 다음 확인 순서 | 분석 결과를 확정 결론으로 보완하기 위해 사용자가 확인할 파일, 문서, 질문을 안내한다. |

### 6.5 하지 않는 일

Analysis Agent는 다음을 수행하지 않는다.

- 전체 소스코드의 완전한 구조 분석
- 실제 실행, 테스트, benchmark 수행
- 런타임 trace 수집
- 모든 언어별 AST 분석
- 취약점 여부에 대한 확정 판정
- 성능, 확장성, 운영 안정성에 대한 단정
- 커뮤니티 피드백을 자동 분석 결과에 혼합

### 6.6 Analysis 상태

| 상태 | 의미 | UI 표시 방향 |
|---|---|---|
| `not_requested` | 분석 요청 전 | 상세 분석 대기 |
| `queued` | 큐에 등록됨 | 비동기 분석 대기 중 |
| `running` | 분석 실행 중 | 분석 진행 중 |
| `completed` | 분석 결과 생성 | 정적 신호 기반 분석 결과 표시 |
| `insufficient_evidence` | 정적 신호 부족 | 근거 신호가 부족함을 경고 |
| `uncertain_classification` | 대표 유형 분류가 불확실 | 분류 불확실 상태 표시 |
| `failed` | 실행 또는 파싱 실패 | 분석 실패 및 재분석 안내 |
| `reanalysis_needed` | snapshot 변경 등으로 기존 결과가 오래됨 | 새 업데이트 이후 미분석 경고 |

---

## 7. 2차 Analysis JSON Schema 초안

2차 Analysis Agent는 내부적으로 정규화되어 저장될 수 있으나, LLM 출력은 하나의 구조화 JSON으로 받은 뒤 다음 테이블에 분해 저장하는 방식을 우선 가정한다. `[추정]`

### 7.1 필드 정의

| 필드 | 타입 | Nullable | 설명 | 예시 |
|---|---|---:|---|---|
| `analysis_status` | string enum | No | 분석 상태 | `completed` |
| `agent_type` | string enum | Yes | MVP 단일 대표 유형 후보 | `mcp_server` |
| `tech_stack_summary` | LocalizedText | Yes | 기술 스택 요약 후보 | `{ "ko": "Python 기반", "en": "Python-based" }` |
| `analysis_claims` | array | Yes | README Claim 목록 | `[{ "claim_text": "Provides tool registration", "confidence": 0.72 }]` |
| `evidence_signals` | array | Yes | 정적 신호 목록 | `[{ "signal_type": "directory_pattern", "path": "tools/", "summary": "tool 관련 디렉토리" }]` |
| `risk_signals` | array | Yes | Risk 후보 목록 | `[{ "risk_type": "low_activity", "severity": "Minor" }]` |
| `follow_up_guide` | LocalizedText | Yes | 팔로우업 시작 가이드 | `{ "ko": "examples부터 확인", "en": "Start with examples" }` |
| `analysis_limitations` | object | Yes | 분석 한계 | `{ "missing_inputs": [], "notes": ["정적 신호 기준"] }` |
| `analysis_started_at` | string(date-time) | No | 분석 시작 시각 | `2026-06-12T10:35:00Z` |
| `analysis_completed_at` | string(date-time) | Yes | 분석 완료 시각 | `2026-06-12T10:36:00Z` |
| `error_message` | string | Yes | 실패 메시지 | `LLM response parse failed` |

### 7.2 JSON Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agenthub.local/schemas/repository-analysis.schema.json",
  "title": "RepositoryAnalysis",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "analysis_status",
    "agent_type",
    "tech_stack_summary",
    "analysis_claims",
    "evidence_signals",
    "risk_signals",
    "follow_up_guide",
    "analysis_limitations",
    "analysis_started_at",
    "analysis_completed_at",
    "error_message"
  ],
  "properties": {
    "analysis_status": {
      "type": "string",
      "enum": [
        "not_requested",
        "queued",
        "running",
        "completed",
        "insufficient_evidence",
        "uncertain_classification",
        "failed",
        "reanalysis_needed"
      ],
      "description": "Nullable: No. 2차 분석 상태.",
      "examples": ["completed"]
    },
    "agent_type": {
      "type": ["string", "null"],
      "enum": [
        "MCP",
        "Skill",
        "Eval",
        "ToolUse",
        "Framework",
        "Other",
        "Unknown",
        null
      ],
      "description": "Nullable: Yes. MVP 단일 대표 Agent 유형 후보. 유형 체계는 [확인 필요].",
      "examples": ["eval_harness"]
    },
    "tech_stack_summary": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 정적 설정 파일과 README 기준 기술 스택 요약 후보.",
      "examples": [
        { "ko": "Python 기반이며 pyproject.toml이 확인된다.", "en": "It appears Python-based and includes pyproject.toml." }
      ]
    },
    "analysis_claims": {
      "anyOf": [
        {
          "type": "array",
          "items": { "$ref": "#/$defs/AnalysisClaim" },
          "maxItems": 12
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. README에서 추출한 주요 Claim 목록.",
      "examples": [
        [
          {
            "claim_text": "Provides examples for building tool-using agents.",
            "source": "README",
            "confidence": 0.74,
            "evidence_signal_ids": ["ev-001"]
          }
        ]
      ]
    },
    "evidence_signals": {
      "anyOf": [
        {
          "type": "array",
          "items": { "$ref": "#/$defs/EvidenceSignal" },
          "maxItems": 30
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. Claim과 대조 가능한 정적 파일/디렉토리/설정 신호.",
      "examples": [
        [
          {
            "signal_id": "ev-001",
            "signal_type": "file_path",
            "path": "examples/basic_agent.py",
            "summary": "Example file name suggests a basic agent usage example.",
            "confidence": 0.68
          }
        ]
      ]
    },
    "risk_signals": {
      "anyOf": [
        {
          "type": "array",
          "items": { "$ref": "#/$defs/RiskSignal" },
          "maxItems": 12
        },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 정적 입력에서 보이는 Risk 후보. 확정 판정이 아니다.",
      "examples": [
        [
          {
            "risk_type": "low_activity",
            "summary": "pushed_at이 오래되어 유지보수 상태 확인이 필요하다.",
            "severity": "Minor",
            "evidence_signal_ids": []
          }
        ]
      ]
    },
    "follow_up_guide": {
      "anyOf": [
        { "$ref": "#/$defs/LocalizedText" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 사용자가 원본 레포지토리를 확인할 때의 시작 가이드.",
      "examples": [
        { "ko": "먼저 README의 Quickstart와 examples 디렉토리를 확인한다.", "en": "Start with the README Quickstart and the examples directory." }
      ]
    },
    "analysis_limitations": {
      "anyOf": [
        { "$ref": "#/$defs/AnalysisLimitations" },
        { "type": "null" }
      ],
      "description": "Nullable: Yes. 분석의 입력상 한계와 주의점.",
      "examples": [
        {
          "missing_inputs": ["full source tree"],
          "truncated_inputs": [],
          "notes": ["정적 파일명과 설정 파일 신호를 기준으로 한 후보 분석이다."]
        }
      ]
    },
    "analysis_started_at": {
      "type": "string",
      "format": "date-time",
      "description": "Nullable: No. 분석 시작 시각.",
      "examples": ["2026-06-12T10:35:00Z"]
    },
    "analysis_completed_at": {
      "type": ["string", "null"],
      "format": "date-time",
      "description": "Nullable: Yes. 분석 완료 시각. queued/running/failed 상태에서는 null 가능.",
      "examples": ["2026-06-12T10:36:00Z"]
    },
    "error_message": {
      "type": ["string", "null"],
      "description": "Nullable: Yes. failed 또는 insufficient_evidence 상태의 원인 메시지.",
      "examples": [null, "No README or file tree available"]
    }
  },
  "$defs": {
    "LocalizedText": {
      "type": "object",
      "additionalProperties": false,
      "required": ["ko", "en"],
      "properties": {
        "ko": { "type": "string", "examples": ["먼저 examples 디렉토리를 확인한다."] },
        "en": { "type": "string", "examples": ["Start with the examples directory."] }
      }
    },
    "AnalysisClaim": {
      "type": "object",
      "additionalProperties": false,
      "required": ["claim_text", "source", "confidence", "evidence_signal_ids"],
      "properties": {
        "claim_text": {
          "type": "string",
          "description": "README 또는 문서에서 추출한 Claim.",
          "examples": ["Provides a tool-use framework for agents."]
        },
        "source": {
          "type": "string",
          "description": "Claim의 출처. MVP에서는 README 중심.",
          "examples": ["README"]
        },
        "confidence": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "description": "LLM이 산출한 Claim 추출 신뢰도. 사용자에게 절대적 확률처럼 표시하지 않는다.",
          "examples": [0.74]
        },
        "evidence_signal_ids": {
          "type": "array",
          "items": { "type": "string" },
          "description": "연결되는 evidence_signals의 signal_id 목록. DB 저장 시 FK 구조로 변환 가능. [추정]",
          "examples": [["ev-001", "ev-002"]]
        }
      }
    },
    "EvidenceSignal": {
      "type": "object",
      "additionalProperties": false,
      "required": ["signal_id", "signal_type", "path", "summary", "confidence"],
      "properties": {
        "signal_id": {
          "type": "string",
          "description": "LLM 출력 내 임시 신호 ID. DB 저장 시 evidence_id로 대체 가능. [추정]",
          "examples": ["ev-001"]
        },
        "signal_type": {
          "type": "string",
          "enum": [
            "file_path",
            "directory_pattern",
            "config_file",
            "dependency",
            "topic",
            "metadata",
            "keyword",
            "other"
          ],
          "description": "정적 신호 유형. 세부 enum은 [확인 필요].",
          "examples": ["directory_pattern"]
        },
        "path": {
          "type": ["string", "null"],
          "description": "관련 파일 또는 디렉토리 경로. metadata/topic 기반 신호는 null 가능.",
          "examples": ["tools/"]
        },
        "summary": {
          "type": "string",
          "description": "신호 요약. 실제 동작 단정이 아니라 확인 가능한 정적 패턴 중심으로 작성.",
          "examples": ["tools/ directory suggests tool-related implementation may exist."]
        },
        "confidence": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "description": "정적 신호와 Claim의 관련성 신뢰도. 사용자에게 절대적 확률처럼 표시하지 않는다.",
          "examples": [0.68]
        }
      }
    },
    "RiskSignal": {
      "type": "object",
      "additionalProperties": false,
      "required": ["risk_type", "summary", "severity", "evidence_signal_ids"],
      "properties": {
        "risk_type": {
          "type": "string",
          "enum": [
            "low_activity",
            "archived_or_readonly",
            "missing_readme",
            "unclear_license",
            "deprecated_dependency_hint",
            "insufficient_examples",
            "unclear_scope",
            "other"
          ],
          "description": "Risk 후보 유형. 세부 기준은 [확인 필요].",
          "examples": ["low_activity"]
        },
        "summary": {
          "type": "string",
          "description": "Risk 후보 설명. 단정 표현을 피하고 후속 확인이 필요한 이유를 작성.",
          "examples": ["최근 pushed_at이 오래되어 유지보수 상태 확인이 필요하다."]
        },
        "severity": {
          "type": "string",
          "enum": ["Critical", "Major", "Minor", "Suggestion"],
          "description": "Risk 후보의 표시 우선순위. 심각도 기준은 [확인 필요].",
          "examples": ["Minor"]
        },
        "evidence_signal_ids": {
          "type": "array",
          "items": { "type": "string" },
          "description": "Risk 후보와 연결되는 evidence signal ID 목록.",
          "examples": [["ev-003"]]
        }
      }
    },
    "AnalysisLimitations": {
      "type": "object",
      "additionalProperties": false,
      "required": ["missing_inputs", "truncated_inputs", "notes"],
      "properties": {
        "missing_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "누락된 분석 입력.",
          "examples": [["README", "package manifest"]]
        },
        "truncated_inputs": {
          "type": "array",
          "items": { "type": "string" },
          "description": "일부만 사용한 입력.",
          "examples": [["README"]]
        },
        "notes": {
          "type": "array",
          "items": { "type": "string" },
          "description": "분석 해석 시 주의사항.",
          "examples": [["정적 파일/디렉토리 신호 기반 후보 분석이며 실제 실행 결과가 아니다."]]
        }
      }
    }
  }
}
```

---

## 8. 2차 Analysis Prompt 초안

### 8.1 System Prompt 초안

```text
You are AgentHub Analysis Agent.

Your task is to analyze a GitHub repository using only the provided repository metadata, README text, summary result, shallow file tree, and collected static file/config signals.

You must produce structured JSON that matches the RepositoryAnalysis schema.

Rules:
- Use only the provided inputs.
- Separate README claims from static evidence signals.
- Treat evidence_signals as static signals for developer follow-up, not as proof of runtime behavior.
- Do not claim that code execution, tests, benchmarks, runtime tracing, or security assessment has been performed.
- If static evidence is too weak, set analysis_status to insufficient_evidence.
- If the repository type cannot be classified confidently, set analysis_status to uncertain_classification or agent_type to unknown.
- Risk signals are candidate warnings only. Phrase them as follow-up items.
- Preserve the boundary between AI analysis results and community signals.
- Return JSON only. Do not include Markdown outside JSON.
```

### 8.2 User Prompt Template 초안

```text
Repository metadata:
{{repository_metadata_json}}

Repository snapshot:
{{repository_snapshot_json}}

Summary result:
{{repository_summary_json}}

README text:
{{readme_text}}

Shallow file tree:
{{shallow_file_tree_json}}

Collected static file/config signals:
{{static_signals_json}}

Generate a RepositoryAnalysis JSON object.

Required tasks:
1. Extract key README claims.
2. Identify static evidence signals that may help a developer follow up on each claim.
3. Suggest one MVP representative agent_type, or use unknown when unclear.
4. Summarize likely tech stack from README, metadata, and config files only.
5. Identify risk_signals as candidate follow-up warnings.
6. Generate a concise follow_up_guide in Korean and English.
7. Fill analysis_limitations with missing inputs, truncated inputs, and static-analysis limitations.

Output requirements:
- analysis_status must be one of: not_requested, queued, running, completed, insufficient_evidence, uncertain_classification, failed, reanalysis_needed.
- Do not include any facts that are not supported by the provided inputs.
- Do not merge user/community feedback into AI analysis.
```

---

## 9. API/UI 상태 표시 원칙

### 9.1 Summary 표시

| `summary_status` | UI 표시 방향 |
|---|---|
| `completed` | 한 줄 요약, README 요약, 프로젝트 목적, 대상 사용자, 연관성 힌트, 후속 확인 힌트 표시 |
| `insufficient_context` | 입력 부족 경고와 함께 제한적 정보 표시 |
| `failed` | 요약 실패 상태와 재요약 가능 여부 표시 |

### 9.2 Analysis 표시

| `analysis_status` | UI 표시 방향 |
|---|---|
| `not_requested` | 상세 분석 요청 전 또는 분석 대상 아님 |
| `queued` | 비동기 분석 대기 중 |
| `running` | 비동기 분석 진행 중 |
| `completed` | 정적 신호 기반 Claim 대조, Risk 후보, follow-up guide 표시 |
| `insufficient_evidence` | 정적 신호 부족 경고 표시 |
| `uncertain_classification` | 대표 유형 분류 불확실 표시 |
| `failed` | 분석 실패와 재분석 안내 표시 |
| `reanalysis_needed` | 새 snapshot 이후 기존 결과가 오래되었음을 표시 |

### 9.3 사용자 표현 원칙

사용자 화면에서는 다음 원칙을 따른다.

- “확정 결과”처럼 보이는 표현보다 “정적 신호”, “대조 결과”, “후속 확인 지점”, “후보” 표현을 우선 사용한다.
- Summary와 Analysis 결과를 커뮤니티 반응과 같은 점수로 합산하지 않는다.
- 오래된 snapshot 기준 결과는 Stale 상태로 표시한다.
- `summary_limitations`, `analysis_limitations`를 숨기지 않고 사용자에게 해석 경계로 제공한다.

---

## 10. 평가 기준 초안

AI 출력 품질은 모델 자체 점수가 아니라, 제품 목적에 맞는 구조화 결과가 생성되었는지를 기준으로 평가한다.

| 평가 항목 | 설명 | 측정 방식 `[추정]` |
|---|---|---|
| Schema 적합성 | JSON 파싱 및 필수 필드 충족 | 자동 JSON Schema 체크 |
| 입력 근거 일치 | README, metadata, file tree에 없는 내용을 단정하지 않는지 | 샘플 레포 수동 리뷰 + 규칙 기반 점검 |
| Summary/Analysis 책임 분리 | Summary가 Claim 대조나 Risk 후보 진단까지 수행하지 않는지 | 출력 필드 및 표현 점검 |
| 상태값 적절성 | 입력 부족, 실패, 불확실 상태를 올바르게 구분하는지 | 케이스별 golden sample 비교 |
| 과장 표현 억제 | 정적 신호 기반 결과를 확정처럼 표현하지 않는지 | 금지 표현/위험 표현 룰 체크 `[추정]` |
| 팔로우업 유용성 | 사용자가 다음에 볼 파일, 디렉토리, 질문을 얻을 수 있는지 | 수동 평가 rubric `[확인 필요]` |
| 다국어 일관성 | `ko`와 `en` 요약이 의미상 일치하는지 | 샘플 리뷰 `[확인 필요]` |
| 비용 효율 | snapshot 기준 중복 호출을 줄이고 입력/출력 길이를 제한하는지 | 호출 로그, 토큰 사용량 추적 `[확인 필요]` |

### 10.1 최소 테스트 케이스 후보

MVP에서는 다음 유형의 샘플 레포지토리로 회귀 테스트 세트를 구성한다. `[추정]`

1. README가 충분한 Agent Framework 레포지토리
2. README가 짧은 레포지토리
3. README가 없는 레포지토리
4. MCP Server로 보이는 레포지토리
5. Skill 또는 `SKILL.md` 기반 레포지토리
6. Eval/Harness 관련 레포지토리
7. Agent와 무관한 일반 자동화 레포지토리
8. 오래 업데이트되지 않은 레포지토리
9. shallow file tree만으로는 유형 판단이 어려운 레포지토리
10. README Claim은 강하지만 정적 파일 신호가 부족한 레포지토리

---

## 11. 결정 필요 항목

| 항목 | 현재 상태 | 결정 필요 내용 |
|---|---|---|
| 최종 LLM Provider/모델 | `[확인 필요]` | Summary/Analysis별 기본 모델, fallback 모델, structured output 지원 방식 |
| README 입력 토큰 제한 | `[확인 필요]` | 최대 입력 길이, 잘림 기준, 우선 포함 섹션 |
| shallow file tree depth | `[확인 필요]` | 1차 Summary와 2차 Analysis에서 사용할 파일 트리 깊이 |
| 주요 설정 파일 수집 범위 | `[확인 필요]` | `package.json`, `pyproject.toml`, `pom.xml`, `requirements.txt`, `Dockerfile` 등 |
| Agent 유형 enum | `[확인 필요]` | MVP 단일 대표 유형 목록과 향후 복수 유형 확장 방식 |
| Risk 후보 기준 | `[확인 필요]` | severity 기준, 사용자 표시 문구, 관리자 재분석 기준 |
| 일일 쿼터 배분 | `[확인 필요]` | Summary와 Analysis 사이의 일일 최대 처리량 분배 |
| 큐 구현 방식 | `[확인 필요]` | DB polling, Redis, MQ 등 구체 구현 |
| LLM 응답 원문 보관 여부 | `[확인 필요]` | 파싱 실패 디버깅용 원문 저장 정책 및 개인정보/토큰 비용 영향 |
| 다국어 저장 타입 | `[확인 필요]` | JSONB, TEXT JSON, 별도 컬럼 중 선택 |

---

## 12. MVP 한계 명시

MVP 단계의 AI 분석 결과는 AgentHub 사용자가 원본 레포지토리를 더 빠르게 탐색하기 위한 보조 정보이다.

따라서 다음 한계를 명확히 표시한다.

- README와 정적 파일/디렉토리 신호에 기반한다.
- 실제 실행 결과를 포함하지 않는다.
- benchmark 결과를 새로 생성하지 않는다.
- 성능, 안정성, 운영 적합성을 단정하지 않는다.
- Risk는 사용자가 추가로 확인해야 할 후보 신호이다.
- 커뮤니티의 실행 경험과 자동 분석 결과는 별도 영역으로 제공한다.

