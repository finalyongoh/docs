import unittest
import tempfile
import json
import argparse
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
from harness.runner import get_revision_path, get_output_ref, record_manifest_output, main

class TestRevision(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dir_path = Path(self.temp_dir.name)
        real_schemas = Path(__file__).resolve().parent.parent / "schemas"
        shutil.copytree(real_schemas, self.dir_path / "harness" / "schemas")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_get_revision_path_new_file(self):
        base_path = self.dir_path / "test_file.txt"
        resolved = get_revision_path(base_path)
        self.assertEqual(resolved, base_path)

    def test_get_revision_path_existing_file(self):
        base_path = self.dir_path / "test_file.txt"
        base_path.write_text("v1", encoding="utf-8")
        
        resolved = get_revision_path(base_path)
        expected = self.dir_path / "test_file_v2.txt"
        self.assertEqual(resolved, expected)

    def test_get_revision_path_multiple_existing(self):
        base_path = self.dir_path / "test_file.txt"
        base_path.write_text("v1", encoding="utf-8")
        (self.dir_path / "test_file_v2.txt").write_text("v2", encoding="utf-8")
        
        resolved = get_revision_path(base_path)
        expected = self.dir_path / "test_file_v3.txt"
        self.assertEqual(resolved, expected)

    def test_record_manifest_output_first_time(self):
        manifest = {}
        path_rec = {"path": "outputs/review_result.json", "sha256": "123"}
        record_manifest_output(manifest, "review_result_json", path_rec)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec])

    def test_record_manifest_output_convert_existing_dict(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": path_rec1
            }
        }
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        record_manifest_output(manifest, "review_result_json", path_rec2)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec1, path_rec2])

    def test_record_manifest_output_append_to_list(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": [path_rec1]
            }
        }
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        record_manifest_output(manifest, "review_result_json", path_rec2)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec1, path_rec2])

    def test_get_output_ref_dict(self):
        path_rec = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": path_rec
            }
        }
        ref = get_output_ref(manifest, "review_result_json")
        self.assertEqual(ref, path_rec)

    def test_get_output_ref_list(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        manifest = {
            "outputs": {
                "review_result_json": [path_rec1, path_rec2]
            }
        }
        ref = get_output_ref(manifest, "review_result_json")
        self.assertEqual(ref, path_rec2)

    def test_get_output_ref_none(self):
        manifest = {}
        ref = get_output_ref(manifest, "non_existent")
        self.assertIsNone(ref)

    @patch("harness.runner.root_dir")
    def test_record_review_fails_without_pass_name(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }), encoding="utf-8")
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # When --pass-name is omitted, it should fail with SystemExit (argparse)
        with patch("sys.stderr"): # suppress stderr output during test
            with self.assertRaises(SystemExit):
                main([
                    "record-review",
                    "--run-id", run_id,
                    "--review-json", str(json_file),
                    "--review-md", str(md_file),
                    "--fix-plan-md", str(plan_file)
                ])

    @patch("harness.runner.root_dir")
    def test_record_review_succeeds_with_pass_name(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }), encoding="utf-8")
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # Run record-review with --pass-name product
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "product"
        ])
        
        # Verify output files
        outputs_dir = rdir / "outputs"
        self.assertTrue((outputs_dir / "review_product.json").exists())
        self.assertTrue((outputs_dir / "review_product.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_product.md").exists())
        
        # Read and check manifest
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "product_review_recorded")
        self.assertIn("review_product_json", manifest["outputs"])
        self.assertIn("review_product", manifest["outputs"])
        self.assertIn("fix_plan_product", manifest["outputs"])

    @patch("harness.runner.root_dir")
    def test_record_review_multiple_passes_separate_files(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest = {
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # 1. Run for product pass
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "product"
        ])
        
        # 2. Run for contract pass
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "contract"
        ])
        
        # Verify both outputs exist in outputs_dir
        outputs_dir = rdir / "outputs"
        self.assertTrue((outputs_dir / "review_product.json").exists())
        self.assertTrue((outputs_dir / "review_contract.json").exists())
        self.assertTrue((outputs_dir / "review_product.md").exists())
        self.assertTrue((outputs_dir / "review_contract.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_product.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_contract.md").exists())
        
        # Read and check manifest has outputs for both, and status is of the last run
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "contract_review_recorded")
        self.assertIn("review_product_json", manifest["outputs"])
        self.assertIn("review_contract_json", manifest["outputs"])

    @patch("harness.runner.root_dir")
    def test_record_review_synchronizes_version_suffixes(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }), encoding="utf-8")
        
        # Manually create the outputs directory and ONLY the json file
        outputs_dir = rdir / "outputs"
        outputs_dir.mkdir(exist_ok=True)
        (outputs_dir / "review_product.json").write_text("{}", encoding="utf-8")
        # Do NOT create review_product.md or fix_plan_product.md
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # Run record-review
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "product"
        ])
        
        # Assert that all three targets got the _v2 suffix consistently
        self.assertTrue((outputs_dir / "review_product_v2.json").exists())
        self.assertTrue((outputs_dir / "review_product_v2.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_product_v2.md").exists())
        
        # Also, check that non-v2 versions of md and plan were NOT created
        self.assertFalse((outputs_dir / "review_product.md").exists())
        self.assertFalse((outputs_dir / "fix_plan_product.md").exists())

