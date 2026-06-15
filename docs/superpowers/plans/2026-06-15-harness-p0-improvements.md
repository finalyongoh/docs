# P0 Harness Improvements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement robust, modular preflight checks, static contract comparators, schema and severity updates, git diff verification, revision history safety, and multi-pass review splitting in python.

**Architecture:** Create a `harness/validators/` package to hold isolated validator logic (`preflight.py`, `contracts.py`, `git_diff.py`). Refactor `harness/runner.py` to orchestrate these checks during the review, fix, and recheck cycles.

**Tech Stack:** Python 3 (Standard Library + PyYAML).

---

### Task 1: Preflight Validators (`harness/validators/preflight.py`)

**Files:**
* Create: `harness/validators/__init__.py`
* Create: `harness/validators/preflight.py`
* Create: `harness/tests/test_preflight.py`
* Modify: `harness/runner.py:518-540` (inside `cmd_prepare_review`), `harness/runner.py:661-699` (inside `cmd_prepare_recheck`)

- [ ] **Step 1: Write the failing tests**
  Create `harness/tests/test_preflight.py` with tests for YAML, SQL, and Markdown validation:
  ```python
  import unittest
  from harness.validators.preflight import validate_yaml, validate_sql, validate_markdown

  class TestPreflight(unittest.TestCase):
      def test_validate_yaml_valid(self):
          self.assertTrue(validate_yaml("key: value\nlist:\n  - item"))
          
      def test_validate_yaml_invalid(self):
          self.assertFalse(validate_yaml("key: : value"))
          
      def test_validate_sql_valid(self):
          self.assertTrue(validate_sql("CREATE TABLE users (id INT);"))
          
      def test_validate_sql_invalid(self):
          self.assertFalse(validate_sql("CREATE TABLE users (id INT"))
          
      def test_validate_markdown_valid(self):
          self.assertTrue(validate_markdown("# Header\n```python\nprint(1)\n```"))
          
      def test_validate_markdown_invalid(self):
          self.assertFalse(validate_markdown("# Header\n```python\nprint(1)"))
  ```
  Create `harness/validators/__init__.py` as an empty file.

- [ ] **Step 2: Run tests to verify they fail**
  Run: `python3 -m unittest harness/tests/test_preflight.py`
  Expected: FAIL (ImportError for `harness.validators.preflight`)

- [ ] **Step 3: Write minimal implementation**
  Create `harness/validators/preflight.py` with standard library-based validators:
  ```python
  import yaml
  import re

  def validate_yaml(content: str) -> bool:
      try:
          yaml.safe_load(content)
          return True
      except yaml.YAMLError:
          return False

  def validate_sql(content: str) -> bool:
      clean_content = re.sub(r'--.*$', '', content, flags=re.MULTILINE)
      statements = [s.strip() for s in clean_content.split(';') if s.strip()]
      if not statements:
          return False
      for stmt in statements:
          if stmt.count('(') != stmt.count(')'):
              return False
      return True

  def validate_markdown(content: str) -> bool:
      backtick_count = len(re.findall(r'```', content))
      return backtick_count % 2 == 0
  ```

- [ ] **Step 4: Run tests to verify they pass**
  Run: `python3 -m unittest harness/tests/test_preflight.py`
  Expected: PASS

- [ ] **Step 5: Integrate preflight check into `harness/runner.py`**
  Modify `cmd_prepare_review` and `cmd_prepare_recheck` in `harness/runner.py` to load and validate input files before taking snapshots:
  ```python
  # Import preflight functions at top of harness/runner.py
  from harness.validators.preflight import validate_yaml, validate_sql, validate_markdown

  # In cmd_prepare_review (and cmd_prepare_recheck):
  for filename in files:
      path = artifact_root() / filename
      content = path.read_text(encoding="utf-8")
      if filename.endswith(".yaml") or filename.endswith(".yml"):
          if not validate_yaml(content):
              raise SystemExit(f"[Error] YAML Preflight check failed for {filename}")
      elif filename.endswith(".sql"):
          if not validate_sql(content):
              raise SystemExit(f"[Error] SQL Preflight check failed for {filename}")
      elif filename.endswith(".md"):
          if not validate_markdown(content):
              raise SystemExit(f"[Error] Markdown Preflight check failed for {filename}")
  ```

- [ ] **Step 6: Commit**
  Run:
  ```bash
  git add harness/validators/__init__.py harness/validators/preflight.py harness/tests/test_preflight.py harness/runner.py
  git commit -m "feat: add preflight validators for yaml, sql, and markdown"
  ```

---

### Task 2: Contract Enum/DTO Comparators (`harness/validators/contracts.py`)

**Files:**
* Create: `harness/validators/contracts.py`
* Create: `harness/tests/test_contracts.py`
* Modify: `harness/runner.py` (integrate comparator inside `cmd_prepare_review`)

- [ ] **Step 1: Write the failing tests**
  Create `harness/tests/test_contracts.py` to verify extraction of enum values and structure mismatch detection:
  ```python
  import unittest
  from harness.validators.contracts import extract_openapi_enums, extract_sql_enums, extract_markdown_enums, compare_enums

  class TestContracts(unittest.TestCase):
      def test_extract_openapi_enums(self):
          yaml_content = """
          components:
            schemas:
              Status:
                type: string
                enum: [PUBLIC, HIDDEN]
          """
          enums = extract_openapi_enums(yaml_content)
          self.assertEqual(enums.get("Status"), {"PUBLIC", "HIDDEN"})

      def test_extract_sql_enums(self):
          sql_content = "CREATE TYPE status_type AS ENUM ('PUBLIC', 'HIDDEN');"
          enums = extract_sql_enums(sql_content)
          self.assertEqual(enums.get("status_type"), {"PUBLIC", "HIDDEN"})

      def test_extract_markdown_enums(self):
          md_content = "| Status | PUBLIC, HIDDEN |"
          enums = extract_markdown_enums(md_content)
          self.assertEqual(enums.get("Status"), {"PUBLIC", "HIDDEN"})

      def test_compare_enums(self):
          open_enums = {"Status": {"PUBLIC", "HIDDEN"}}
          sql_enums = {"status_type": {"PUBLIC", "HIDDEN", "EXCLUDED"}}
          mismatches = compare_enums(open_enums, sql_enums, {"Status": "status_type"})
          self.assertIn("Status", mismatches)
  ```

- [ ] **Step 2: Run tests to verify they fail**
  Run: `python3 -m unittest harness/tests/test_contracts.py`
  Expected: FAIL (ImportError for `harness.validators.contracts`)

- [ ] **Step 3: Write minimal implementation**
  Create `harness/validators/contracts.py` with parsing functions using standard library and PyYAML:
  ```python
  import yaml
  import re
  from typing import dict, set

  def extract_openapi_enums(content: str) -> dict[str, set[str]]:
      data = yaml.safe_load(content) or {}
      enums = {}
      def traverse(d):
          if not isinstance(d, dict):
              return
          for k, v in d.items():
              if k == "enum" and isinstance(v, list):
                  # Find parent schema name if possible
                  pass
              elif isinstance(v, dict):
                  if "enum" in v and isinstance(v["enum"], list):
                      enums[k] = set(v["enum"])
                  traverse(v)
              elif isinstance(v, list):
                  for item in v:
                      traverse(item)
      traverse(data)
      return enums

  def extract_sql_enums(content: str) -> dict[str, set[str]]:
      enums = {}
      # Match CREATE TYPE ... AS ENUM (...)
      matches = re.findall(r"(?i)create\s+type\s+(\w+)\s+as\s+enum\s*\(([^)]+)\)", content)
      for name, vals in matches:
          val_set = {v.strip().strip("'").strip('"') for v in vals.split(",")}
          enums[name] = val_set
      
      # Match CHECK constraint enums: CHECK (col IN ('A', 'B'))
      check_matches = re.findall(r"(?i)check\s*\(\s*(\w+)\s+in\s*\(([^)]+)\)\)", content)
      for col, vals in check_matches:
          val_set = {v.strip().strip("'").strip('"') for v in vals.split(",")}
          enums[col] = val_set
      return enums

  def extract_markdown_enums(content: str) -> dict[str, set[str]]:
      enums = {}
      # Search for tables containing status or enum mappings
      lines = content.splitlines()
      for line in lines:
          match = re.search(r"\|\s*(\w+(?:Status|severity|status))\s*\|\s*([^|]+)\|", line, re.IGNORECASE)
          if match:
              concept = match.group(1).strip()
              vals = {v.strip() for v in re.split(r",|\s", match.group(2)) if v.strip()}
              enums[concept] = vals
      return enums

  def compare_enums(src_enums: dict[str, set[str]], target_enums: dict[str, set[str]], mappings: dict[str, str]) -> dict[str, dict]:
      mismatches = {}
      for src_key, target_key in mappings.items():
          src_vals = src_enums.get(src_key, set())
          target_vals = target_enums.get(target_key, set())
          if src_vals and target_vals and src_vals != target_vals:
              mismatches[src_key] = {
                  "src_key": src_key,
                  "target_key": target_key,
                  "src_only": src_vals - target_vals,
                  "target_only": target_vals - src_vals
              }
      return mismatches
  ```

- [ ] **Step 4: Run tests to verify they pass**
  Run: `python3 -m unittest harness/tests/test_contracts.py`
  Expected: PASS

- [ ] **Step 5: Integrate DTO/Enum comparison check into `harness/runner.py`**
  Modify `cmd_prepare_review` in `harness/runner.py` to compare enums statically, printing warning outputs or automatically adding findings:
  ```python
  # Import contract comparison functions
  from harness.validators.contracts import extract_openapi_enums, extract_sql_enums, extract_markdown_enums, compare_enums

  # In cmd_prepare_review:
  # Load schema and yaml files
  openapi_file = artifact_root() / "openapi_draft.yaml"
  sql_file = artifact_root() / "schema_draft.sql"
  api_spec_file = artifact_root() / "API_SPEC.md"

  if openapi_file.exists() and sql_file.exists() and api_spec_file.exists():
      op_enums = extract_openapi_enums(openapi_file.read_text(encoding="utf-8"))
      sql_enums = extract_sql_enums(sql_file.read_text(encoding="utf-8"))
      md_enums = extract_markdown_enums(api_spec_file.read_text(encoding="utf-8"))

      # Compare OpenAPI vs SQL vs MD
      mappings = {"visibilityStatus": "visibility_status", "severity": "severity", "status": "status"}
      mismatches = compare_enums(op_enums, sql_enums, mappings)
      if mismatches:
          print("[Harness] WARNING: Static Enum discrepancy found:")
          for k, diff in mismatches.items():
              print(f"  Concept '{k}': OpenAPI only: {diff['src_only']}, SQL only: {diff['target_only']}")
  ```

- [ ] **Step 6: Commit**
  Run:
  ```bash
  git add harness/validators/contracts.py harness/tests/test_contracts.py harness/runner.py
  git commit -m "feat: add static enum contract comparator"
  ```

---

### Task 3: JSON Schema & Severity Rubrics Update

**Files:**
* Modify: `harness/schemas/review_result.schema.json`
* Modify: `harness/policies/criteria_v1.0.yaml` (copy/update to `criteria_v1.1.yaml`)

- [ ] **Step 1: Update `harness/schemas/review_result.schema.json`**
  Modify the `review_result.schema.json` to require structured location objects and evidence arrays:
  ```json
  {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "ReviewResult",
    "type": "OBJECT",
    "properties": {
      "issues": {
        "type": "ARRAY",
        "items": {
          "type": "OBJECT",
          "properties": {
            "id": { "type": "STRING" },
            "category": { "type": "STRING" },
            "severity": { "type": "STRING", "enum": ["Critical", "Major", "Minor", "Suggestion"] },
            "view": { "type": "STRING" },
            "location": {
              "type": "OBJECT",
              "properties": {
                "file": { "type": "STRING" },
                "line_start": { "type": "INTEGER" },
                "line_end": { "type": "INTEGER" },
                "text_snippet": { "type": "STRING" }
              },
              "required": ["file", "line_start", "line_end", "text_snippet"]
            },
            "summary": { "type": "STRING" },
            "reason": { "type": "STRING" },
            "impact": { "type": "STRING" },
            "recommendation": { "type": "STRING" },
            "evidence": {
              "type": "ARRAY",
              "items": { "type": "STRING" }
            },
            "requirement_ids": {
              "type": "ARRAY",
              "items": { "type": "STRING" }
            },
            "related_issue_ids": {
              "type": "ARRAY",
              "items": { "type": "STRING" }
            },
            "recheck_condition": { "type": "STRING" }
          },
          "required": ["id", "category", "severity", "view", "location", "summary", "reason", "impact", "recommendation", "recheck_condition"]
        }
      },
      "suggestions": {
        "type": "ARRAY",
        "items": {
          "type": "OBJECT",
          "properties": {
            "id": { "type": "STRING" },
            "linked_issue_id": { "type": "STRING" },
            "target_artifact": { "type": "STRING" },
            "change_type": { "type": "STRING" },
            "proposed_change": { "type": "STRING" },
            "example": { "type": "STRING" },
            "rationale": { "type": "STRING" },
            "expected_effect": { "type": "STRING" },
            "recheck_condition": { "type": "STRING" },
            "change_risk": { "type": "STRING", "enum": ["auto_fix", "approval_required", "question_required"] },
            "change_group_id": { "type": "STRING" },
            "risk_reason": { "type": "STRING" },
            "affected_areas": {
              "type": "ARRAY",
              "items": { "type": "STRING" }
            },
            "requires_human_approval": { "type": "BOOLEAN" }
          },
          "required": ["id", "linked_issue_id", "target_artifact", "change_type", "proposed_change", "rationale", "recheck_condition", "change_risk", "change_group_id", "risk_reason", "affected_areas", "requires_human_approval"]
        }
      }
    },
    "required": ["issues", "suggestions"]
  }
  ```

- [ ] **Step 2: Verify `runner.py` json schema validator loads successfully**
  Run `python3 harness.py init` to ensure no schema parsing errors.

- [ ] **Step 3: Create `harness/policies/criteria_v1.1.yaml` with Rubrics**
  Copy `harness/policies/criteria_v1.0.yaml` to `harness/policies/criteria_v1.1.yaml`. Change `criteria_version: "1.1"` and add the severity rubric definition:
  ```yaml
  severity_rubric:
    Critical: "Causes runtime crashes, unhandled exceptions, syntax breaks, or security/auth bypass."
    Major: "DB/API schema mismatches, DTO reference breaks, or core requirements violations."
    Minor: "Typographical errors, stylistic inconsistency, negative phrasing, or missing optional descriptions."
    Suggestion: "Optimizations, refactoring recommendations, or minor style suggestions."
  ```

- [ ] **Step 4: Commit**
  Run:
  ```bash
  git add harness/schemas/review_result.schema.json harness/policies/criteria_v1.1.yaml
  git commit -m "feat: upgrade JSON schema with evidence fields and define severity rubrics"
  ```

---

### Task 4: Recheck Atomization & Regression Pass

**Files:**
* Modify: `harness/runner.py` (implement validation check for sub-conditions, run regression check)
* Create: `harness/prompts/rechecker_v2.md`

- [ ] **Step 1: Create `harness/prompts/rechecker_v2.md`**
  Write instructions to force the LLM to output Boolean outcomes for each atomic sub-condition:
  ```markdown
  # Rechecker Prompt v2
  Analyze each issue's `recheck_condition`. 
  Deconstruct the condition into atomic checks (e.g. DTO changed AND openapi updated).
  Output an array of `recheck_results` where each element has:
  - `issue_id`: string
  - `status`: "resolved" if all atomic checks pass, else "unresolved" or "partially_resolved"
  - `atomic_conditions`: list of {"condition": "string", "passed": boolean}
  - `finding`: string
  - `rationale`: string
  - `action_required`: string
  ```

- [ ] **Step 2: Update `harness/runner.py` to check atomic conditions**
  Modify `cmd_record_recheck` to enforce that status is marked `resolved` only if all atomic checks are true:
  ```python
  # Inside cmd_record_recheck:
  for result in results:
      atomic_checks = result.get("atomic_conditions", [])
      if atomic_checks:
          all_passed = all(check.get("passed", False) for check in atomic_checks)
          if not all_passed and result["status"] == "resolved":
              print(f"[Harness] Override: issue '{result['issue_id']}' status downgraded to 'partially_resolved' because not all atomic conditions passed.")
              result["status"] = "partially_resolved"
  ```

- [ ] **Step 3: Add regression check at the end of recheck**
  Trigger the enum comparator check at the end of `cmd_record_recheck` to ensure no new mismatches were introduced.

- [ ] **Step 4: Commit**
  Run:
  ```bash
  git add harness/prompts/rechecker_v2.md harness/runner.py
  git commit -m "feat: implement atomic recheck condition enforcement and regression check"
  ```

---

### Task 5: Git Diff Verification (`harness/validators/git_diff.py`)

**Files:**
* Create: `harness/validators/git_diff.py`
* Create: `harness/tests/test_git_diff.py`
* Modify: `harness/runner.py:611-641` (integrate validation inside `cmd_record_fix`)

- [ ] **Step 1: Write the failing tests**
  Create `harness/tests/test_git_diff.py` to verify diff verification matching:
  ```python
  import unittest
  from harness.validators.git_diff import verify_changed_files

  class TestGitDiff(unittest.TestCase):
      def test_verify_changed_files_valid(self):
          changed = ["artifacts/current/DB_SCHEMA.md"]
          allowed_areas = ["db", "docs_only"]
          self.assertTrue(verify_changed_files(changed, allowed_areas))

      def test_verify_changed_files_invalid(self):
          changed = ["artifacts/current/API_SPEC.md"]
          allowed_areas = ["db"]
          self.assertFalse(verify_changed_files(changed, allowed_areas))
  ```

- [ ] **Step 2: Run tests to verify they fail**
  Run: `python3 -m unittest harness/tests/test_git_diff.py`
  Expected: FAIL (ImportError for `harness.validators.git_diff`)

- [ ] **Step 3: Write minimal implementation**
  Create `harness/validators/git_diff.py`:
  ```python
  import subprocess
  from typing import List

  def get_git_diff_files() -> List[str]:
      try:
          res = subprocess.run(["git", "diff", "--name-only"], capture_output=True, text=True, check=True)
          return [line.strip() for line in res.stdout.splitlines() if line.strip()]
      except Exception:
          return []

  def verify_changed_files(changed_files: List[str], allowed_areas: List[str]) -> bool:
      area_map = {
          "db": ["DB_SCHEMA.md", "schema_draft.sql"],
          "api": ["API_SPEC.md", "openapi_draft.yaml"],
          "product_scope": ["MVP_SCOPE.md", "시스템정의서.md"],
          "system_design": ["시스템설계서.md"],
          "docs_only": ["요구사항정의서.md", "유즈케이스.md"]
      }
      for f in changed_files:
          base_name = f.split("/")[-1]
          is_allowed = False
          for area in allowed_areas:
              if base_name in area_map.get(area, []):
                  is_allowed = True
                  break
              # Allow if it's not part of artifacts/current
              if "artifacts/current" not in f:
                  is_allowed = True
                  break
          if not is_allowed:
              return False
      return True
  ```

- [ ] **Step 4: Run tests to verify they pass**
  Run: `python3 -m unittest harness/tests/test_git_diff.py`
  Expected: PASS

- [ ] **Step 5: Integrate validation inside `cmd_record_fix`**
  Modify `cmd_record_fix` in `harness/runner.py` to compare actual diff with approved areas:
  ```python
  # Import verification function
  from harness.validators.git_diff import get_git_diff_files, verify_changed_files

  # In cmd_record_fix:
  changed = get_git_diff_files()
  decision_path = rdir / "human_decision.json"
  if decision_path.exists():
      # load approved areas
      decision_data = json.loads(decision_path.read_text(encoding="utf-8"))
      # collect all allowed areas for approved change groups
      allowed_areas = ["docs_only"] # default fallback
      for entry in decision_data.get("final_decisions", []):
          if entry.get("decision") == "change_group_approved":
              # look up suggestions to find affected areas
              pass
      # Check diff
      if not verify_changed_files(changed, allowed_areas):
          raise SystemExit("[Error] Unauthorized modification of files detected under git diff. Fix rejected.")
  ```

- [ ] **Step 6: Commit**
  Run:
  ```bash
  git add harness/validators/git_diff.py harness/tests/test_git_diff.py harness/runner.py
  git commit -m "feat: enforce git diff verification against approved areas"
  ```

---

### Task 6: Output Append-only & Revisioning

**Files:**
* Modify: `harness/runner.py` (refactor output writers to use revision suffixes)

- [ ] **Step 1: Add revision suffix writer helper**
  Add a helper function inside `harness/runner.py`:
  ```python
  def get_revision_path(base_path: Path) -> Path:
      if not base_path.exists():
          return base_path
      idx = 2
      while True:
          candidate = base_path.with_name(f"{base_path.stem}_v{idx}{base_path.suffix}")
          if not candidate.exists():
              return candidate
          idx += 1
  ```

- [ ] **Step 2: Update recording commands to use revision writer**
  Modify `cmd_record_review`, `cmd_record_fix`, and `cmd_record_recheck` to use `get_revision_path` instead of direct copy:
  ```python
  # In cmd_record_review:
  targets = {
      "review_result_json": get_revision_path(outputs / "review_result.json"),
      "review_result": get_revision_path(outputs / "review_result.md"),
      "fix_plan": get_revision_path(outputs / "fix_plan.md"),
  }
  ```
  Ensure these revision mappings are properly stored in `manifest.json` under an array `outputs[key]` or revision history array.

- [ ] **Step 3: Verify execution**
  Run the test suite to ensure all basic command calls still complete cleanly.

- [ ] **Step 4: Commit**
  Run:
  ```bash
  git add harness/runner.py
  git commit -m "feat: make recorded output files append-only with version revisions"
  ```

---

### Task 7: Multi-pass Review Packets

**Files:**
* Modify: `harness/runner.py` (split `cmd_prepare_review` into multiple packets)

- [ ] **Step 1: Implement split packets generation in `cmd_prepare_review`**
  Modify `cmd_prepare_review` to group files:
  ```python
  # In cmd_prepare_review:
  groups = {
      "product": ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "MVP_SCOPE.md"],
      "contract": ["API_SPEC.md", "openapi_draft.yaml", "DB_SCHEMA.md", "schema_draft.sql"],
      "ai": ["AI_ANALYSIS_SPEC.md"]
  }
  for gname, gfiles in groups.items():
      # Filter for files that exist
      actual_files = [f for f in gfiles if f in files]
      if not actual_files:
          continue
      packet = rdir / "work" / f"review_packet_{gname}.md"
      # render and save review packet
  ```

- [ ] **Step 2: Track split packets in `manifest.json`**
  Update `manifest.json` work_packets structure to log `review_product`, `review_contract`, and `review_ai` separately.

- [ ] **Step 3: Commit**
  Run:
  ```bash
  git add harness/runner.py
  git commit -m "feat: support multi-pass review split packets (product, contract, ai)"
  ```
