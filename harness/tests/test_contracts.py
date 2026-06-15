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

    def test_extract_sql_enums_multiline_check(self):
        sql_content = """
        CONSTRAINT chk_status CHECK (
            status IN ('PUBLIC', 'HIDDEN')
        )
        """
        enums = extract_sql_enums(sql_content)
        self.assertEqual(enums.get("status"), {"PUBLIC", "HIDDEN"})

    def test_extract_markdown_enums(self):
        md_content = "| Status | PUBLIC, HIDDEN |"
        enums = extract_markdown_enums(md_content)
        self.assertEqual(enums.get("Status"), {"PUBLIC", "HIDDEN"})

    def test_compare_enums(self):
        open_enums = {"Status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {"status_type": {"PUBLIC", "HIDDEN", "EXCLUDED"}}
        mismatches = compare_enums(open_enums, sql_enums, {"Status": "status_type"})
        self.assertIn("Status", mismatches)

    def test_compare_enums_three_way(self):
        open_enums = {"Status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {"status_type": {"PUBLIC", "HIDDEN"}}
        md_enums = {"Status": {"PUBLIC", "HIDDEN"}}
        mismatches = compare_enums(open_enums, sql_enums, {"Status": "status_type"}, md_enums)
        self.assertEqual(mismatches, {})
        
        # Now introduce a mismatch in Markdown
        md_enums = {"Status": {"PUBLIC", "HIDDEN", "OTHER"}}
        mismatches = compare_enums(open_enums, sql_enums, {"Status": "status_type"}, md_enums)
        self.assertIn("Status", mismatches)
        self.assertEqual(mismatches["Status"]["markdown"], {"PUBLIC", "HIDDEN", "OTHER"})

    def test_compare_enums_missing(self):
        open_enums = {"Status": {"PUBLIC", "HIDDEN"}}
        sql_enums = {}  # completely missing in SQL
        md_enums = {"Status": {"PUBLIC", "HIDDEN"}}
        mismatches = compare_enums(open_enums, sql_enums, {"Status": "status_type"}, md_enums)
        self.assertIn("Status", mismatches)
        self.assertEqual(mismatches["Status"]["sql"], set())
