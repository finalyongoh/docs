import yaml
import re

def extract_openapi_enums(content: str) -> dict[str, set[str]]:
    data = yaml.safe_load(content) or {}
    enums = {}
    def traverse(d):
        if not isinstance(d, dict):
            return
        for k, v in d.items():
            if k == "enum" and isinstance(v, list):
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
    matches = re.findall(r"(?i)create\s+type\s+(\w+)\s+as\s+enum\s*\(([^)]+)\)", content)
    for name, vals in matches:
        val_set = {v.strip().strip("'").strip('"') for v in vals.split(",")}
        enums[name] = val_set
    
    check_matches = re.findall(r"(?i)check\s*\(\s*(\w+)\s+in\s*\(([^)]+)\)\s*\)", content)
    for col, vals in check_matches:
        val_set = {v.strip().strip("'").strip('"') for v in vals.split(",")}
        enums[col] = val_set
    return enums

def extract_markdown_enums(content: str) -> dict[str, set[str]]:
    enums = {}
    lines = content.splitlines()
    for line in lines:
        parts = line.split("|")
        if len(parts) < 3:
            continue
        field_name = parts[1].strip().strip("`").strip()
        if not re.search(r"(?:Status|severity|status)$", field_name, re.IGNORECASE):
            continue
        
        # Determine where the values are
        if len(parts) >= 5 and parts[2].strip().strip("`").strip().lower() == "enum":
            values_str = parts[4]
        else:
            values_str = parts[2]
            
        vals = {v.strip() for v in re.split(r",|\s", values_str) if v.strip()}
        # Only keep if they are valid identifier-like values (no Korean characters, etc.)
        if vals and all(re.match(r"^[A-Za-z0-9_]+$", v) for v in vals):
            enums[field_name] = vals
    return enums

def compare_enums(
    op_enums: dict[str, set[str]],
    sql_enums: dict[str, set[str]],
    mappings: dict[str, str],
    md_enums: dict[str, set[str]] = None
) -> dict[str, dict]:
    mismatches = {}
    for op_key, sql_key in mappings.items():
        op_vals = op_enums.get(op_key, set())
        sql_vals = sql_enums.get(sql_key, set())
        
        if md_enums is None:
            # Two-way comparison: OpenAPI vs SQL
            if op_vals != sql_vals:
                mismatches[op_key] = {
                    "op_key": op_key,
                    "sql_key": sql_key,
                    "openapi": op_vals,
                    "sql": sql_vals,
                    "markdown": set()
                }
        else:
            # Three-way comparison: OpenAPI vs SQL vs Markdown
            md_vals = md_enums.get(op_key, set())
            if not md_vals:
                md_vals = md_enums.get(op_key.lower(), set())
                
            if op_vals != sql_vals or op_vals != md_vals or sql_vals != md_vals:
                mismatches[op_key] = {
                    "op_key": op_key,
                    "sql_key": sql_key,
                    "openapi": op_vals,
                    "sql": sql_vals,
                    "markdown": md_vals
                }
    return mismatches
