# AgentHub 문서 리뷰 하네스 작업 가이드

이 디렉터리는 AgentHub 산출물 문서를 반복 리뷰하고, 리뷰 결과와 사람의 판단을 추적하기 위한 **agent-led 문서 리뷰 하네스**입니다.

## 1. 핵심 원칙

- 하네스는 리뷰어가 아닙니다. 하네스는 run 장부, packet 생성기, 결과 기록기입니다.
- 리뷰 판단은 현재 에이전트가 `work/*_packet.md`를 읽고 수행합니다.
- 기본 흐름은 외부 API를 호출하지 않습니다.
- Gemini 같은 외부 provider는 `run-provider` 명령으로 명시 실행할 때만 사용합니다.
- 현재 작업 문서는 `artifacts/current/` 아래 10종 하위 디렉터리에 위치한 설계 문서들을 기준으로 합니다. root 문서는 새 workflow에서 수정하지 않습니다.
- 새 실행 결과는 `harness/runs/{run_id}/`에 불변 기록으로 남깁니다.
- 최종 resolved 확정, 오탐 확정, criteria/prompt/rule 변경 승인은 사람이 합니다.

## 2. 기본 워크플로우

1. 리뷰 packet 생성: `python3 harness.py prepare-review --run-id run_YYYYMMDD_NNN`
2. 에이전트가 `work/review_packet.md`를 읽고 내부 리뷰 수행
3. 리뷰 결과 기록: `python3 harness.py record-review --run-id run_YYYYMMDD_NNN --review-json PATH --review-md PATH --fix-plan-md PATH`
4. fix packet 생성: `python3 harness.py prepare-fix --run-id run_YYYYMMDD_NNN`
5. 에이전트가 `auto_fix`만 `artifacts/current/**/*.md` (또는 해당 문서)에 적용하고, 나머지는 승인/질문으로 기록
6. fix 기록: `python3 harness.py record-fix --run-id run_YYYYMMDD_NNN --fix-log-json PATH --fix-log-md PATH`
7. 사람이 필요한 change group 승인: `python3 harness.py approve-change --run-id run_YYYYMMDD_NNN --change-group-id GROUP_ID --text "승인 사유"`
8. 승인 변경 packet 생성/적용/기록: `prepare-approved-fix` 후 `record-fix`
9. 재검토 packet 생성: `python3 harness.py prepare-recheck --run-id run_YYYYMMDD_NNN`
10. 에이전트 recheck 수행 후 `record-recheck`
11. 사람 피드백/결정 기록: `feedback`, `decide`
12. 기준 개선 packet/기록/승인/적용

`review`는 `prepare-review` alias입니다. `recheck`는 `prepare-recheck` alias입니다. 둘 다 API를 호출하지 않습니다.

## 3. 변경 위험도

- `auto_fix`: 문서 내부 근거가 명확한 정합성, 용어 통일, trace, 표현 명확화. 에이전트가 자동 수정합니다.
- `approval_required`: 제품 범위, 설계 방향, DB/API/Auth/Security, MVP, 개발 작업량에 영향. 에이전트는 proposal만 작성합니다.
- `question_required`: 문서만으로 어느 쪽이 맞는지 결정 불가. 에이전트는 질문만 기록합니다.

## 4. 기준 개선

- packet 생성: `python3 harness.py prepare-criteria-proposal --run-id run_YYYYMMDD_NNN`
- 에이전트가 proposal 작성
- proposal 기록: `python3 harness.py record-criteria-proposal --run-id run_YYYYMMDD_NNN --proposal-md PATH`
- 승인 기록: `python3 harness.py decide --run-id run_YYYYMMDD_NNN --decision criteria_approved --text "승인 사유"`
- 적용: `python3 harness.py apply-criteria --run-id run_YYYYMMDD_NNN`

## 5. 기록 구조

```text
harness/runs/{run_id}/
  inputs/
  work/review_packet.md
  work/fix_packet.md
  work/approved_fix_packet_01.md
  work/recheck_packet.md
  work/criteria_proposal_packet.md
  outputs/review_result.json
  outputs/fix_log_01.json
  outputs/recheck_result.json
  proposals/
  manifest.json
  human_decision.json
```

`manifest.json`에는 입력 hash, criteria hash, prompt hash, packet hash, output hash, fix 기록, runner version, reviewer type을 기록합니다.
