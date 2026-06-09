# Fix Packet: run_20260610_001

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
    "sha256": "2b0846fc75b685b8a89703ac8b7be59b48c187a3d9e3da8c2eb2effad97b169a"
  },
  {
    "name": "요구사항정의서.md",
    "path": "artifacts/current/요구사항정의서.md",
    "sha256": "6ca87fa616b872d7d11a50aef9a0c04109ae90464b207cd1c95165c12c3519a5"
  },
  {
    "name": "유즈케이스.md",
    "path": "artifacts/current/유즈케이스.md",
    "sha256": "c9e69830c92bed5828b93749fed943eb5589cae84fe430eea06c3ea1388e3e09"
  },
  {
    "name": "시스템설계서.md",
    "path": "artifacts/current/시스템설계서.md",
    "sha256": "ea10ba2d3ef2a44a1144d3b70ff44e498e3813de4a8d968a86b7caebebc55209"
  }
]
```

## Fix Plan
# 수정 제안서: run_20260610_001

- **평가 기준 버전**: 0.9
- **수행 일시**: 2026-06-10T00:33:06+09:00

이 문서는 리뷰 이슈를 해결하기 위한 수정 제안과 변경 위험도를 기록합니다. 자동수정 가능한 항목과 사람 승인이 필요한 항목을 분리합니다.

## 수정 가이드라인 목록

### [fix_001] 모든 마크다운 문서 내의 Repository 관련 용어를 '레포지토리'로 통일
- **연결된 이슈 ID**: issue_001
- **변경 그룹 ID**: group_terminology
- **대상 산출물**: 공통
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 단순 용어 통일이며 시스템 로직이나 아키텍처, 제품 스펙에 미치는 영향이 없어 에이전트가 자동 수정할 수 있습니다.
- **제안하는 변경 방향**: 4종 문서 내의 '레포', 'repo' 텍스트를 모두 공식 표현인 '레포지토리'로 변경하고 영문 표기 시에는 'Repository'로 일원화합니다.
- **수정 예시 (Diff)**:
```diff
- - **프로젝트 개요**: AgentHub는 빠르게 변화하는 AI/Agent 기반 오픈소스를 쉽게 탐색하고 분석할 수 있도록 지원하는 GitHub 기반 트렌드 및 커뮤니티 플랫폼이다. 사용자는 트렌드 레포 탐색, 관심 레포 관리...
+ - **프로젝트 개요**: AgentHub는 빠르게 변화하는 AI/Agent 기반 오픈소스를 쉽게 탐색하고 분석할 수 있도록 지원하는 GitHub 기반 트렌드 및 커뮤니티 플랫폼이다. 사용자는 트렌드 레포지토리 탐색, 관심 레포지토리 관리...
- | F11 | 관심 관리      | 북마크 기능                   | 사용자는 관심 레포를 북마크할 수 있어야 한다. |
+ | F11 | 관심 관리      | 북마크 기능                   | 사용자는 관심 레포지토리를 북마크할 수 있어야 한다. |
- | F25 | 커뮤니티     | 사용자 repo 제보             | 로그인 사용자는 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보할 수 있어야 한다. |
+ | F25 | 커뮤니티     | 사용자 레포지토리 제보        | 로그인 사용자는 새로운 Agent 관련 레포지토리 수집 후보 URL을 제보할 수 있어야 한다. |
```
- **근거**: 기획 및 설계 문서의 통일성을 지향하고, 축약어 혼용으로 인한 사양 전달 방해 요소를 배제합니다.
- **기대 효과**: 설계 명세서의 신뢰도 및 일관성 확보, 팀 내 의사소통 명확화.
- **재검토 조건**: 전체 산출물 검색 시 본문 텍스트 내에 '레포', 'repo'(시스템 DB 컬럼명 및 API 엔드포인트명 제외) 키워드가 잔재하지 않을 것.

---

### [fix_002] 에이전트 상세 유형의 DB Enum 값(6종) 매핑 테이블 규칙 추가
- **연결된 이슈 ID**: issue_002
- **변경 그룹 ID**: group_agent_mapping
- **대상 산출물**: 시스템설계서 > 7.3 테이블 정의 및 7.1.1
- **수정 유형**: 추가
- **변경 위험도**: approval_required
- **영향 영역**: system_design | db
- **사람 승인 필요**: true
- **위험도 판단 근거**: 물리 DB 테이블 구조의 칼럼 분류 정책과 직접 결합되는 아키텍처 결정 사항이므로, 기획 및 아키텍트 개발자의 확인과 승인이 필수적입니다.
- **제안하는 변경 방향**: 시스템설계서 모듈 및 데이터 설계 장에 기획 상의 16개 유형이 DB Enum 값인 `MCP`, `Skill`, `Eval`, `ToolUse`, `Framework`, `Other` 6개 항목으로 매핑되는 룰셋 표를 명시합니다.
- **수정 예시 (Diff)**:
```diff
+ #### 7.1.3 에이전트 유형 매핑 정책
+ 기획상의 16가지 상세 에이전트 범위는 데이터베이스 `agent_type` 저장 시 다음과 같이 매핑된다.
+ - **MCP**: MCP Server, MCP Client
+ - **Skill**: Agent Skill, Claude Skill, `SKILL.md` 기반 프로젝트
+ - **Eval**: Eval Harness, Agent Benchmark
+ - **ToolUse**: Tool-use Framework
+ - **Framework**: AI Agent, Agent Framework, Coding Agent, Browser Agent, Multi-Agent System
+ - **Other**: Agent Observability / Tracing, Guardrail, Human-in-the-loop
```
- **근거**: 시스템정의서(기획)와 시스템설계서(기술) 간의 기능 분류가 모호하지 않도록 정합성을 확보합니다.
- **기대 효과**: 데이터 적재 로직 설계 시 개발자의 주관적 판단 배제 및 일관된 데이터 분류 보장.
- **재검토 조건**: 시스템설계서 데이터 설계 섹션에 에이전트 유형 매핑 기준 테이블이 누락 없이 신설될 것.

---

### [fix_003] 시스템정의서의 중복 표현, 조사 오타 교정 및 경어체를 평서체(~다.)로 통일
- **연결된 이슈 ID**: issue_003
- **변경 그룹 ID**: group_typo_style
- **대상 산출물**: 시스템정의서 > 7.1.1 & 8.3 & 5.3
- **수정 유형**: 명확화
- **변경 위험도**: auto_fix
- **영향 영역**: docs_only
- **사람 승인 필요**: false
- **위험도 판단 근거**: 단순 오타 수정 및 가독성 확보를 위한 문체 통일로, 시스템 구현 및 아키텍처에 아무런 영향이 없어 에이전트가 자동 수정할 수 있습니다.
- **제안하는 변경 방향**: L202의 중복 단어 제거, L255/257의 조사 교정, L124/130 등의 비일관적인 해요체 문장을 평서체(~다.)로 일괄 변환합니다.
- **수정 예시 (Diff)**:
```diff
- 본 문서에서 구현 근거는 “검증 완료된 증거”가 아니라, README Claim을 원본 repo에서 후속 확인할 수 있게 돕는 구조적·정적 신호를 의미한다. 따라서 사용자 화면에서는 가능한 한 **구현 근거**, **구현 근거**, **확인 가능한 패턴**처럼 검증 보장을 암시하지 않는 용어로 표현한다.
+ 본 문서에서 구현 근거는 “검증 완료된 증거”가 아니라, README Claim을 원본 repo에서 후속 확인할 수 있게 돕는 구조적·정적 신호를 의미한다. 따라서 사용자 화면에서는 가능한 한 **구현 근거**, **확인 가능한 패턴**처럼 검증 보장을 암시하지 않는 용어로 표현한다.

- AgentHub는 AI 분석 결과를 제공하는 기술 탐색이자, 개발자들이 repo에 대한 의견, 사용 경험, 보완 정보, 비교 관점을 함께 남기고 소통하는 커뮤니티 서비스입니다.
+ AgentHub는 AI 분석 결과를 제공하는 기술 탐색이자, 개발자들이 repo에 대한 의견, 사용 경험, 보완 정보, 비교 관점을 함께 남기고 소통하는 커뮤니티 서비스이다.

- 팔로우업 목록는 사용자가 이번 기간에 직접 확인해볼 만한 repo 또는 기술 흐름을 모아 보여주는 목록이다.
+ 팔로우업 목록은 사용자가 이번 기간에 직접 확인해볼 만한 repo 또는 기술 흐름을 모아 보여주는 목록이다.
```
- **근거**: 공식 기획 문서의 문법적 오류를 제거하고 통일된 어조를 구현합니다.
- **기대 효과**: 명세 가독성 및 문서 품질 향상.
- **재검토 조건**: 시스템정의서 내 지적된 라인의 오타와 문체가 모두 평서체로 올바르게 전환되었을 것.

---

### [fix_004] 테이블 정의 내 [확인 필요] 주석 제거 및 사양 확정
- **연결된 이슈 ID**: issue_004
- **변경 그룹 ID**: group_design_spec
- **대상 산출물**: 시스템설계서 > 7.3 테이블 정의
- **수정 유형**: 명확화
- **변경 위험도**: approval_required
- **영향 영역**: system_design | security | auth
- **사람 승인 필요**: true
- **위험도 판단 근거**: OAuth 사용자 토큰 저장 여부, 데이터 수집/보관 한도 등 데이터 보안 및 배치 스케줄러 정책에 영향을 주는 민감한 핵심 스펙이므로, 사람의 검증 및 승인이 필수적입니다.
- **제안하는 변경 방향**: 설계서 DB 테이블 비고란에 방치되어 있는 `[확인 필요]` 메모를 구체적이고 구현이 가능한 명세 사항으로 수정 및 확정합니다.
- **수정 예시 (Diff)**:
```diff
- |user_auth_tokens|사용자 OAuth 토큰 또는 세션 관련 정보|token_id, user_id, encrypted_token, token_type, expires_at|token_id|user_id|저장 여부 및 방식 `[확인 필요]`|
+ |user_auth_tokens|사용자 OAuth 토큰 또는 세션 관련 정보|token_id, user_id, encrypted_token, token_type, expires_at|token_id|user_id|사용자의 GitHub OAuth Refresh Token을 AES-256 양방향 암호화하여 DB에 보관. JWT 세션 토큰은 클라이언트 쿠키로 관리하며 DB 미저장.|

- |repository_files|README 및 주요 파일 신호|file_id, repository_id, path, file_type, content_hash, collected_at|file_id|repository_id|원문 저장 범위 `[확인 필요]`|
+ |repository_files|README 및 주요 파일 신호|file_id, repository_id, path, file_type, content_hash, collected_at|file_id|repository_id|분석 대상이 되는 README.md 및 주요 설정 파일(package.json, pyproject.toml 등)의 텍스트에 한해 원문 저장.|
```
- **근거**: 미확정된 스펙을 정리하여 개발 구현의 불확실성을 완전히 해소하고 일관된 기술 아키텍처를 강제합니다.
- **기대 효과**: 설계 명세서의 완성도 확보, 개발 혼선 차단.
- **재검토 조건**: 시스템설계서 테이블 정의 내 모든 '[확인 필요]' 주석이 제거되고 실제 사양으로 업데이트되었을 것.


## Structured Suggestions
```json
[
  {
    "id": "fix_001",
    "linked_issue_id": "issue_001",
    "target_artifact": "공통",
    "change_type": "명확화",
    "proposed_change": "모든 마크다운 문서 내의 Repository 관련 용어를 '레포지토리'로 통일",
    "example": "[수정 전]\n- F11: 관심 레포를 북마크할 수 있어야 한다.\n- F25: 사용자 repo 제보\n\n[수정 후]\n- F11: 관심 레포지토리를 북마크할 수 있어야 한다.\n- F25: 사용자 레포지토리 제보",
    "rationale": "비격식 축약어(레포) 및 소문자(repo) 혼용을 일괄 정리하여 공식 문서로서의 격식과 일관성 유지",
    "expected_effect": "개발자 및 기획자 간 소통 시 명칭 혼선 방지 및 UI 문구의 일관성 확보",
    "recheck_condition": "문서 4종 전체에서 테이블명이나 URL 외의 '레포', 'repo' 텍스트가 삭제되고 '레포지토리'로 대체되었는지 확인",
    "change_risk": "auto_fix",
    "change_group_id": "group_terminology",
    "risk_reason": "단순 명칭 통일이며 시스템 로직이나 아키텍처에 미치는 영향이 없음",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_002",
    "linked_issue_id": "issue_002",
    "target_artifact": "시스템설계서 > 7.3 테이블 정의 및 7.1.1",
    "change_type": "추가",
    "proposed_change": "에이전트 상세 유형의 DB Enum 값(6종) 매핑 테이블 규칙 추가",
    "example": "[수정 전]\n(매핑 규칙 없음)\n\n[수정 후]\n#### 7.1.3 에이전트 유형 매핑 정책\n기획상의 16가지 상세 에이전트 범위는 데이터베이스 `agent_type` 저장 시 다음과 같이 매핑된다.\n- **MCP**: MCP Server, MCP Client\n- **Skill**: Agent Skill, Claude Skill, `SKILL.md` 기반 프로젝트\n- **Eval**: Eval Harness, Agent Benchmark\n- **ToolUse**: Tool-use Framework\n- **Framework**: AI Agent, Agent Framework, Coding Agent, Browser Agent, Multi-Agent System\n- **Other**: Agent Observability / Tracing, Guardrail, Human-in-the-loop",
    "rationale": "기획서와 DB 설계 간의 매핑 규칙 유실을 해결하여 데이터 신뢰성과 정합성 보장",
    "expected_effect": "개발 시 에이전트 분류 저장 및 조회가 일관성 있게 구현됨",
    "recheck_condition": "시스템설계서에 에이전트 유형 매핑 테이블이 신설되었는지 확인",
    "change_risk": "approval_required",
    "change_group_id": "group_agent_mapping",
    "risk_reason": "데이터 모델 및 에이전트 분류 정책 결정 사항이므로 사람의 최종 승인이 필요함",
    "affected_areas": [
      "system_design",
      "db"
    ],
    "requires_human_approval": true
  },
  {
    "id": "fix_003",
    "linked_issue_id": "issue_003",
    "target_artifact": "시스템정의서 > 7.1.1 & 8.3 & 5.3",
    "change_type": "명확화",
    "proposed_change": "시스템정의서의 중복 표현, 조사 오타 교정 및 경어체를 평서체(~다.)로 통일",
    "example": "[수정 전]\n- L202: 가능한 한 구현 근거, 구현 근거, 확인 가능한 패턴처럼\n- L124: ...소통하는 커뮤니티 서비스입니다.\n- L255: 팔로우업 목록는\n\n[수정 후]\n- L202: 가능한 한 구현 근거, 확인 가능한 패턴처럼\n- L124: ...소통하는 커뮤니티 서비스이다.\n- L255: 팔로우업 목록은",
    "rationale": "단순 오타 교정 및 문서의 어조 일치성 확보",
    "expected_effect": "문서의 문학적 완성도 및 가독성 개선",
    "recheck_condition": "시스템정의서 내 명시된 줄들의 중복 표현, 조사 및 경어체 문장이 올바르게 교정되었는지 확인",
    "change_risk": "auto_fix",
    "change_group_id": "group_typo_style",
    "risk_reason": "시스템 개발 범위 및 동작 방식에 영향이 없는 단순 교정 작업임",
    "affected_areas": [
      "docs_only"
    ],
    "requires_human_approval": false
  },
  {
    "id": "fix_004",
    "linked_issue_id": "issue_004",
    "target_artifact": "시스템설계서 > 7.3 테이블 정의",
    "change_type": "명확화",
    "proposed_change": "테이블 정의 내 [확인 필요] 주석 제거 및 사양 확정",
    "example": "[수정 전]\n- user_auth_tokens 비고: 저장 여부 및 방식 [확인 필요]\n- repository_files 비고: 원문 저장 범위 [확인 필요]\n\n[수정 후]\n- user_auth_tokens 비고: 사용자의 GitHub OAuth Refresh Token을 양방향 암호화하여 DB에 보관. 세션 JWT 토큰은 쿠키로 관리하며 DB에 미저장.\n- repository_files 비고: 분석용 README.md 및 package.json/pyproject.toml 설정 파일 원문 텍스트 저장.",
    "rationale": "모호한 미확정 설계 요소를 구체적이고 구현 가능한 물리 사양으로 확정",
    "expected_effect": "개발자가 임의 구현하는 상황 방지 및 보안/가용성 정책 정합성 확보",
    "recheck_condition": "설계서 테이블 정의 내 '[확인 필요]' 주석이 모두 삭제되고 명확한 사양으로 기술되었는지 확인",
    "change_risk": "approval_required",
    "change_group_id": "group_design_spec",
    "risk_reason": "OAuth 보안 토큰 보관 범위, 수집 대상 한정 등 중요 시스템 및 보안 정책 결정이므로 사람의 승인 필요",
    "affected_areas": [
      "system_design",
      "security",
      "auth"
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
