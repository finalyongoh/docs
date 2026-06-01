# 스킬: Agent-led 문서 리뷰 하네스 실행

하네스는 리뷰를 직접 판단하지 않습니다. 하네스는 packet을 만들고, 에이전트가 내부에서 리뷰/수정/recheck한 결과를 기록합니다.

## 1. 리뷰

```bash
python3 harness.py prepare-review --run-id run_YYYYMMDD_NNN
```

에이전트는 `work/review_packet.md`를 읽고 `review_result.md`, `review_result.json`, `fix_plan.md`를 작성합니다. suggestion에는 `change_risk`, `change_group_id`, `risk_reason`, `affected_areas`, `requires_human_approval`를 반드시 포함합니다.

```bash
python3 harness.py record-review --run-id run_YYYYMMDD_NNN --review-json PATH --review-md PATH --fix-plan-md PATH
```

## 2. Fix

```bash
python3 harness.py prepare-fix --run-id run_YYYYMMDD_NNN
```

에이전트는 `work/fix_packet.md`를 읽고 `auto_fix`만 `artifacts/current/*.md`에 적용합니다. `approval_required`는 proposal로, `question_required`는 질문으로 남깁니다. root 문서, criteria, prompt, harness rule은 수정하지 않습니다.

```bash
python3 harness.py record-fix --run-id run_YYYYMMDD_NNN --fix-log-json PATH --fix-log-md PATH
```

승인 필요 변경은 사람이 change group 단위로 승인합니다.

```bash
python3 harness.py approve-change --run-id run_YYYYMMDD_NNN --change-group-id GROUP_ID --text "승인 사유"
python3 harness.py prepare-approved-fix --run-id run_YYYYMMDD_NNN
python3 harness.py record-fix --run-id run_YYYYMMDD_NNN --fix-log-json PATH --fix-log-md PATH
```

## 3. 재검토

```bash
python3 harness.py prepare-recheck --run-id run_YYYYMMDD_NNN
```

에이전트는 `work/recheck_packet.md`를 읽고 `recheck_result.md/json`을 작성합니다. 기록 시 `resolved`는 `resolved_candidate`로 정규화됩니다. 최종 resolved 확정은 사람이 합니다.

```bash
python3 harness.py record-recheck --run-id run_YYYYMMDD_NNN --recheck-json PATH --recheck-md PATH
```

## 4. 사람 피드백과 결정

```bash
python3 harness.py feedback --run-id run_YYYYMMDD_NNN --issue-id issue_XXX --text "피드백"
python3 harness.py decide --run-id run_YYYYMMDD_NNN --issue-id issue_XXX --decision resolved
```

## 5. 금지/주의

- `review`/`recheck` alias는 prepare만 수행합니다. API 호출 없음.
- 외부 API는 `run-provider`에서만 허용됩니다.
- 새 workflow는 `artifacts/current`만 수정합니다.
- 사람 승인 없이 criteria, prompt, agent rule을 교체하지 않습니다.
- 설계/DB/API/Auth/Security/MVP/개발량 영향 변경은 자동 적용하지 않습니다.
