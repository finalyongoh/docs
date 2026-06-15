# Multi-pass Review Packets Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Modify `cmd_prepare_review` in `harness/runner.py` to segment the input documents into 3 distinct logical groups (product, contract, ai), generate separate group-specific review packets, track them dynamically in `manifest.json`, and verify correctness with unit tests.

**Architecture:** We will update the `cmd_prepare_review` function to iterate over a defined `groups` mapping. We will filter the snapshot inputs for each group, generate split packet files (`review_packet_product.md`, `review_packet_contract.md`, `review_packet_ai.md`) using `render_review_packet`, and track these files in `manifest.json` under `review_product`, `review_contract`, and `review_ai` keys in `work_packets`.

**Tech Stack:** Python 3.x, Standard Library (`unittest`, `pathlib`, `argparse`, `json`)

---

### Task 1: Modify `cmd_prepare_review` in `harness/runner.py`

**Files:**
- Modify: `harness/runner.py` (lines 641-670)

- [ ] **Step 1: Update `cmd_prepare_review` implementation**
  Replace the single `review_packet.md` generation with a loop over `groups`. Filter the inputs for each group and write the corresponding group review packet if any matching input files exist.

  **Target Code Block in `harness/runner.py`:**
  ```python
  def cmd_prepare_review(args: argparse.Namespace) -> None:
      ensure_dirs()
      run_id = resolve_run_id(args, "run_review")
      criteria_path, criteria, criteria_text = load_criteria()
      files = source_files_from_criteria(criteria, args.file)
      missing = [filename for filename in files if not (artifact_root() / filename).exists()]
      if missing:
          raise SystemExit("[Error] Missing artifact files: " + ", ".join(missing))
      validate_files_preflight(files)
      rdir = run_dir(run_id)
      if rdir.exists():
          raise SystemExit(f"[Error] Run already exists and is immutable: {rdir}")
      rdir.mkdir(parents=True)
      (rdir / "outputs").mkdir()
      (rdir / "work").mkdir()
      (rdir / "proposals").mkdir()
      inputs = snapshot_inputs(files, rdir)
      manifest = build_manifest(run_id, "review", inputs, criteria_path, criteria, ["reviewer", "fix_suggester"])
      
      groups = {
          "product": ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "MVP_SCOPE.md"],
          "contract": ["API_SPEC.md", "openapi_draft.yaml", "DB_SCHEMA.md", "schema_draft.sql"],
          "ai": ["AI_ANALYSIS_SPEC.md"]
      }

      for group_name, group_files in groups.items():
          group_inputs = [item for item in inputs if item["name"] in group_files]
          if not group_inputs:
              continue
          packet = rdir / "work" / f"review_packet_{group_name}.md"
          packet.write_text(render_review_packet(run_id, criteria_text, read_artifacts_from_run(rdir, group_inputs)), encoding="utf-8")
          manifest["work_packets"][f"review_{group_name}"] = path_record(packet, rdir)

      manifest["status"] = "review_prepared"
      write_manifest(rdir, manifest)

      # Static Enum discrepancy check
      run_static_enum_check()

      for group_name in groups:
          if f"review_{group_name}" in manifest["work_packets"]:
              p_path = rdir / manifest["work_packets"][f"review_{group_name}"]["path"]
              print(f"[Harness] Review packet prepared: {p_path}")
  ```

---

### Task 2: Add Unit Tests in `harness/tests/test_prepare_review.py`

**Files:**
- Create: `harness/tests/test_prepare_review.py`

- [ ] **Step 1: Create unit test file `harness/tests/test_prepare_review.py`**
  Write tests that mock file structures, verify three group-specific review packet files are created and containing the correct subsets of files, and check that the manifest's `work_packets` stores the keys correctly.

  **Code Content of `harness/tests/test_prepare_review.py`:**
  ```python
  import unittest
  import tempfile
  import shutil
  import json
  import argparse
  from pathlib import Path
  from unittest.mock import patch, MagicMock

  from harness.runner import cmd_prepare_review

  class TestPrepareReview(unittest.TestCase):
      def setUp(self):
          self.test_dir = Path(tempfile.mkdtemp())
          self.artifact_dir = self.test_dir / "artifacts"
          self.artifact_dir.mkdir()
          self.run_dir = self.test_dir / "runs" / "run_123"

      def tearDown(self):
          shutil.rmtree(self.test_dir)

      @patch("harness.runner.artifact_root")
      @patch("harness.runner.run_dir")
      @patch("harness.runner.resolve_run_id")
      @patch("harness.runner.load_criteria")
      @patch("harness.runner.validate_files_preflight")
      @patch("harness.runner.run_static_enum_check")
      def test_cmd_prepare_review_split_packets(self, mock_enum_check, mock_preflight, mock_load_criteria, mock_resolve_id, mock_run_dir, mock_art_root):
          mock_resolve_id.return_value = "run_123"
          mock_run_dir.return_value = self.run_dir
          mock_art_root.return_value = self.artifact_dir

          # Setup mock criteria file scope containing files from product, contract, and ai groups
          scope_files = [
              "시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "MVP_SCOPE.md",
              "API_SPEC.md", "openapi_draft.yaml", "DB_SCHEMA.md", "schema_draft.sql",
              "AI_ANALYSIS_SPEC.md", "시스템설계서.md"
          ]
          
          # Create fake source files in artifacts directory
          for filename in scope_files:
              (self.artifact_dir / filename).write_text(f"Content of {filename}", encoding="utf-8")

          mock_load_criteria.return_value = (
              Path("criteria_path"),
              {"criteria_version": "1.1", "review_scope": scope_files},
              "mock criteria text"
          )

          args = argparse.Namespace(file=None, run_id=None)

          # Execute the command
          cmd_prepare_review(args)

          # Check that individual group packets exist
          product_packet = self.run_dir / "work" / "review_packet_product.md"
          contract_packet = self.run_dir / "work" / "review_packet_contract.md"
          ai_packet = self.run_dir / "work" / "review_packet_ai.md"
          
          self.assertTrue(product_packet.exists())
          self.assertTrue(contract_packet.exists())
          self.assertTrue(ai_packet.exists())

          # Check contents of the packets
          product_content = product_packet.read_text(encoding="utf-8")
          self.assertIn("시스템정의서.md", product_content)
          self.assertNotIn("API_SPEC.md", product_content)

          contract_content = contract_packet.read_text(encoding="utf-8")
          self.assertIn("API_SPEC.md", contract_content)
          self.assertNotIn("시스템정의서.md", contract_content)

          ai_content = ai_packet.read_text(encoding="utf-8")
          self.assertIn("AI_ANALYSIS_SPEC.md", ai_content)
          self.assertNotIn("시스템정의서.md", ai_content)

          # Verify manifest
          manifest_path = self.run_dir / "manifest.json"
          self.assertTrue(manifest_path.exists())
          manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

          self.assertIn("review_product", manifest["work_packets"])
          self.assertIn("review_contract", manifest["work_packets"])
          self.assertIn("review_ai", manifest["work_packets"])
          self.assertNotIn("review", manifest["work_packets"])

          self.assertEqual(manifest["work_packets"]["review_product"]["path"], "work/review_packet_product.md")
  ```

---

### Task 3: Verify and Commit

- [ ] **Step 1: Run unit tests**
  Run the test suite:
  `python3 -m unittest discover -s harness/tests`
  Ensure all 42+ tests pass.

- [ ] **Step 2: Check git status and stage changes**
  Stage `harness/runner.py` and the new test file `harness/tests/test_prepare_review.py`.

- [ ] **Step 3: Commit the changes**
  Run:
  `git commit -m "feat: support multi-pass review split packets (product, contract, ai)"`
