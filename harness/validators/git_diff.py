import subprocess
import sys
from typing import List

def get_git_diff_files() -> List[str]:
    try:
        res = subprocess.run(["git", "diff", "HEAD", "--name-only"], capture_output=True, text=True, check=True)
        return [line.strip() for line in res.stdout.splitlines() if line.strip()]
    except Exception as e:
        print(f"[Warning] Failed to run git diff command: {e}", file=sys.stderr)
        return []

def verify_changed_files(changed_files: List[str], allowed_areas: List[str]) -> bool:
    area_map = {
        "db": ["DB_SCHEMA.md", "schema_draft.sql"],
        "api": ["API_SPEC.md", "openapi_draft.yaml"],
        "product_scope": ["MVP_SCOPE.md", "시스템정의서.md"],
        "system_design": ["시스템설계서.md"],
        "docs_only": ["요구사항정의서.md", "유즈케이스.md"]
    }
    for f in changed_files:
        base_name = f.split("/")[-1]
        is_allowed = False
        if not f.startswith("artifacts/current/"):
            is_allowed = True
        else:
            for area in allowed_areas:
                if base_name in area_map.get(area, []):
                    is_allowed = True
                    break
        if not is_allowed:
            return False
    return True
