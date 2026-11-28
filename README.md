# AgentHub docs

[AgentHub](https://github.com/finalyongoh/agenthub-backend) 프로젝트의 설계 산출물과, 그 문서를 반복 리뷰하기 위한 **문서 리뷰 하네스**입니다.

## 왜 하네스인가

문서 리뷰를 LLM에게 그대로 맡기면 같은 문서를 다시 볼 때마다 지적이 달라지고, 무엇을 왜 고쳤는지 남지 않습니다. 이 저장소는 판단은 에이전트가 하되, 판단의 입력과 결과는 하네스가 불변 기록으로 남기는 구조를 씁니다.

- 하네스는 리뷰어가 아니라 run 장부, packet 생성기, 결과 기록기입니다.
- 기본 흐름은 외부 API를 호출하지 않습니다. 에이전트가 packet을 읽고 리뷰합니다.
- 변경은 위험도에 따라 갈립니다. `auto_fix`는 에이전트가 바로 적용하고, 제품 범위·설계 방향·DB/API/보안에 닿는 변경은 `approval_required`로 제안만, 문서만으로 판단이 불가능하면 `question_required`로 질문만 남깁니다.
- 최종 확정, 오탐 확정, 기준 변경 승인은 사람이 합니다.

## 산출물

`artifacts/current/` 아래 11종입니다.

```text
01_요구사항_정의서      07_ERD_DB_스키마
02_Use_Case_명세        08_AI_에이전트_명세서
03_화면_설계서          09_WBS_간트차트
04_시스템_아키텍처      10_기타_참고_문서
05_API_명세서           11_AI_활용_보고서
06_클래스_다이어그램
```

## 워크플로우

```text
prepare-review → (에이전트 리뷰) → record-review
  → prepare-fix → (auto_fix 적용) → record-fix
  → approve-change → prepare-approved-fix → record-fix
  → prepare-recheck → (에이전트 재검토) → record-recheck
  → feedback / decide
```

```bash
python3 harness.py prepare-review --run-id run_20260616_003
# 에이전트가 work/review_packet.md 를 읽고 리뷰 수행
python3 harness.py record-review --run-id run_20260616_003 \
  --review-json PATH --review-md PATH --fix-plan-md PATH
python3 harness.py validate-run --run-id run_20260616_003
```

전체 명령은 `python3 harness.py --help`로 확인합니다.

## 기록 구조

실행마다 `harness/runs/{run_id}/`에 남습니다.

```text
inputs/                    리뷰 대상 문서 스냅샷
work/*_packet.md           에이전트에게 주는 입력
outputs/*.json             리뷰·수정·재검토 결과
proposals/                 기준 개선 제안
manifest.json              입력·기준·프롬프트·packet·출력 hash, fix 기록, runner version
human_decision.json        사람의 승인과 최종 판단
```

hash를 남기기 때문에 같은 입력·같은 기준으로 다시 돌렸을 때 결과가 달라졌는지 확인할 수 있습니다. `validate-run`은 이 게이트를 fail-closed로 검사합니다.

## 리뷰 기준

`harness/policies/criteria_v*.yaml`에 버전으로 관리하고, 변경 이력은 `criteria_changelog.md`에 남깁니다. 기준 자체의 개선도 제안 → 승인 → 적용 절차를 거칩니다.

## 테스트

```bash
uv sync --locked
uv run --locked python -m unittest discover -s harness/tests
```

## 관련 저장소

- [agenthub-backend](https://github.com/finalyongoh/agenthub-backend) — Spring Boot API, GitHub 수집 배치, 주간 리포트
- [agenthub-frontend](https://github.com/finalyongoh/agenthub-frontend) — Vue 3 웹 클라이언트, 화면 캡처
- [agenttrace](https://github.com/finalyongoh/agenttrace) — LangGraph 기반 저장소 분석 에이전트
