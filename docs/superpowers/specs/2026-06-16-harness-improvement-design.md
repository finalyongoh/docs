# Harness 0.5.0 Improvement Spec: Fail-Closed Control & Explicit Merge Model

- **Date**: 2026-06-16
- **Status**: Approved / In-design
- **Author**: Antigravity

---

## 1. 배경 및 목적

Harness 0.4.0 시스템은 다중 패스 리뷰 패킷 분리, append-only 리비전 관리 등 주요 기능을 도입하여 구조적인 개선을 이루었습니다. 하지만 현재 버전은 다중 패스의 리뷰 결과가 병합되지 않고 최종 패스만 수정 대상으로 유실되는 문제(Major 1), 정적 계약 불일치가 단순 warning 처리되어 실행 실패를 강제하지 않는 문제(Major 2), Git diff 통제가 fail-open 상태로 시스템 파일의 임의 수정을 차단하지 못하는 문제(Major 3) 등의 취약점들을 가지고 있습니다. 

본 설계서는 **Harness 0.5.0**에서 이러한 통제 취약점들을 근본적으로 해결하기 위한 **명시적 병합 모델(Explicit Merge Model)**과 **철저한 규칙 기반 fail-closed 게이트**의 상세 구조 및 동작 사양을 명세합니다.

---

## 2. 요구사항 및 주요 개선사항

### P0 필수 해결 과제
1. **다중 패스 결과 병합 (`merge-review`)**: `record-review` 단계 이후, 별도의 `merge-review` 명령어를 통해 각 패스의 리뷰 결과를 취합하여 `outputs/review_merged.json`으로 물리적으로 병합합니다.
2. **계약 비교 정책 독립화 및 검증 실패 연계**: `harness/contracts/contract_mappings.yaml`로 DTO/Enum 비교 설정을 독립하고, `prepare-review` 시 검출된 Major 불일치 건을 리뷰에 자동 주입하되, 최종 recheck/validation 통과 게이트에서 차단을 강제합니다.
3. **Fail-closed Git diff 검증 및 hash 대조**: `git status --porcelain=v1 -z`를 통해 untracked/staged/unstaged 모든 파일을 수집하고, `artifacts/current/` 하위 대상 외의 임의 수정을 전면 거부(fail-closed)합니다. 또한 `fixes` 내의 before/after sha256 해시값과 실제 파일 해시값을 강제 비교합니다.
4. **원자 재검토 (`atomic_conditions`) 완전 커버리지 검증**: `atomic_conditions` 배열의 `minItems: 1`을 강제하고, 재검토 결과 내에 원본 issue ID 전체가 매핑되어 있는지, 증거(`evidence`)가 형식에 맞게 포함되었는지 유효성 검사를 수행합니다.
5. **JSON Schema 검증 강제 및 `jsonschema` 의존성 가드**: Python `jsonschema` 패키지를 런타임 의존성으로 정식 지정하고, 라이브러리가 없을 경우 즉시 구동을 차단합니다. Schema 검증 뒤 `line_end >= line_start` 등 추가 의미 검증을 수행합니다.
6. **실제 결함 E2E 검증**: 알려진 계약 결함 fixture를 주입하여 병합, fix, recheck를 완주하는 E2E 테스트를 구성하고 검증합니다.

---

## 3. 상세 사양 및 흐름 정의

### 3.1. 명시적 병합 (`merge-review`) 상태 흐름

Harness 0.5.0의 상태 흐름은 아래와 같습니다.

```mermaid
stateDiagram-v2
    [*] --> review_prepared : prepare-review
    review_prepared --> product_review_recorded : record-review --pass-name product
    review_prepared --> contract_review_recorded : record-review --pass-name contract
    review_prepared --> ai_review_recorded : record-review --pass-name ai
    
    product_review_recorded --> review_merged : merge-review (모든 생성된 패스 제출 완료)
    contract_review_recorded --> review_merged : merge-review
    ai_review_recorded --> review_merged : merge-review
    
    review_merged --> fix_prepared : prepare-fix
    fix_prepared --> fix_recorded : record-fix (Git/Hash validation 통과)
    fix_recorded --> recheck_prepared : prepare-recheck
    recheck_prepared --> rechecked : record-recheck (Atomic 조건 및 evidence 통과)
```

- `record-review` 명령어는 `--pass-name` (`product`, `contract`, `ai`) 인자를 필수로 요구합니다.
- `merge-review`는 manifest에 등록된 생성된 모든 리뷰 패키지의 결과가 `outputs/review_{pass_name}.json`으로 정상 기록되었는지 체크한 뒤 병합을 수행하고, 상태를 `review_merged`로 갱신합니다.

### 3.2. Stable Fingerprint 생성 및 이슈 병합 알고리즘

중복 이슈 식별을 위한 fingerprint는 라인 번호에 의존하지 않고, 다음과 같은 규칙으로 정규화하여 해시화합니다.

1. **Fingerprint 계산 식**:
   $$Fingerprint = SHA256(rule\_id + sorted\_artifact\_paths + normalized\_concept)$$
   - `rule_id`: 검증 규칙 고유 키 (예: `CONTRACT_ENUM_MISMATCH`)
   - `sorted_artifact_paths`: 알파벳 순으로 정렬한 대상 산출물 파일 경로 문자열의 결합
   - `normalized_concept`: 대소문자 및 공백을 정규화한 비교 대상 개념 (예: `ReportTargetType`)

2. **중복 이슈 병합 구조**:
   서로 다른 패스에서 동일 fingerprint를 가진 중복 이슈가 발견될 경우 단순 drop하지 않고 아래와 같이 병합 구조로 합산합니다.
   ```json
   {
     "fingerprint": "8f3c1b...",
     "detected_by": ["contract", "ai"],
     "evidence": [
       { "file": "API_SPEC.md", "line_start": 45, "line_end": 45, "text_snippet": "..." },
       { "file": "openapi_draft.yaml", "line_start": 120, "line_end": 125, "text_snippet": "..." }
     ],
     "related_issue_ids": ["contract_issue_003", "ai_issue_002"],
     "recheck_condition": "..."
   }
   ```

### 3.3. 계약 비교 정책 (`contract_mappings.yaml`) 및 Major 품질 게이트

- **설정 독립**: `harness/contracts/contract_mappings.yaml` 파일에 OpenAPI ↔ SQL ↔ API SPEC 간 DTO 및 Enum 매핑 정책을 선언적으로 정의합니다.
- **품질 게이트 단계적 차단**:
  1. `prepare-review` 시 정적 비교 검출 결과를 `outputs/static_findings.json`에 저장하고, `review_packet_contract.md`에 **[정적 계약 불일치 자동 생성 이슈]**로 주입합니다. (동작은 성공)
  2. `merge-review` 및 `prepare-fix` 시점에 `static_findings.json` 내 Major 건들이 병합 대상 이슈에 온전히 포함되었는지 확인하며, 누락 시 명령을 즉시 중단(실패)시킵니다.
  3. `prepare-recheck` 및 최종 validation 판정 단계에서 unresolved Major static findings가 여전히 해소되지 않고 검출된다면 최종 `resolved` 상태로의 전환을 차단합니다.

### 3.4. Git diff & status porcelain 기반 Fail-closed 검증 및 Hash 검증

- **Porcelain 상태 수집**: `git status --porcelain=v1 -z` 명령을 사용해 untracked, staged, unstaged 변경 내역을 수집합니다. Git 명령 실패 시 즉시 SystemExit를 일으킵니다.
- **엄격한 Allowlist 검증**:
  - `artifacts/current/` 이외의 모든 시스템 파일 변경을 거부합니다.
  - `artifacts/current/` 내부 파일이더라도, 현재 run에서 승인된 suggestion 혹은 auto_fix suggestion의 `affected_areas`에 소속된 정확한 대상 산출물 파일만 변경을 허용합니다.
  - 단, 현재 record-fix 혹은 merge-review 명령 등의 수행 결과로 자동 생성되는 output 파일(예: `harness/runs/{run_id}/outputs/fix_log_XX.json` 등)만 exact matching으로 허용 범위에 예외 등록합니다.
- **Hash 대조 검증**:
  - `fixes` 배열은 최소 1개 이상 존재해야 합니다.
  - 각 fix 항목은 다음 구조를 가집니다:
    ```json
    {
      "path": "artifacts/current/API_SPEC.md",
      "before_sha256": "...",
      "after_sha256": "..."
    }
    ```
  - Runner는 `before_sha256`가 패키지 생성 시점의 manifest 스냅샷 해시와 일치하는지, `after_sha256`가 실제 수정 후 파일의 해시와 일치하는지 대조 검사합니다.
  - before와 after 해시가 완전히 같다면(실제 변경이 일어나지 않은 경우) `auto_applied`를 인정하지 않고 rejected 처리합니다.

### 3.5. 원자 재검토 (`atomic_conditions`) 및 JSON Schema 가드

- **`jsonschema` 의존성 고정**: 루트 디렉토리에 `requirements.txt`를 신설하여 `jsonschema>=4.23,<5.0`, `PyYAML>=6.0,<7.0`을 명시합니다. 런타임 로드 실패 시 pure Python fallback을 실행하지 않고 즉시 SystemExit 차단합니다.
- **재검토 구조화 조건 검증**:
  - `atomic_conditions` 배열의 `minItems: 1`을 강제합니다.
  - recheck 결과 파일 내에 원본 issue ID가 누락 없이 전부 일대일로 포함되어 있는지 확인합니다.
  - 원본 `recheck_condition`의 조건 텍스트와 recheck 결과 내 텍스트가 일치하는지 검증합니다.
  - 각 `atomic_condition` 내에 관측된 `evidence` 구조(file, line_start, line_end, observed_value)가 포함되어 있는지 강제합니다.
  - 하나라도 `passed: false`인 경우 `resolved` 상태 승인을 차단하고 다운그레이드를 적용합니다.

### 3.6. Provenance 기록 구성 (Minor 2)

`manifest.json` 생성 시 다음과 같이 개발 환경 정보를 구체적으로 기록합니다.

```json
{
  "runner_version": "0.5.0",
  "python_version": "3.12.4",
  "git_commit": "abcdef123...",
  "git_branch": "main",
  "working_tree_dirty": true,
  "dirty_files": [
    "artifacts/current/API_SPEC.md"
  ],
  "criteria_version": "1.1",
  "criteria_sha256": "...",
  "contract_mapping_sha256": "...",
  "schema_versions": {
    "review_result": "1.1",
    "recheck_result": "1.1"
  }
}
```

---

## 4. 테스트 및 검증 계획

- **알려진 결함 E2E fixture 검증**:
  - `harness/tests/` 내에 가상의 DDTO/Enum 불일치를 포함하는 `API_SPEC.md`, `openapi_draft.yaml`, `schema_draft.sql` fixture 파일을 사용하여 `prepare-review` → `record-review` → `merge-review` → `prepare-fix` → `record-fix` → `prepare-recheck` → `record-recheck` E2E 흐름이 통과하는지 확인하는 통합 테스트(`test_runner_e2e.py`)를 개발합니다.
  - 이 테스트가 에러 없이 성공적으로 실행되는 것을 증거로 제시하고 작업을 종료합니다.
