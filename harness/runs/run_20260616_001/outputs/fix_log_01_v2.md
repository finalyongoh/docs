# Fix Log 01: run_20260616_001

- **수행 일시**: 2026-06-16
- **대상 packet**: `harness/runs/run_20260616_001/work/fix_packet.md`

## 자동 적용

### CG-AI-EXT-TERMS

- **제안 ID**: SUG-AI-EXT-001, SUG-AI-EXT-002
- **변경 위험도**: auto_fix
- **상태**: auto_applied
- **수정 파일**: `artifacts/current/AI_ANALYSIS_SPEC.md`
- **내용**:
  - `possible_agent_relevance`가 품질 점수, 추천 순위, 프로덕션 적합성 점수가 아님을 명시했다.
  - 사용자 화면 표시명을 `Agent 관련 가능성` 또는 `Agent 관련 힌트`로 제한했다.
  - `analysis_claims`, `evidence_signals`, `risk_signals`, `follow_up_guide`의 사용자 표시명 매핑 표를 추가했다.

### CG-AI-EXT-EVIDENCE

- **제안 ID**: SUG-AI-EXT-003
- **변경 위험도**: auto_fix
- **상태**: auto_applied
- **수정 파일**: `artifacts/current/AI_ANALYSIS_SPEC.md`
- **내용**:
  - `3.4.1 필드별 최소 근거 기준`을 추가했다.
  - `target_users`, Provider/Tool/MCP 지원, 설치 전제/지원 버전, `possible_agent_relevance`의 최소 근거와 근거 부족 시 처리를 명시했다.

### CG-AI-EXT-SCOPE

- **제안 ID**: SUG-AI-EXT-004
- **변경 위험도**: auto_fix
- **상태**: auto_applied
- **수정 파일**: `artifacts/current/MVP_SCOPE.md`
- **내용**:
  - 단일 프로젝트 품질 점수 제외
  - 단일 프로덕션 준비도 점수 제외
  - 정적 정보 기반 성능 등급 제외
  - 외부 점수 합산 종합 추천 점수 제외

## 승인 대기

### CG-AI-EXT-ISSUE-ANALYSIS

- **제안 ID**: SUG-AI-EXT-005
- **변경 위험도**: approval_required
- **상태**: approval_pending
- **보류 이유**: 최근 Issues/PR/Discussions 본문 분석 분리는 MVP 범위와 구현 비용에 영향을 준다.
- **결정 필요**: MVP에서 제외하고 후속 고급 분석으로 분리할지 승인 필요.

### CG-AI-EXT-EVAL

- **제안 ID**: SUG-AI-EXT-006
- **변경 위험도**: approval_required
- **상태**: approval_pending
- **보류 이유**: 초기 평가 표본과 사람 평가 절차는 운영 평가 방식과 비용 관리에 영향을 줄 수 있다.
- **결정 필요**: 초기 평가 표본 30~50개와 사람 평가 절차를 AI_ANALYSIS_SPEC.md에 승인 변경으로 추가할지 결정 필요.
