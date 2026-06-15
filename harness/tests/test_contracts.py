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
        self.assertEqual(enums.get("UserResponse.sub_status"), {"YES", "NO"})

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
