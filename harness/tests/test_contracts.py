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

    def test_extract_openapi_enums_nested(self):
        yaml_content = """
        components:
          schemas:
            UserResponse:
              type: object
              properties:
                status:
                  type: string
                  enum: [ACTIVE, INACTIVE]
                sub_info:
                  oneOf:
                    - type: object
                      properties:
                        sub_status:
                          type: string
                          enum: ["YES", "NO"]
        """
        enums = extract_openapi_enums(yaml_content)
        self.assertEqual(enums.get("UserResponse.status"), {"ACTIVE", "INACTIVE"})
        self.assertEqual(enums.get("UserResponse.sub_info.sub_status"), {"YES", "NO"})

    def test_extract_sql_enums(self):
        sql_content = "CREATE TYPE status_type AS ENUM ('PUBLIC', 'HIDDEN');"
        enums = extract_sql_enums(sql_content)
        self.assertEqual(enums.get("status_type"), {"PUBLIC", "HIDDEN"})

    def test_extract_sql_enums_table_qualified(self):
        sql_content = """
        CREATE TABLE users (
            id uuid,
            status varchar(30),
            CONSTRAINT chk_users_status CHECK (status IN ('ACTIVE', 'INACTIVE'))
        );
        """
        enums = extract_sql_enums(sql_content)
        self.assertEqual(enums.get("users.status"), {"ACTIVE", "INACTIVE"})

    def test_extract_markdown_enums(self):
        md_content = "| Status | PUBLIC, HIDDEN |"
        enums = extract_markdown_enums(md_content)
        self.assertEqual(enums.get("Unknown.Status"), {"PUBLIC", "HIDDEN"})

    def test_extract_markdown_enums_dynamic_header(self):
        md_content = """
        ### UserResponse
        | 필드명 | 타입 | 설명 |
        |---|---|---|
        | `status` | enum | ACTIVE, INACTIVE |
        """
        enums = extract_markdown_enums(md_content)
        self.assertEqual(enums.get("UserResponse.status"), {"ACTIVE", "INACTIVE"})

    def test_compare_enums(self):
        open_enums = {"UserResponse.status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {"users.status": {"PUBLIC", "HIDDEN", "EXCLUDED"}}
        mismatches = compare_enums(open_enums, sql_enums, {"UserResponse.status": "users.status"})
        self.assertIn("UserResponse.status", mismatches)

    def test_compare_enums_three_way(self):
        open_enums = {"UserResponse.status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {"users.status": {"PUBLIC", "HIDDEN"}}
        md_enums = {"UserResponse.status": {"PUBLIC", "HIDDEN"}}
        mismatches = compare_enums(open_enums, sql_enums, {"UserResponse.status": "users.status"}, md_enums)
        self.assertEqual(mismatches, {})
        
        # Now introduce a mismatch in Markdown
        md_enums = {"UserResponse.status": {"PUBLIC", "HIDDEN", "OTHER"}}
        mismatches = compare_enums(open_enums, sql_enums, {"UserResponse.status": "users.status"}, md_enums)
        self.assertIn("UserResponse.status", mismatches)
        self.assertEqual(mismatches["UserResponse.status"]["markdown"], {"PUBLIC", "HIDDEN", "OTHER"})

    def test_compare_enums_missing(self):
        open_enums = {"UserResponse.status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {}  # completely missing in SQL
        md_enums = {"UserResponse.status": {"PUBLIC", "HIDDEN"}}
        mismatches = compare_enums(open_enums, sql_enums, {"UserResponse.status": "users.status"}, md_enums)
        self.assertIn("UserResponse.status", mismatches)
        self.assertEqual(mismatches["UserResponse.status"]["sql"], set())

    def test_compare_enums_case_insensitive(self):
        open_enums = {"userresponse.status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {"USERS.STATUS": {"PUBLIC", "HIDDEN"}}
        md_enums = {"UserResponse.Status": {"PUBLIC", "HIDDEN"}}
        mismatches = compare_enums(open_enums, sql_enums, {"UserResponse.status": "users.status"}, md_enums)
        self.assertEqual(mismatches, {})

    def test_extract_openapi_enums_deeply_nested(self):
        yaml_content = """
        components:
          schemas:
            UserResponse:
              type: object
              properties:
                profile:
                  type: object
                  properties:
                    status:
                      type: string
                      enum: [ACTIVE, INACTIVE]
        """
        enums = extract_openapi_enums(yaml_content)
        self.assertEqual(enums.get("UserResponse.profile.status"), {"ACTIVE", "INACTIVE"})

    def test_extract_sql_enums_with_comments(self):
        sql_content = """
        -- CREATE TYPE status_type AS ENUM ('PUBLIC', 'HIDDEN');
        /*
        CREATE TABLE users (
            id uuid,
            status varchar(30),
            CONSTRAINT chk_users_status CHECK (status IN ('ACTIVE', 'INACTIVE'))
        );
        */
        CREATE TYPE status_type_valid AS ENUM ('ACTIVE', 'INACTIVE');
        """
        enums = extract_sql_enums(sql_content)
        self.assertNotIn("status_type", enums)
        self.assertNotIn("users.status", enums)
        self.assertEqual(enums.get("status_type_valid"), {"ACTIVE", "INACTIVE"})



import tempfile
import shutil
import json
from pathlib import Path
from unittest.mock import patch

class TestContractGates(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        self.artifact_dir = self.test_dir / "artifacts" / "current"
        self.artifact_dir.mkdir(parents=True)
        self.run_dir = self.test_dir / "harness" / "runs" / "run_123"
        self.run_dir.mkdir(parents=True)
        (self.run_dir / "outputs").mkdir()
        (self.run_dir / "work").mkdir()
        
    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_parse_contract_mappings_successfully(self):
        # We check if run_contract_static_check_from_yaml parses the mappings successfully
        contracts_dir = self.test_dir / "harness" / "contracts"
        contracts_dir.mkdir(parents=True)
        yaml_path = contracts_dir / "contract_mappings.yaml"
        yaml_path.write_text("""
mappings:
  - id: RepositoryDetailResponse.visibilityStatus
    severity: Major
    sources:
      openapi:
        schema: RepositoryDetailResponse.visibilityStatus
      markdown:
        dto:
          - RepositoryDetailResponse.visibilityStatus
      sql:
        table: repositories
        column: visibility_status
    compare:
      enum_values: exact
""", encoding="utf-8")
        
        # Write dummy files
        op_content = "components:\n  schemas:\n    RepositoryDetailResponse:\n      properties:\n        visibilityStatus:\n          enum: [PUBLIC, PRIVATE]"
        sql_content = "CREATE TABLE repositories (visibility_status varchar(30) CHECK (visibility_status IN ('PUBLIC', 'PRIVATE')));"
        md_content = "### RepositoryDetailResponse\n| 필드명 | 타입 | 설명 |\n| visibilityStatus | enum | PUBLIC, PRIVATE |"
        
        from harness.validators.contracts import run_contract_static_check_from_yaml
        findings = run_contract_static_check_from_yaml(op_content, sql_content, md_content, str(yaml_path))
        self.assertEqual(len(findings), 0)
        
        # Test mismatch
        md_content_mismatch = "### RepositoryDetailResponse\n| 필드명 | 타입 | 설명 |\n| visibilityStatus | enum | PUBLIC, HIDDEN |"
        findings = run_contract_static_check_from_yaml(op_content, sql_content, md_content_mismatch, str(yaml_path))
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "RepositoryDetailResponse.visibilityStatus")
        self.assertEqual(findings[0]["severity"], "Major")

    @patch("harness.runner.root_dir")
    @patch("harness.runner.artifact_root")
    def test_prepare_review_gate_injection(self, mock_artifact_root, mock_root_dir):
        mock_root_dir.return_value = self.test_dir
        mock_artifact_root.return_value = self.artifact_dir
        
        contracts_dir = self.test_dir / "harness" / "contracts"
        contracts_dir.mkdir(parents=True)
        yaml_path = contracts_dir / "contract_mappings.yaml"
        yaml_path.write_text("""
mappings:
  - id: RepositoryDetailResponse.visibilityStatus
    severity: Major
    sources:
      openapi:
        schema: RepositoryDetailResponse.visibilityStatus
      markdown:
        dto:
          - RepositoryDetailResponse.visibilityStatus
      sql:
        table: repositories
        column: visibility_status
    compare:
      enum_values: exact
""", encoding="utf-8")

        # Write mismatched drafts
        (self.artifact_dir / "openapi_draft.yaml").write_text("components:\n  schemas:\n    RepositoryDetailResponse:\n      properties:\n        visibilityStatus:\n          enum: [PUBLIC, PRIVATE]", encoding="utf-8")
        (self.artifact_dir / "schema_draft.sql").write_text("CREATE TABLE repositories (visibility_status varchar(30) CHECK (visibility_status IN ('PUBLIC', 'PRIVATE')));", encoding="utf-8")
        (self.artifact_dir / "API_SPEC.md").write_text("### RepositoryDetailResponse\n| 필드명 | 타입 | 설명 |\n| visibilityStatus | enum | PUBLIC, HIDDEN |", encoding="utf-8")
        
        contract_packet = self.run_dir / "work" / "review_packet_contract.md"
        contract_packet.write_text("Contract Packet Content", encoding="utf-8")
        
        manifest_path = self.run_dir / "manifest.json"
        manifest_path.write_text("{}", encoding="utf-8")

        from harness.runner import run_static_enum_check
        run_static_enum_check(self.run_dir)
        
        # 1. Check outputs/static_findings.json
        findings_json_path = self.run_dir / "outputs" / "static_findings.json"
        self.assertTrue(findings_json_path.exists())
        findings_data = json.loads(findings_json_path.read_text(encoding="utf-8"))
        self.assertEqual(len(findings_data["findings"]), 1)
        self.assertEqual(findings_data["findings"][0]["id"], "RepositoryDetailResponse.visibilityStatus")

        # 2. Check [정적 계약 불일치 자동 생성 이슈] injection
        contract_content = contract_packet.read_text(encoding="utf-8")
        self.assertIn("[정적 계약 불일치 자동 생성 이슈]", contract_content)
        self.assertIn("RepositoryDetailResponse.visibilityStatus", contract_content)

    def test_merge_review_and_prepare_fix_assertions(self):
        findings_json_path = self.run_dir / "outputs" / "static_findings.json"
        findings_json_path.write_text(json.dumps({
            "findings": [
                {
                    "id": "RepositoryDetailResponse.visibilityStatus",
                    "severity": "Major",
                    "openapi": ["PUBLIC", "PRIVATE"],
                    "sql": ["PUBLIC", "PRIVATE"],
                    "markdown": ["PUBLIC", "HIDDEN"]
                }
            ]
        }), encoding="utf-8")
        
        from harness.runner import check_static_findings_tracked
        
        # Case 1: Issue NOT tracked -> raises SystemExit
        issues_not_tracked = [
            {"id": "issue_1", "summary": "Some other issue", "reason": "No relevance"}
        ]
        with self.assertRaises(SystemExit):
            check_static_findings_tracked(self.run_dir, issues_not_tracked)
            
        # Case 2: Issue tracked -> does NOT raise
        issues_tracked = [
            {"id": "RepositoryDetailResponse.visibilityStatus", "summary": "Mismatch", "reason": "Reason"}
        ]
        try:
            check_static_findings_tracked(self.run_dir, issues_tracked)
        except SystemExit:
            self.fail("check_static_findings_tracked raised SystemExit unexpectedly")

    @patch("harness.runner.root_dir")
    @patch("harness.runner.artifact_root")
    def test_recheck_and_final_validation_gate(self, mock_artifact_root, mock_root_dir):
        mock_root_dir.return_value = self.test_dir
        mock_artifact_root.return_value = self.artifact_dir
        
        contracts_dir = self.test_dir / "harness" / "contracts"
        contracts_dir.mkdir(parents=True)
        yaml_path = contracts_dir / "contract_mappings.yaml"
        yaml_path.write_text("""
mappings:
  - id: RepositoryDetailResponse.visibilityStatus
    severity: Major
    sources:
      openapi:
        schema: RepositoryDetailResponse.visibilityStatus
      markdown:
        dto:
          - RepositoryDetailResponse.visibilityStatus
      sql:
        table: repositories
        column: visibility_status
    compare:
      enum_values: exact
""", encoding="utf-8")

        # 1. Mismatch still present in artifact_root -> raise SystemExit
        (self.artifact_dir / "openapi_draft.yaml").write_text("components:\n  schemas:\n    RepositoryDetailResponse:\n      properties:\n        visibilityStatus:\n          enum: [PUBLIC, PRIVATE]", encoding="utf-8")
        (self.artifact_dir / "schema_draft.sql").write_text("CREATE TABLE repositories (visibility_status varchar(30) CHECK (visibility_status IN ('PUBLIC', 'PRIVATE')));", encoding="utf-8")
        (self.artifact_dir / "API_SPEC.md").write_text("### RepositoryDetailResponse\n| 필드명 | 타입 | 설명 |\n| visibilityStatus | enum | PUBLIC, HIDDEN |", encoding="utf-8")
        
        from harness.runner import check_unresolved_static_findings
        with self.assertRaises(SystemExit):
            check_unresolved_static_findings(self.run_dir)
            
        # 2. Mismatch resolved in artifact_root -> does NOT raise
        (self.artifact_dir / "API_SPEC.md").write_text("### RepositoryDetailResponse\n| 필드명 | 타입 | 설명 |\n| visibilityStatus | enum | PUBLIC, PRIVATE |", encoding="utf-8")
        try:
            check_unresolved_static_findings(self.run_dir)
        except SystemExit:
            self.fail("check_unresolved_static_findings raised SystemExit unexpectedly on resolved mismatch")

    def test_check_static_findings_tracked_normalized(self):
        findings_json_path = self.run_dir / "outputs" / "static_findings.json"
        findings_json_path.write_text(json.dumps({
            "findings": [
                {
                    "id": "CommentResponse.status",
                    "severity": "Major"
                }
            ]
        }), encoding="utf-8")
        
        from harness.runner import check_static_findings_tracked
        
        issues_tracked = [
            {"id": "issue_1", "summary": "CommentResponse status discrepancy check", "reason": "Reason"}
        ]
        try:
            check_static_findings_tracked(self.run_dir, issues_tracked)
        except SystemExit:
            self.fail("check_static_findings_tracked failed on normalized match")

    def test_parse_contract_mappings_defensive(self):
        contracts_dir = self.test_dir / "harness" / "contracts"
        contracts_dir.mkdir(parents=True, exist_ok=True)
        yaml_path = contracts_dir / "contract_mappings_null.yaml"
        yaml_path.write_text("""
mappings:
  - id: RepositoryDetailResponse.visibilityStatus
    severity: Major
    sources: null
""", encoding="utf-8")
        from harness.validators.contracts import run_contract_static_check_from_yaml
        findings = run_contract_static_check_from_yaml("{}", "", "", str(yaml_path))
        self.assertEqual(len(findings), 0)

    def test_openapi_parser_non_dict_safe(self):
        from harness.validators.contracts import extract_openapi_enums
        enums = extract_openapi_enums("[]")
        self.assertEqual(enums, {})

    def test_parse_contract_mappings_defensive_non_dict(self):
        contracts_dir = self.test_dir / "harness" / "contracts"
        contracts_dir.mkdir(parents=True, exist_ok=True)
        yaml_path = contracts_dir / "contract_mappings_non_dict.yaml"
        yaml_path.write_text("""
mappings:
  - "malformed string mapping"
""", encoding="utf-8")
        from harness.validators.contracts import run_contract_static_check_from_yaml
        findings = run_contract_static_check_from_yaml("{}", "", "", str(yaml_path))
        self.assertEqual(len(findings), 0)

    def test_check_static_findings_tracked_malformed_findings(self):
        findings_json_path = self.run_dir / "outputs" / "static_findings.json"
        findings_json_path.write_text(json.dumps({
            "findings": [
                "malformed_finding_string",
                {
                    "severity": "Major" # missing id
                }
            ]
        }), encoding="utf-8")
        
        from harness.runner import check_static_findings_tracked
        try:
            check_static_findings_tracked(self.run_dir, [])
        except SystemExit:
            self.fail("check_static_findings_tracked failed on malformed or missing id findings")



