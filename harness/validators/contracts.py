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
    
    check_matches = re.findall(r"(?i)check\s*\(\s*(\w+)\s+in\s*\(([^)]+)\)\)", content)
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

def compare_enums(src_enums: dict[str, set[str]], target_enums: dict[str, set[str]], mappings: dict[str, str]) -> dict[str, dict]:
    mismatches = {}
    for src_key, target_key in mappings.items():
        src_vals = src_enums.get(src_key, set())
        target_vals = target_enums.get(target_key, set())
        if src_vals and target_vals and src_vals != target_vals:
            mismatches[src_key] = {
                "src_key": src_key,
                "target_key": target_key,
                "src_only": src_vals - target_vals,
                "target_only": target_vals - src_vals
            }
    return mismatches
