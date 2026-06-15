# Design Spec: P0 Harness Improvements

## 1. Background & Purpose
Based on the Meta-Review findings (`NEEDS_REVISION`), the current document review harness lacks deterministic verification. It relies too heavily on LLM judgment for API/DB contract checks, sometimes resolves issues based on partial satisfaction of conditions, allows unapproved file changes during fixes, and can overwrite past outputs. 

This design introduces a robust, modular validation layer (`harness/validators/`) to enforce strict contract checking, preflight checks, revision safety, and multi-pass review splits.

---

## 2. Architecture & Modular Structure
Instead of a monolithic runner, validation logic is partitioned into dedicated helper scripts within `harness/validators/`.

```
harness/
  validators/
    __init__.py
    preflight.py    # Syntax checks for YAML, SQL, MD
    contracts.py    # Enum/DTO schema comparator
    git_diff.py     # record-fix diff verification
  runner.py         # Orchestration (calls validators)
  schemas/          # Updated JSON schemas
  policies/         # criteria_v1.1.yaml with rubrics
```

---

## 3. Detailed Components

### Section 1: Preflight Validators (`harness/validators/preflight.py`)
* Run automatically in `prepare-review` and `prepare-recheck`.
* **YAML Preflight**: Load `openapi_draft.yaml` using PyYAML's `yaml.safe_load` to verify syntax.
* **SQL Preflight**: Perform basic SQL syntax check using regex (ensuring all statements end with `;`, matching parenthesis, and detecting invalid characters or syntax formats).
* **Markdown Preflight**: Ensure markdown documents have properly closed code blocks and standard layout headers.
* **Failure Behavior**: Immediately raise `SystemExit` with diagnostic info if any preflight check fails.

### Section 2: Contract Enum/DTO Comparators (`harness/validators/contracts.py`)
* Perform automated cross-document comparisons for enums and schema values.
* **Concepts to Compare**:
  * `visibilityStatus` (API Spec, OpenAPI, DB Schema)
  * `severity` / `severityStatus` (API Spec, OpenAPI, DB Schema)
  * `status` (API Spec, OpenAPI, DB Schema)
  * DTO structures and fields.
* **Mechanism**:
  * Extract DTO definitions and enums from `openapi_draft.yaml`.
  * Extract tables, column types, and constraints from `schema_draft.sql`.
  * Extract enum tables/lists from markdown spec files (`API_SPEC.md`, `AI_ANALYSIS_SPEC.md`).
  * Compare the sets of values for identical concepts (e.g., `visibilityStatus`, `severity`). Raise static warnings/issues if there is a mismatch.

### Section 3: Review Schema & Severity Rubrics
* **Schema Update (`harness/schemas/review_result.schema.json`)**:
  * Enhance `issues` array elements:
    * `location`: Object containing `file`, `line_start`, `line_end`, and `text_snippet`.
    * `evidence`: Array of strings demonstrating the violation.
    * `requirement_ids`: Array of strings referencing specs.
    * `related_issue_ids`: Array of strings for linking duplicates or regression issues.
* **Criteria Rubrics (`harness/policies/criteria_v1.1.yaml`)**:
  * Document unambiguous severity classification rules (e.g. `Critical` for security, `Major` for DTO/DB mismatch, `Minor` for formatting/styling/negative phrasing).

### Section 4: Recheck Condition Atomization & Regression Pass
* **Atomization**:
  * Update `rechecker_v1.md` (renamed or versioned to `rechecker_v2.md`) to require structured outcomes for each sub-condition of an issue.
  * The runner will keep an issue status as `partially_resolved` or `unresolved` unless 100% of the condition checks pass.
* **Regression Pass**:
  * When `recheck` is executed, trigger the DTO/Enum comparator to guarantee that applied fixes did not introduce new document discrepancies.

### Section 5: Git Diff Approval Verification (`harness/validators/git_diff.py`)
* During `record-fix`, run `git diff --name-only` to identify all changed files.
* Retrieve approved `change_group_id` structures and their corresponding `affected_areas` from `human_decision.json`.
* Compare modified files to the list of approved files. Abort recording if unauthorized files were modified.

### Section 6: Output Append-only & Revisioning
* When recording new files (`record-review`, `record-fix`, `record-recheck`):
  * If a file like `review_result.json` already exists, save it with a revision suffix: `review_result_v2.json`.
  * Register all revisions in `manifest.json` under `outputs` or a `revisions` field to maintain a complete history log.

### Section 7: Multi-pass Review Packets
* Split the 10 input documents into 3 distinct logical passes:
  1. **Product Pass**: `시스템정의서.md`, `요구사항정의서.md`, `유즈케이스.md`, `MVP_SCOPE.md`
  2. **Contract Pass**: `API_SPEC.md`, `openapi_draft.yaml`, `DB_SCHEMA.md`, `schema_draft.sql`
  3. **AI Pass**: `AI_ANALYSIS_SPEC.md`
* Generate separate packets: `review_packet_product.md`, `review_packet_contract.md`, `review_packet_ai.md`.
* Allow the reviewer to run on separate packets and merge the output results.

---

## 4. Evaluation & Success Criteria
1. Preflight syntax errors are detected programmatically before LLM interaction.
2. DTO/Enum comparator flags all mismatches (like `visibilityStatus` differences) automatically.
3. Git diff validator prevents modifying files outside approved change groups.
4. Output revisioning maintains complete execution logs without overwrites.
