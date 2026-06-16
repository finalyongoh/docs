import yaml
import re

def extract_openapi_enums(content: str) -> dict[str, set[str]]:
    try:
        data = yaml.safe_load(content) or {}
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}
    enums = {}
    def traverse(d, parent_name=None):
        if isinstance(d, dict):
            if "enum" in d and isinstance(d["enum"], list):
                if parent_name:
                    enums[parent_name] = set(d["enum"])
            
            for k, v in d.items():
                if k == "properties" and isinstance(v, dict) and parent_name:
                    for prop_name, prop_val in v.items():
                        if isinstance(prop_val, dict) and "enum" in prop_val and isinstance(prop_val["enum"], list):
                            enums[f"{parent_name}.{prop_name}"] = set(prop_val["enum"])
                
                if k == "properties":
                    new_parent = parent_name
                else:
                    new_parent = f"{parent_name}.{k}" if parent_name else k
                if isinstance(v, dict):
                    traverse(v, new_parent)
                elif isinstance(v, list):
                    for item in v:
                        traverse(item, parent_name)
        elif isinstance(d, list):
            for item in d:
                traverse(item, parent_name)

    schemas = data.get("components", {}).get("schemas", {})
    for schema_name, schema_val in schemas.items():
        if isinstance(schema_val, dict):
            if "enum" in schema_val and isinstance(schema_val["enum"], list):
                enums[schema_name] = set(schema_val["enum"])
            else:
                traverse(schema_val, schema_name)
        
    return enums

def extract_sql_enums(content: str) -> dict[str, set[str]]:
    # Strip single line comments
    content = re.sub(r"--.*", "", content)
    # Strip multi line comments
    content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
    enums = {}
    matches = re.findall(r"(?i)create\s+type\s+(\w+)\s+as\s+enum\s*\(([^)]+)\)", content)
    for name, vals in matches:
        val_set = {v.strip().strip("'").strip('"') for v in vals.split(",")}
        enums[name] = val_set
    
    table_blocks = re.findall(r"(?i)create\s+table\s+(\w+)\s*\(([^;]+)\);", content)
    for table_name, table_body in table_blocks:
        check_matches = re.findall(r"(?i)check\s*\(\s*(\w+)\s+in\s*\(([^)]+)\)\s*\)", table_body)
        for col, vals in check_matches:
            val_set = {v.strip().strip("'").strip('"') for v in vals.split(",")}
            enums[f"{table_name}.{col}"] = val_set
    return enums

def extract_markdown_enums(content: str) -> dict[str, set[str]]:
    enums = {}
    lines = content.splitlines()
    dto_name = "Unknown"
    
    field_idx = 1
    type_idx = 2
    val_idx = 4
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("### "):
            dto_name = stripped.replace("### ", "").strip()
            continue
            
        parts = line.split("|")
        if len(parts) < 3:
            continue
            
        if all(re.match(r"^[-:\s]*$", p) for p in parts[1:-1] if p.strip()):
            continue
            
        clean_parts = [p.strip() for p in parts]
        lower_parts = [p.lower() for p in clean_parts]
        is_header = False
        for idx, col in enumerate(lower_parts):
            if col in ["필드명", "field", "name", "필드"]:
                field_idx = idx
                is_header = True
            elif col in ["타입", "type"]:
                type_idx = idx
                is_header = True
            elif col in ["설명", "description", "values", "allowed values"]:
                val_idx = idx
                is_header = True
        
        if is_header:
            continue
            
        curr_field_idx = field_idx
        curr_val_idx = val_idx
        curr_type_idx = type_idx
        
        if len(clean_parts) < 5:
            curr_field_idx = 1
            curr_val_idx = 2
            curr_type_idx = 2
            
        if len(clean_parts) <= max(curr_field_idx, curr_val_idx):
            continue
            
        field_name = clean_parts[curr_field_idx].strip("`").strip()
        if not re.search(r"(?:Status|severity|status)$", field_name, re.IGNORECASE):
            continue
            
        field_type = clean_parts[curr_type_idx].strip("`").strip().lower()
        if field_type == "enum" or len(clean_parts) < 5:
            values_str = clean_parts[curr_val_idx]
        else:
            values_str = clean_parts[curr_val_idx]
            
        vals = {v.strip() for v in re.split(r",|\s", values_str) if v.strip()}
        if vals and all(re.match(r"^[A-Za-z0-9_]+$", v) for v in vals):
            enums[f"{dto_name}.{field_name}"] = vals
            
    return enums

def compare_enums(
    op_enums: dict[str, set[str]],
    sql_enums: dict[str, set[str]],
    mappings: dict[str, str],
    md_enums: dict[str, set[str]] = None
) -> dict[str, dict]:
    mismatches = {}
    op_lower = {k.lower(): v for k, v in op_enums.items()}
    sql_lower = {k.lower(): v for k, v in sql_enums.items()}
    md_lower = {k.lower(): v for k, v in md_enums.items()} if md_enums is not None else {}

    for op_key, sql_key in mappings.items():
        op_vals = op_lower.get(op_key.lower(), set())
        sql_vals = sql_lower.get(sql_key.lower(), set())
        
        if md_enums is None:
            if op_vals != sql_vals:
                mismatches[op_key] = {
                    "op_key": op_key,
                    "sql_key": sql_key,
                    "openapi": op_vals,
                    "sql": sql_vals,
                    "markdown": set()
                }
        else:
            md_vals = md_lower.get(op_key.lower(), set())
                
            if op_vals != sql_vals or op_vals != md_vals or sql_vals != md_vals:
                mismatches[op_key] = {
                    "op_key": op_key,
                    "sql_key": sql_key,
                    "openapi": op_vals,
                    "sql": sql_vals,
                    "markdown": md_vals
                }
    return mismatches


def run_contract_static_check_from_yaml(
    openapi_content: str,
    sql_content: str,
    markdown_content: str,
    yaml_path: str
) -> list[dict]:
    try:
        with open(yaml_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f) or {}
    except Exception as e:
        raise SystemExit(f"[Error] Failed to parse contract mappings YAML: {e}")
    
    mappings = config.get("mappings", [])
    
    op_enums = extract_openapi_enums(openapi_content)
    sql_enums = extract_sql_enums(sql_content)
    md_enums = extract_markdown_enums(markdown_content)
    
    op_lower = {k.lower(): v for k, v in op_enums.items()}
    sql_lower = {k.lower(): v for k, v in sql_enums.items()}
    md_lower = {k.lower(): v for k, v in md_enums.items()}
    
    findings = []
    
    for mapping in mappings:
        if not isinstance(mapping, dict):
            continue
        mapping_id = mapping.get("id")
        severity = mapping.get("severity", "Major")
        sources = mapping.get("sources") or {}
        
        op_schema = (sources.get("openapi") or {}).get("schema", "")
        op_vals = op_lower.get(op_schema.lower(), set()) if op_schema else set()
        
        sql_table = (sources.get("sql") or {}).get("table", "")
        sql_column = (sources.get("sql") or {}).get("column", "")
        sql_key = f"{sql_table}.{sql_column}" if sql_table and sql_column else ""
        sql_vals = sql_lower.get(sql_key.lower(), set()) if sql_key else set()
        
        md_dtos = (sources.get("markdown") or {}).get("dto", []) or []
        md_vals = set()
        for dto in md_dtos:
            if dto:
                md_vals.update(md_lower.get(dto.lower(), set()))
            
        compare_mode = (mapping.get("compare") or {}).get("enum_values", "exact")
        if compare_mode == "exact":
            if op_vals != sql_vals or op_vals != md_vals or sql_vals != md_vals:
                findings.append({
                    "id": mapping_id,
                    "severity": severity,
                    "openapi": sorted(list(op_vals)),
                    "sql": sorted(list(sql_vals)),
                    "markdown": sorted(list(md_vals))
                })
            
    return findings

