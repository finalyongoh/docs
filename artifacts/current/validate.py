import json, re
from jsonschema import Draft202012Validator

path = "AI_ANALYSIS_SPEC.md"
with open(path, "r") as f:
    content = f.read()

blocks = re.findall(r"```json\n(.*?)\n```", content, re.DOTALL)
schemas = [b for b in blocks if '"$schema"' in b]

print(f"Found {len(schemas)} schemas.")
for i, schema_str in enumerate(schemas):
    try:
        schema = json.loads(schema_str)
        Draft202012Validator.check_schema(schema)
        print(f"Schema {i+1} ({schema.get('title')}) is valid.")
    except Exception as e:
        print(f"Schema {i+1} INVALID: {e}")
