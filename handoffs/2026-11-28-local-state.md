# 다른 컴퓨터에서 AgentHub 작업 이어가기

2026-11-28 기준으로 로컬에 남아 있던 작업을 인계용 브랜치에 보존했다.

## 받을 저장소와 브랜치

| 저장소 | 브랜치 | 기준 커밋 |
|---|---|---|
| YonghoBae/agenttrace | handoff/2026-11-28-local-state | 63bb045 |
| YonghoBae/agenthub-backend | handoff/2026-11-28-local-state | 370c876 |
| finalyongoh/docs | handoff/2026-11-28-local-state | 이 문서가 포함된 커밋 |
| YonghoBae/agenthub-frontend | main | 6c7ee6a |

기존에 받은 저장소에서는 각 디렉터리에서 다음 명령으로 인계 브랜치를 받는다.

~~~sh
git fetch origin
git switch --track origin/handoff/2026-11-28-local-state
~~~

같은 브랜치가 이미 로컬에 있다면 해당 브랜치로 전환하고 git pull --ff-only로 받는다.

## 포함된 작업

- AgentTrace의 기존 미업로드 커밋 세 개 cce6bc4, b6ba424, 28a860f를 포함한다. 계층형 파일 트리, 노드 로깅 데코레이터, 미사용 노드 정리 변경이다.
- 63bb045는 로컬 소스 폴더가 없으면 오류를 내는 기존 변경과 사용하지 않는 도구 설명 삭제를 보존한다.
- 백엔드는 팀의 README 변경 474bd2e를 먼저 포함했다. 370c876은 파일 트리를 중첩 JSON으로 만들고 AgentTrace에 file_tree로 전달하는 기존 변경, tree_json의 jsonb 매핑, SQL 스키마 덤프 및 요구사항 문서를 보존한다.
- 문서 저장소에는 기존 요구사항 정의서와 화면 설계서 변경 및 이 인계를 포함한다. 원격 README 변경 739c04d도 포함한다.
- 프론트엔드는 변경 없이 origin/main과 일치했다.

## 실행한 확인과 남은 문제

### AgentTrace

Python 3.12 가상환경에서 테스트를 실행했다. 외부 모델 호출을 위한 키는 빈 값으로 두고 tracing을 껐다.

- 전체 pytest는 수집 단계에서 두 오류로 중단됐다. test_extract_mentions.py는 삭제된 extract_mentions 모듈을 import한다. test_worker.py는 api.analysis에 없는 _compat_result_json을 import한다.
- 네 모듈을 별도로 실행한 결과는 51 passed, 9 failed다.

~~~sh
python -m pytest -q -p no:cacheprovider \
  tests/test_analysis_repo_map.py tests/test_react_tools.py \
  tests/test_analysis_v2_nodes.py tests/test_summary_api.py
~~~

- 실패는 repo-map의 과거 입력·개인화 전제 4건, collect_inputs의 빈 트리/소스 파생 전제 1건, summary API의 Pydantic 타입 해석 오류 4건이었다. 인계 이후 현재 인터페이스와 테스트 전제를 대조해야 한다.

### 백엔드

- Java 21로 ./gradlew test --console=plain을 실행했다. 의존성을 받은 뒤 소스 컴파일은 통과했지만 RepositorySyncServiceTest.java 49행에서 생성자 인자 불일치로 테스트 컴파일이 중단됐다.
- tree_json의 text에서 jsonb로의 변경과 기존 저장 데이터의 호환성·마이그레이션은 이 인계에서 검증하지 않았다.

### 문서

시스템 Python 3.9에서는 일부 문법과 jsonschema 의존성이 맞지 않았다. Python 3.12와 requirements.txt를 적용한 실행은 98 tests, OK였다.

~~~sh
uv run --no-project --python 3.12 --with-requirements requirements.txt \
  python -m unittest discover -s harness/tests -v
~~~

## 다음 조사

- 우선 위 테스트 오류와 현재 실행 진입점을 정리한다.
- 앞선 코드 조사에서 finalize_analysis가 quality_gate 전에 임시 원본을 지우면 잘못된 인용의 원문 대조가 생략되는 조건을 재현했다. 원본을 보존하면 불일치 경고가 생기지만 최종 주장은 SUPPORTED로 남았다.
- 원본이 없어서 검사를 못 한 경우와 원문이 다른 경우를 최종 보고서에 어떻게 반영할지 결정하고, 검사 전에 원본을 지우는 흐름을 점검한다. 이 개선은 아직 구현하지 않았다.
- OpenAI API 크레딧 약 28달러를 활용할 후보는 작은 고정 저장소에서 실제 근거 선택과 주장 정확도를 평가하는 실험이다. 이 인계 작업에서 유료 모델 평가는 실행하지 않았다.
- 로컬 환경 파일과 인증 정보는 기존 Git 제외 규칙을 따른다. API 실행에 필요한 설정은 작업할 컴퓨터에서 준비한다.
