# Limitations of Preflight Validators:
# - SQL Validator: Does not parse full SQL grammar. It is a simple check that strips
#   single-line comments, splits statements by semicolons, and checks that parenthesis counts match.
#   Limitations: Can misbehave if string literals contain semicolons or parenthesis.
# - Markdown Validator: Simply counts triple backticks (```) to verify they are balanced.
#   Limitations: Can fail if triple backticks are used inside code block comments,
#   escaped backticks, or other non-standard text.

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
