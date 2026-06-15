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
