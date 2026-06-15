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
        self.artifact_dir = self.test_dir / "artifacts" / "current"
        self.artifact_dir.mkdir(parents=True)
        self.run_dir = self.test_dir / "harness" / "runs" / "run_123"

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    @patch("harness.runner.root_dir")
    @patch("harness.runner.prompt_metadata")
    @patch("harness.runner.prompt_path")
    @patch("harness.runner.run_dir")
    @patch("harness.runner.resolve_run_id")
    @patch("harness.runner.load_criteria")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_cmd_prepare_review_split_packets(self, mock_enum_check, mock_preflight, mock_load_criteria, mock_resolve_id, mock_run_dir, mock_prompt_path, mock_prompt_meta, mock_root_dir):
        mock_root_dir.return_value = self.test_dir
        mock_resolve_id.return_value = "run_123"
        mock_run_dir.return_value = self.run_dir
        mock_prompt_meta.return_value = {"version": "1.0", "path": "harness/prompts/reviewer_v1.md", "sha256": "dummy_hash"}

        mock_prompt_file = MagicMock()
        mock_prompt_file.read_text.return_value = "dummy prompt content"
        mock_prompt_path.return_value = mock_prompt_file

        # Setup mock criteria file scope containing files from product, contract, and ai groups
        scope_files = [
            "시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "MVP_SCOPE.md",
            "API_SPEC.md", "openapi_draft.yaml", "DB_SCHEMA.md", "schema_draft.sql",
            "AI_ANALYSIS_SPEC.md", "시스템설계서.md"
        ]
        
        # Create fake source files in artifacts directory
        for filename in scope_files:
            (self.artifact_dir / filename).write_text(f"Content of {filename}", encoding="utf-8")

        criteria_path = self.test_dir / "harness" / "policies" / "criteria_v1.1.yaml"
        criteria_path.parent.mkdir(parents=True, exist_ok=True)
        criteria_path.write_text("criteria_version: '1.1'\n", encoding="utf-8")

        mock_load_criteria.return_value = (
            criteria_path,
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
        self.assertNotIn("시스템설계서.md", product_content)

        contract_content = contract_packet.read_text(encoding="utf-8")
        self.assertIn("API_SPEC.md", contract_content)
        self.assertIn("시스템설계서.md", contract_content)
        self.assertNotIn("시스템정의서.md", contract_content)

        ai_content = ai_packet.read_text(encoding="utf-8")
        self.assertIn("AI_ANALYSIS_SPEC.md", ai_content)
        self.assertNotIn("시스템정의서.md", ai_content)
        self.assertNotIn("시스템설계서.md", ai_content)

        # Verify manifest
        manifest_path = self.run_dir / "manifest.json"
        self.assertTrue(manifest_path.exists())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertIn("review_product", manifest["work_packets"])
        self.assertIn("review_contract", manifest["work_packets"])
        self.assertIn("review_ai", manifest["work_packets"])
        self.assertNotIn("review", manifest["work_packets"])

        self.assertEqual(manifest["work_packets"]["review_product"]["path"], "work/review_packet_product.md")

    @patch("harness.runner.root_dir")
    @patch("harness.runner.prompt_metadata")
    @patch("harness.runner.prompt_path")
    @patch("harness.runner.run_dir")
    @patch("harness.runner.resolve_run_id")
    @patch("harness.runner.load_criteria")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_cmd_prepare_review_single_file_only_generates_one_packet(self, mock_enum_check, mock_preflight, mock_load_criteria, mock_resolve_id, mock_run_dir, mock_prompt_path, mock_prompt_meta, mock_root_dir):
        mock_root_dir.return_value = self.test_dir
        mock_resolve_id.return_value = "run_123"
        mock_run_dir.return_value = self.run_dir
        mock_prompt_meta.return_value = {"version": "1.0", "path": "harness/prompts/reviewer_v1.md", "sha256": "dummy_hash"}

        mock_prompt_file = MagicMock()
        mock_prompt_file.read_text.return_value = "dummy prompt content"
        mock_prompt_path.return_value = mock_prompt_file

        scope_files = ["시스템정의서.md"]
        (self.artifact_dir / "시스템정의서.md").write_text("Content of 시스템정의서.md", encoding="utf-8")

        criteria_path = self.test_dir / "harness" / "policies" / "criteria_v1.1.yaml"
        criteria_path.parent.mkdir(parents=True, exist_ok=True)
        criteria_path.write_text("criteria_version: '1.1'\n", encoding="utf-8")

        mock_load_criteria.return_value = (
            criteria_path,
            {"criteria_version": "1.1", "review_scope": ["시스템정의서.md", "API_SPEC.md"]},
            "mock criteria text"
        )

        # Request single file 시스템정의서.md
        args = argparse.Namespace(file="시스템정의서.md", run_id=None)

        # Execute
        cmd_prepare_review(args)

        # Check that product packet exists, but others do not
        product_packet = self.run_dir / "work" / "review_packet_product.md"
        contract_packet = self.run_dir / "work" / "review_packet_contract.md"
        ai_packet = self.run_dir / "work" / "review_packet_ai.md"

        self.assertTrue(product_packet.exists())
        self.assertFalse(contract_packet.exists())
        self.assertFalse(ai_packet.exists())

        # Verify manifest
        manifest_path = self.run_dir / "manifest.json"
        self.assertTrue(manifest_path.exists())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertIn("review_product", manifest["work_packets"])
        self.assertNotIn("review_contract", manifest["work_packets"])
        self.assertNotIn("review_ai", manifest["work_packets"])
        self.assertNotIn("review", manifest["work_packets"])

    @patch("harness.runner.resolve_run_id")
    @patch("harness.runner.get_run_dir_or_bridge")
    @patch("harness.runner.read_manifest")
    @patch("harness.runner.write_manifest")
    @patch("harness.runner.call_gemini_api")
    def test_cmd_run_provider_split_stages(self, mock_call_api, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        from harness.runner import cmd_run_provider
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.run_dir
        
        mock_read_manifest.return_value = {
            "work_packets": {
                "review_product": {"path": "work/review_packet_product.md", "sha256": "hash_product"}
            }
        }
        
        mock_call_api.return_value = "mock response"
        
        packet_path = self.run_dir / "work" / "review_packet_product.md"
        packet_path.parent.mkdir(parents=True, exist_ok=True)
        packet_path.write_text("prompt content", encoding="utf-8")

        args = argparse.Namespace(
            provider="gemini",
            stage="review_product",
            api_key="mock_key",
            json=False,
            model="gemini-1.5-flash",
            run_id=None
        )

        cmd_run_provider(args)

        mock_call_api.assert_called_once_with("prompt content", "mock_key", False, "gemini-1.5-flash")

