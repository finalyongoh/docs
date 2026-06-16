from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

try:
    import jsonschema
except ImportError:
    jsonschema = None



from harness.validators.preflight import validate_yaml, validate_sql, validate_markdown
from harness.validators.contracts import extract_openapi_enums, extract_sql_enums, extract_markdown_enums, compare_enums
from harness.validators.git_diff import get_git_diff_files, verify_changed_files

RUNNER_VERSION = "0.5.0"
DEFAULT_ARTIFACTS = ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "시스템설계서.md"]
PROMPT_FILES = {
    "reviewer": "reviewer_v1.md",
    "fix_suggester": "fix_suggester_v1.md",
    "rechecker": "rechecker_v2.md",
    "criteria_improver": "criteria_improver_v1.md",
}
REVIEW_ISSUE_FIELDS = ["id", "category", "severity", "view", "location", "summary", "reason", "impact", "recommendation", "recheck_condition"]
FIX_FIELDS = ["id", "linked_issue_id", "target_artifact", "change_type", "proposed_change", "example", "rationale", "expected_effect", "recheck_condition"]
FIX_RISK_FIELDS = ["change_risk", "change_group_id", "risk_reason", "affected_areas", "requires_human_approval"]
FIX_LOG_FIELDS = ["change_group_id", "suggestion_ids", "change_risk", "status", "affected_files", "rationale"]
RECHECK_FIELDS = ["issue_id", "status", "recheck_condition", "atomic_conditions", "finding", "rationale", "action_required"]
VALID_CHANGE_RISKS = {"auto_fix", "approval_required", "question_required"}
VALID_FIX_STATUSES = {"auto_applied", "approval_pending", "question_pending", "approved_applied", "skipped"}


def root_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def _collect_provenance() -> dict:
    """Collect build provenance for manifest."""
    import platform
    import subprocess

    provenance: dict = {
        "python_version": platform.python_version(),
        "git_commit": "UNKNOWN",
        "git_branch": "UNKNOWN",
        "git_dirty_files": [],
    }
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True,
            cwd=str(root_dir()),
        ).stdout.strip()
        provenance["git_commit"] = commit

        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, check=True,
            cwd=str(root_dir()),
        ).stdout.strip()
        provenance["git_branch"] = branch

        dirty_raw = subprocess.run(
            ["git", "status", "--porcelain=v1", "-z"],
            capture_output=True, text=True, check=True,
            cwd=str(root_dir()),
        ).stdout
        provenance["git_dirty_files"] = [
            e[3:].strip() for e in dirty_raw.split("\0") if e.strip()
        ]
    except Exception:
        pass  # Leave defaults on any git failure
    return provenance


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as rf:
        for chunk in iter(lambda: rf.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_dirs() -> None:
    root = root_dir()
    for path in [
        root / "artifacts" / "current",
        root / "harness" / "policies",
        root / "harness" / "prompts",
        root / "harness" / "templates",
        root / "harness" / "schemas",
        root / "harness" / "runs",
    ]:
        path.mkdir(parents=True, exist_ok=True)


def artifact_root() -> Path:
    current = root_dir() / "artifacts" / "current"
    return current if current.exists() else root_dir()


def validate_files_preflight(files: list[str]) -> None:
    for filename in files:
        path = artifact_root() / filename
        content = path.read_text(encoding="utf-8")
        if filename.endswith(".yaml") or filename.endswith(".yml"):
            if not validate_yaml(content):
                raise SystemExit(f"[Error] YAML Preflight check failed for {filename}")
        elif filename.endswith(".sql"):
            if not validate_sql(content):
                raise SystemExit(f"[Error] SQL Preflight check failed for {filename}")
        elif filename.endswith(".md"):
            if not validate_markdown(content):
                raise SystemExit(f"[Error] Markdown Preflight check failed for {filename}")


def policy_dir() -> Path:
    return root_dir() / "harness" / "policies"


def prompt_dir() -> Path:
    return root_dir() / "harness" / "prompts"



def latest_criteria_path() -> Path:
    candidates: list[tuple[tuple[int, ...], Path]] = []
    for path in policy_dir().glob("criteria_v*.yaml"):
        match = re.fullmatch(r"criteria_v(\d+(?:\.\d+)*)\.yaml", path.name)
        if match:
            candidates.append((tuple(int(part) for part in match.group(1).split(".")), path))
    if not candidates:
        raise FileNotFoundError(f"No criteria_v*.yaml found under {policy_dir()}")
    return sorted(candidates)[-1][1]


def load_criteria() -> tuple[Path, dict[str, Any], str]:
    path = latest_criteria_path()
    text = path.read_text(encoding="utf-8")
    return path, yaml.safe_load(text) or {}, text


def criteria_path_for_version(version: str | None) -> Path:
    if version:
        candidate = policy_dir() / f"criteria_v{version}.yaml"
        if candidate.exists():
            return candidate
    return latest_criteria_path()


def prompt_path(name: str) -> Path:
    pdir = prompt_dir()
    versioned = pdir / PROMPT_FILES[name]
    if versioned.exists():
        return versioned
    legacy = pdir / f"{name}.md"
    if legacy.exists():
        return legacy
    raise FileNotFoundError(f"Prompt not found for {name}")


def prompt_metadata(name: str) -> dict[str, str]:
    path = prompt_path(name)
    return {
        "version": path.stem.rsplit("_v", 1)[-1] if "_v" in path.stem else "legacy",
        "path": str(path.relative_to(root_dir())),
        "sha256": sha256_file(path),
    }


def record_prompt(manifest: dict[str, Any], name: str) -> None:
    manifest.setdefault("prompts", {})[name] = prompt_metadata(name)


def generated_run_id(prefix: str) -> str:
    return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def resolve_run_id(args: argparse.Namespace, prefix: str) -> str:
    return args.run_id or getattr(args, "review_id", None) or generated_run_id(prefix)


def run_dir(run_id: str) -> Path:
    return root_dir() / "harness" / "runs" / run_id


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def safe_copy2(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() == dst.resolve():
        return
    shutil.copy2(src, dst)


def read_manifest(rdir: Path) -> dict[str, Any]:
    path = rdir / "manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"Run manifest not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_manifest(rdir: Path, manifest: dict[str, Any]) -> None:
    write_json(rdir / "manifest.json", manifest)


def path_record(path: Path, base: Path) -> dict[str, str]:
    return {"path": str(path.relative_to(base)), "sha256": sha256_file(path)}


def get_revision_path(base_path: Path) -> Path:
    if not base_path.exists():
        return base_path
    idx = 2
    while True:
        candidate = base_path.with_name(f"{base_path.stem}_v{idx}{base_path.suffix}")
        if not candidate.exists():
            return candidate
        idx += 1


def get_output_ref(manifest: dict[str, Any], key: str) -> dict[str, Any] | None:
    val = manifest.get("outputs", {}).get(key)
    if isinstance(val, list):
        return val[-1] if val else None
    return val


def record_manifest_output(manifest: dict[str, Any], key: str, path_rec: dict[str, str]) -> None:
    manifest.setdefault("outputs", {})
    val = manifest["outputs"].get(key)
    if isinstance(val, list):
        val.append(path_rec)
    elif isinstance(val, dict):
        manifest["outputs"][key] = [val, path_rec]
    else:
        manifest["outputs"][key] = [path_rec]



def source_files_from_criteria(criteria: dict[str, Any], requested_file: str | None) -> list[str]:
    if requested_file:
        return [requested_file]
    scope = criteria.get("review_scope")
    if isinstance(scope, list) and scope:
        return [str(item) for item in scope]
    return DEFAULT_ARTIFACTS[:]


def snapshot_inputs(files: list[str], rdir: Path) -> list[dict[str, str]]:
    src_root = artifact_root()
    input_dir = rdir / "inputs"
    input_dir.mkdir(parents=True, exist_ok=False)
    snapshots = []
    missing = []
    for filename in files:
        src = src_root / filename
        if not src.exists():
            missing.append(filename)
            continue
        dst = input_dir / filename
        dst.parent.mkdir(parents=True, exist_ok=True)
        safe_copy2(src, dst)
        snapshots.append({"name": filename, "source_path": str(src.relative_to(root_dir())), "snapshot_path": str(dst.relative_to(rdir)), "sha256": sha256_file(dst)})
    if missing:
        raise FileNotFoundError("Missing artifact files: " + ", ".join(missing))
    return snapshots


def read_artifacts_from_run(rdir: Path, inputs: list[dict[str, str]]) -> str:
    chunks = []
    for item in inputs:
        path = rdir / item["snapshot_path"]
        chunks.append(f"\n\n=== FILE: {item['name']} ===\n" + path.read_text(encoding="utf-8"))
    return "".join(chunks)


def build_manifest(run_id: str, run_type: str, inputs: list[dict[str, str]], criteria_path: Path, criteria: dict[str, Any], prompt_names: list[str]) -> dict[str, Any]:
    prompts = {name: prompt_metadata(name) for name in prompt_names}
    provenance = _collect_provenance()
    return {
        "run_id": run_id,
        "run_type": run_type,
        "status": "initialized",
        "created_at": now_iso(),
        "runner_version": RUNNER_VERSION,
        **provenance,
        "reviewer": {"type": "agent", "name": "codex", "external_provider": None},
        "criteria": {"version": str(criteria.get("criteria_version", "unknown")), "path": str(criteria_path.relative_to(root_dir())), "sha256": sha256_file(criteria_path)},
        "prompts": prompts,
        "work_packets": {},
        "inputs": inputs,
        "outputs": {},
        "fixes": [],
        "human_decision": None,
    }


def validate_required(items: list[dict[str, Any]], fields: list[str], label: str) -> None:
    for index, item in enumerate(items):
        missing = [field for field in fields if field not in item]
        if missing:
            raise SystemExit(f"[Error] {label}[{index}] missing fields: {', '.join(missing)}")


def normalize_suggestion_risk_defaults(data: dict[str, Any]) -> None:
    for item in data.get("suggestions", []):
        if isinstance(item, dict):
            if "allowed_files" not in item:
                target = str(item.get("target_artifact", "")).split(">")[0].strip()
                if target:
                    item["allowed_files"] = [f"artifacts/current/{target}"]
            if any(field not in item for field in FIX_RISK_FIELDS):
                item.setdefault("change_risk", "question_required")
                item.setdefault("change_group_id", str(item.get("linked_issue_id", item.get("id", "ungrouped"))))
                item.setdefault("risk_reason", "Legacy or incomplete suggestion; human clarification required before applying.")
                item.setdefault("affected_areas", ["docs_only"])
                item.setdefault("requires_human_approval", False)


def validate_review_data(data: dict[str, Any], allow_legacy_defaults: bool = False) -> None:
    if jsonschema is None:
        raise SystemExit("[Error] jsonschema is not installed.")

    if allow_legacy_defaults:
        normalize_suggestion_risk_defaults(data)
        for item in data.get("issues", []):
            if isinstance(item, dict):
                loc = item.get("location")
                if isinstance(loc, str):
                    loc = {
                        "file": loc,
                        "line_start": 1,
                        "line_end": 1,
                        "text_snippet": ""
                    }
                    item["location"] = loc
                if "evidence" not in item:
                    item["evidence"] = []
                if "recheck_condition" not in item:
                    item["recheck_condition"] = ""

    # Load schema
    try:
        schema_path = root_dir() / "harness" / "schemas" / "review_result.schema.json"
        if not schema_path.exists():
            schema_path = Path(__file__).resolve().parent / "schemas" / "review_result.schema.json"
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)
    except Exception as e:
        raise SystemExit(f"[Error] Failed to load review schema: {e}")

    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as e:
        path_str = ".".join(str(p) for p in e.absolute_path)
        raise SystemExit(f"[Error] JSON schema validation failed for review result: {e.message}\nPath: {path_str}")

    # Semantic checks (line_end >= line_start)
    for index, item in enumerate(data.get("issues", [])):
        loc = item.get("location", {})
        line_start = loc.get("line_start")
        line_end = loc.get("line_end")
        if line_start is not None and line_end is not None:
            if line_end < line_start:
                raise SystemExit(f"[Error] issues[{index}] invalid line range: line_end ({line_end}) cannot be less than line_start ({line_start})")

    # Additional semantic checks for suggestions
    for index, item in enumerate(data.get("suggestions", [])):
        if not item.get("affected_areas"):
            raise SystemExit(f"[Error] suggestions[{index}] affected_areas must be a non-empty list")
        if not item.get("allowed_files"):
            raise SystemExit(f"[Error] suggestions[{index}] allowed_files must be a non-empty list")
        expected_approval = item.get("change_risk") == "approval_required"
        if bool(item.get("requires_human_approval")) != expected_approval:
            raise SystemExit(f"[Error] suggestions[{index}] requires_human_approval must match change_risk")


def validate_fix_log(data: dict[str, Any]) -> None:
    entries = data.get("fixes", [])
    validate_required(entries, FIX_LOG_FIELDS, "fixes")
    for index, item in enumerate(entries):
        if item.get("change_risk") not in VALID_CHANGE_RISKS:
            raise SystemExit(f"[Error] fixes[{index}] invalid change_risk: {item.get('change_risk')}")
        if item.get("status") not in VALID_FIX_STATUSES:
            raise SystemExit(f"[Error] fixes[{index}] invalid status: {item.get('status')}")
        if item.get("change_risk") == "auto_fix" and item.get("status") != "auto_applied":
            raise SystemExit(f"[Error] fixes[{index}] auto_fix must be recorded as auto_applied")
        if item.get("change_risk") == "approval_required" and item.get("status") not in {"approval_pending", "approved_applied", "skipped"}:
            raise SystemExit(f"[Error] fixes[{index}] approval_required has invalid status")
        if item.get("change_risk") == "question_required" and item.get("status") not in {"question_pending", "skipped"}:
            raise SystemExit(f"[Error] fixes[{index}] question_required has invalid status")
        if not isinstance(item.get("suggestion_ids"), list) or not item.get("suggestion_ids"):
            raise SystemExit(f"[Error] fixes[{index}] suggestion_ids must be a non-empty list")
        if not isinstance(item.get("affected_files"), list):
            raise SystemExit(f"[Error] fixes[{index}] affected_files must be a list")


def validate_recheck_data(data: dict[str, Any]) -> None:
    if jsonschema is None:
        raise SystemExit("[Error] jsonschema is not installed.")

    try:
        schema_path = root_dir() / "harness" / "schemas" / "recheck_result.schema.json"
        if not schema_path.exists():
            schema_path = Path(__file__).resolve().parent / "schemas" / "recheck_result.schema.json"
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)
    except Exception as e:
        raise SystemExit(f"[Error] Failed to load recheck schema: {e}")

    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as e:
        path_str = ".".join(str(p) for p in e.absolute_path)
        raise SystemExit(f"[Error] JSON schema validation failed for recheck result: {e.message}\nPath: {path_str}")


def generate_static_findings_markdown(findings: list[dict]) -> str:
    if not findings:
        return ""
    lines = []
    lines.append("\n\n## [정적 계약 불일치 자동 생성 이슈]")
    lines.append("다음 정적 계약 검증 불일치가 발견되었습니다. 이 불일치 사항들은 해결 계획에 반영되어야 하며, Major/Critical 등급의 이슈는 반드시 추적되어야 합니다.\n")
    for f in findings:
        lines.append(f"- **이슈 ID**: {f['id']} (Severity: {f.get('severity', 'Major')})")
        lines.append(f"  - OpenAPI: {sorted(f.get('openapi', []))}")
        lines.append(f"  - SQL: {sorted(f.get('sql', []))}")
        lines.append(f"  - Markdown: {sorted(f.get('markdown', []))}")
    return "\n".join(lines)


def run_static_enum_check(rdir: Path = None) -> None:
    # Static Enum discrepancy check
    openapi_file = artifact_root() / "openapi_draft.yaml"
    sql_file = artifact_root() / "schema_draft.sql"
    api_spec_file = artifact_root() / "API_SPEC.md"

    if openapi_file.exists() and sql_file.exists() and api_spec_file.exists():
        from harness.validators.contracts import run_contract_static_check_from_yaml
        yaml_path = root_dir() / "harness" / "contracts" / "contract_mappings.yaml"
        findings = run_contract_static_check_from_yaml(
            openapi_file.read_text(encoding="utf-8"),
            sql_file.read_text(encoding="utf-8"),
            api_spec_file.read_text(encoding="utf-8"),
            str(yaml_path)
        )
        if findings:
            print("[Harness] WARNING: Static Enum discrepancy found:")
            for f in findings:
                print(f"  Concept '{f['id']}':")
                print(f"    OpenAPI:  {f['openapi'] if f['openapi'] else '(missing)'}")
                print(f"    SQL:      {f['sql'] if f['sql'] else '(missing)'}")
                print(f"    Markdown: {f['markdown'] if f['markdown'] else '(missing)'}")
        
        if rdir:
            outputs_dir = rdir / "outputs"
            outputs_dir.mkdir(exist_ok=True)
            findings_file = outputs_dir / "static_findings.json"
            write_json(findings_file, {"findings": findings})
            
            manifest_path = rdir / "manifest.json"
            if manifest_path.exists():
                manifest = read_manifest(rdir)
                major_count = sum(1 for f in findings if f.get("severity") in {"Major", "Critical"})
                manifest["static_gate"] = {
                    "status": "failed" if major_count > 0 else "passed",
                    "major_count": major_count
                }
                write_manifest(rdir, manifest)
            
            contract_packet = rdir / "work" / "review_packet_contract.md"
            if contract_packet.exists() and findings:
                content = contract_packet.read_text(encoding="utf-8")
                if "[정적 계약 불일치 자동 생성 이슈]" not in content:
                    injected_md = generate_static_findings_markdown(findings)
                    contract_packet.write_text(content + injected_md, encoding="utf-8")


def check_static_findings_tracked(rdir: Path, issues: list[dict]) -> None:
    findings_path = rdir / "outputs" / "static_findings.json"
    if not findings_path.exists():
        return
    
    try:
        findings_data = json.loads(findings_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[Harness] Warning: failed to parse static findings: {e}")
        return

    def norm(s: str) -> str:
        return re.sub(r"[^a-z0-9]", "", s.lower())

    findings = findings_data.get("findings", [])
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        severity = finding.get("severity", "Major")
        if severity in {"Major", "Critical"}:
            finding_id = finding.get("id")
            normalized_finding_id = norm(str(finding_id or ""))
            if not normalized_finding_id:
                continue
            tracked = False
            for issue in issues:
                issue_id = norm(str(issue.get("id", "")))
                issue_summary = norm(str(issue.get("summary", "")))
                issue_reason = norm(str(issue.get("reason", "")))
                issue_recommendation = norm(str(issue.get("recommendation", "")))
                if (normalized_finding_id in issue_id or 
                    normalized_finding_id in issue_summary or 
                    normalized_finding_id in issue_reason or
                    normalized_finding_id in issue_recommendation):
                    tracked = True
                    break
            if not tracked:
                raise SystemExit(f"[Gate Failure] Static finding '{finding_id}' (severity: {severity}) is not tracked in the review issues list.")


def check_unresolved_static_findings(rdir: Path) -> None:
    openapi_file = artifact_root() / "openapi_draft.yaml"
    sql_file = artifact_root() / "schema_draft.sql"
    api_spec_file = artifact_root() / "API_SPEC.md"
    
    if not (openapi_file.exists() and sql_file.exists() and api_spec_file.exists()):
        return

    from harness.validators.contracts import run_contract_static_check_from_yaml
    yaml_path = root_dir() / "harness" / "contracts" / "contract_mappings.yaml"
    findings = run_contract_static_check_from_yaml(
        openapi_file.read_text(encoding="utf-8"),
        sql_file.read_text(encoding="utf-8"),
        api_spec_file.read_text(encoding="utf-8"),
        str(yaml_path)
    )
    
    unresolved_major_critical = [f for f in findings if f.get("severity") in {"Major", "Critical"}]
    if unresolved_major_critical:
        for f in unresolved_major_critical:
            print(f"[Gate Failure] Unresolved Major/Critical static finding: {f['id']}")
        raise SystemExit(f"[Gate Failure] {len(unresolved_major_critical)} unresolved Major/Critical static findings remain.")



def current_artifact_records(inputs: list[dict[str, str]]) -> list[dict[str, str]]:
    records = []
    for item in inputs:
        name = item["name"]
        path = artifact_root() / name
        if not path.exists():
            raise SystemExit(f"[Error] Current artifact not found: {path}")
        source_path = str(path.relative_to(root_dir()))
        records.append({"name": name, "path": source_path, "source_path": source_path, "sha256": sha256_file(path)})
    return records


def assert_merged_review_fresh(manifest: dict[str, Any], rdir: Path) -> None:
    review_ref = get_output_ref(manifest, "review_merged_json")
    if not review_ref:
        return
    for item in review_ref.get("merged_from", []):
        pass_name = item.get("pass_name")
        rel_path = item.get("path")
        expected_sha = item.get("sha256")
        if not rel_path or not expected_sha:
            raise SystemExit("[Error] review_merged_json merged_from entry is missing path or sha256.")
        if not pass_name:
            raise SystemExit("[Error] review_merged_json merged_from entry is missing pass_name.")
        current_ref = get_output_ref(manifest, f"review_{pass_name}_json")
        if not current_ref or not current_ref.get("path") or not current_ref.get("sha256"):
            raise SystemExit(f"[Error] Current review pass output is missing for merged pass: {pass_name}")
        if current_ref["path"] != rel_path or current_ref["sha256"] != expected_sha:
            raise SystemExit(
                f"[Error] Merged review is stale: pass '{pass_name}' now points to "
                f"{current_ref['path']} ({current_ref['sha256']}), but merged review used "
                f"{rel_path} ({expected_sha})."
            )
        pass_path = rdir / rel_path
        if not pass_path.exists():
            raise SystemExit(f"[Error] Merged review source not found: {rel_path}")
        actual_sha = sha256_file(pass_path)
        if actual_sha != expected_sha:
            raise SystemExit(
                f"[Error] Merged review is stale: {rel_path} sha256 changed "
                f"from {expected_sha} to {actual_sha}."
            )


def assert_recheck_inputs_fresh(manifest: dict[str, Any]) -> None:
    recheck_inputs = manifest.get("recheck_inputs")
    if not isinstance(recheck_inputs, list) or not recheck_inputs:
        raise SystemExit("[Error] Missing recheck_inputs. Run prepare-recheck before validate-run.")

    for index, item in enumerate(recheck_inputs):
        if not isinstance(item, dict):
            raise SystemExit(f"[Error] recheck_inputs[{index}] must be an object.")
        name = item.get("name")
        source_path = item.get("source_path")
        expected_sha = item.get("sha256")
        if not name or not source_path or not expected_sha:
            raise SystemExit(
                f"[Error] recheck_inputs[{index}] is missing name, source_path, or sha256."
            )

        current_path = root_dir() / str(source_path)
        if not current_path.exists():
            fallback = artifact_root() / str(name)
            if fallback != current_path and fallback.exists():
                current_path = fallback
            else:
                raise SystemExit(
                    f"[Error] Artifact changed after recheck: {source_path}. "
                    f"Expected {expected_sha}, got MISSING."
                )

        actual_sha = sha256_file(current_path)
        if actual_sha != expected_sha:
            raise SystemExit(
                f"[Error] Artifact changed after recheck: {source_path}. "
                f"Expected {expected_sha}, got {actual_sha}."
            )


def load_current_review_data(manifest: dict[str, Any], rdir: Path) -> dict[str, Any]:
    review_ref = get_output_ref(manifest, "review_merged_json") or get_output_ref(manifest, "review_result_json")
    if not review_ref:
        raise SystemExit("[Error] Review must be recorded and merged before this command.")
    if isinstance(review_ref, str):
        review_path = review_ref
    else:
        review_path = review_ref["path"]
    review_json = rdir / review_path
    if not review_json.exists():
        raise SystemExit(f"[Error] Review JSON not found: {review_json}")
    return json.loads(review_json.read_text(encoding="utf-8"))


def suggestion_allowed_files(review_data: dict[str, Any]) -> dict[str, set[str]]:
    allowed_by_id: dict[str, set[str]] = {}
    for suggestion in review_data.get("suggestions", []):
        sid = suggestion.get("id")
        allowed = suggestion.get("allowed_files", [])
        if sid:
            allowed_by_id[str(sid)] = {str(path) for path in allowed}
    return allowed_by_id


def append_fix_baseline(
    manifest: dict[str, Any],
    current_records: list[dict[str, str]],
    approved_only: bool,
) -> str:
    baselines = manifest.setdefault("fix_baselines", [])
    if not isinstance(baselines, list):
        raise SystemExit("[Error] manifest fix_baselines must be a list.")
    prefix = "approved_fix" if approved_only else "fix"
    next_index = 1 + sum(
        1
        for item in baselines
        if isinstance(item, dict) and str(item.get("baseline_id", "")).startswith(f"{prefix}_")
    )
    baseline_id = f"{prefix}_{next_index:02d}"
    baselines.append(
        {
            "baseline_id": baseline_id,
            "created_at": now_iso(),
            "mode": "approved_only" if approved_only else "auto_and_proposal",
            "files": current_records,
        }
    )
    return baseline_id


def get_fix_baseline(manifest: dict[str, Any], baseline_id: str | None = None) -> dict[str, Any]:
    baselines = manifest.get("fix_baselines")
    if isinstance(baselines, list) and baselines:
        if baseline_id:
            for baseline in baselines:
                if isinstance(baseline, dict) and baseline.get("baseline_id") == baseline_id:
                    return baseline
            raise SystemExit(f"[Error] Unknown fix baseline_id: {baseline_id}")
        return baselines[-1]

    legacy = manifest.get("fix_baseline")
    if isinstance(legacy, list) and legacy:
        return {"baseline_id": baseline_id or "legacy_fix_baseline", "files": legacy}

    raise SystemExit("[Error] Missing manifest fix_baselines. Run prepare-fix before record-fix.")


def latest_unused_fix_baseline_id(manifest: dict[str, Any]) -> str:
    baselines = manifest.get("fix_baselines")
    if not isinstance(baselines, list) or not baselines:
        return get_fix_baseline(manifest).get("baseline_id", "legacy_fix_baseline")
    used = {
        str(fix.get("baseline_id"))
        for fix in manifest.get("fixes", [])
        if isinstance(fix, dict) and fix.get("baseline_id")
    }
    for baseline in baselines:
        baseline_id = str(baseline.get("baseline_id", ""))
        if baseline_id and baseline_id not in used:
            return baseline_id
    return str(baselines[-1].get("baseline_id", ""))


def fix_baseline_by_path(manifest: dict[str, Any], baseline_id: str | None = None) -> dict[str, str]:
    baseline = get_fix_baseline(manifest, baseline_id)
    files = baseline.get("files")
    if not isinstance(files, list) or not files:
        raise SystemExit(f"[Error] Fix baseline '{baseline.get('baseline_id')}' has no files.")
    mapping = {}
    for item in files:
        path = item.get("source_path") or item.get("path")
        sha = item.get("sha256")
        if path and sha:
            mapping[str(path)] = str(sha)
    return mapping


def validate_fix_log_against_manifest(
    data: dict[str, Any],
    manifest: dict[str, Any],
    rdir: Path,
    baseline_id: str | None = None,
    verify_current_after: bool = True,
) -> None:
    review_data = load_current_review_data(manifest, rdir)
    validate_review_data(review_data, allow_legacy_defaults=True)
    allowed_by_id = suggestion_allowed_files(review_data)
    baseline = fix_baseline_by_path(manifest, baseline_id or data.get("baseline_id"))
    affected_paths = set()

    for i, fix in enumerate(data.get("fixes", [])):
        allowed_files: set[str] = set()
        for sid in fix.get("suggestion_ids", []):
            if sid not in allowed_by_id:
                raise SystemExit(f"[Error] fixes[{i}] references unknown suggestion_id: {sid}")
            allowed_files.update(allowed_by_id[sid])
        for j, file_entry in enumerate(fix.get("affected_files", [])):
            if not isinstance(file_entry, dict):
                raise SystemExit(f"[Error] fixes[{i}].affected_files[{j}] must be an object")
            file_path_str = str(file_entry.get("path", ""))
            before_sha = file_entry.get("before_sha256")
            after_sha = file_entry.get("after_sha256")
            if file_path_str not in allowed_files:
                raise SystemExit(
                    f"[Error] fixes[{i}].affected_files[{j}] path is not allowed by suggestions: {file_path_str}"
                )
            if file_path_str not in baseline:
                raise SystemExit(f"[Error] fixes[{i}].affected_files[{j}] path has no fix_baseline: {file_path_str}")
            if before_sha != baseline[file_path_str]:
                raise SystemExit(
                    f"[Error] fixes[{i}].affected_files[{j}] before_sha256 mismatch: "
                    f"expected baseline {baseline[file_path_str]}, got {before_sha}"
                )
            if before_sha == after_sha:
                raise SystemExit(
                    f"[Error] fixes[{i}].affected_files[{j}] before_sha256 == after_sha256: "
                    f"file was not actually changed"
                )
            if verify_current_after:
                actual_file = root_dir() / file_path_str
                if not actual_file.exists():
                    raise SystemExit(f"[Error] fixes[{i}].affected_files[{j}] file not found: {file_path_str}")
                actual_sha = sha256_file(actual_file)
                if actual_sha != after_sha:
                    raise SystemExit(
                        f"[Error] fixes[{i}].affected_files[{j}] after_sha256 mismatch: "
                        f"expected {after_sha}, got {actual_sha}"
                    )
            affected_paths.add(file_path_str)

    if (root_dir() / ".git").exists():
        actual_changed = {
            path.replace("\\", "/")
            for path in get_git_diff_files(root_dir())
            if path.replace("\\", "/").startswith("artifacts/current/")
        }
        unreported = actual_changed - affected_paths
        if unreported:
            raise SystemExit(
                "[Error] Changed artifact files are missing from fix_log affected_files: "
                + ", ".join(sorted(unreported))
            )
        allowed_all = set().union(*allowed_by_id.values()) if allowed_by_id else set()
        disallowed = actual_changed - allowed_all
        if disallowed:
            raise SystemExit(
                "[Error] Changed artifact files are outside allowed_files: "
                + ", ".join(sorted(disallowed))
            )


def validate_recheck_coverage(manifest: dict[str, Any], rdir: Path, recheck_data: dict[str, Any]) -> None:
    if not (get_output_ref(manifest, "review_merged_json") or get_output_ref(manifest, "review_result_json")):
        return
    review_data = load_current_review_data(manifest, rdir)
    original_by_id = {str(issue["id"]): issue for issue in review_data.get("issues", [])}
    original_issue_ids = set(original_by_id)
    seen_ids: set[str] = set()
    duplicate_ids: set[str] = set()
    recheck_covered_ids: set[str] = set()
    for index, result in enumerate(recheck_data.get("recheck_results", [])):
        issue_id = str(result.get("issue_id", ""))
        if issue_id in seen_ids:
            duplicate_ids.add(issue_id)
        seen_ids.add(issue_id)
        recheck_covered_ids.add(issue_id)
        if issue_id in original_by_id:
            expected_condition = str(original_by_id[issue_id].get("recheck_condition", ""))
            actual_condition = str(result.get("recheck_condition", ""))
            if actual_condition != expected_condition:
                raise SystemExit(
                    f"[Error] recheck_results[{index}] recheck_condition mismatch for issue_id "
                    f"{issue_id}: expected {expected_condition!r}, got {actual_condition!r}"
                )
    if duplicate_ids:
        raise SystemExit(
            f"[Error] Recheck contains duplicate issue IDs: {', '.join(sorted(duplicate_ids))}"
        )
    unknown_ids = recheck_covered_ids - original_issue_ids
    if unknown_ids:
        raise SystemExit(
            f"[Error] Recheck contains unknown issue IDs: {', '.join(sorted(unknown_ids))}"
        )
    missing_ids = original_issue_ids - recheck_covered_ids
    if missing_ids:
        raise SystemExit(
            f"[Error] Recheck does not cover all issues. Missing issue IDs: {', '.join(sorted(missing_ids))}"
        )


def validate_critical_major_recheck_status(
    manifest: dict[str, Any],
    rdir: Path,
    recheck_data: dict[str, Any],
) -> None:
    review_data = load_current_review_data(manifest, rdir)
    severity_by_id = {
        str(issue.get("id")): str(issue.get("severity", ""))
        for issue in review_data.get("issues", [])
    }
    blocking = []
    for result in recheck_data.get("recheck_results", []):
        issue_id = str(result.get("issue_id", ""))
        severity = severity_by_id.get(issue_id)
        status = normalize_recheck_status(str(result.get("status", "")))
        if severity in {"Critical", "Major"} and status in {"unresolved", "partially_resolved", "pending"}:
            blocking.append(f"{issue_id} ({severity}: {status})")
    if blocking:
        raise SystemExit(
            "[Error] Cannot validate run while Critical/Major issues remain unresolved: "
            + ", ".join(blocking)
        )


def approved_change_groups(rdir: Path) -> set[str]:
    data = load_human_decision(rdir)
    groups = set()
    for item in data.get("final_decisions", []):
        if item.get("decision") == "change_group_approved" and item.get("change_group_id"):
            groups.add(str(item["change_group_id"]))
    return groups


def normalize_recheck_status(status: str) -> str:
    mapping = {"resolved": "resolved_candidate", "해결됨": "resolved_candidate", "partially_resolved": "partially_resolved", "부분 해결": "partially_resolved", "unresolved": "unresolved", "미해결": "unresolved", "new_issue": "new_issue", "새 이슈 발생": "new_issue", "pending": "pending", "확인 필요": "pending"}
    return mapping.get(status, status)


def legacy_log_path(review_id: str) -> Path:
    return root_dir() / "logs" / f"{review_id}.json"


def create_legacy_bridge_run(review_id: str) -> Path:
    log_path = legacy_log_path(review_id)
    if not log_path.exists():
        raise FileNotFoundError(f"Run manifest or legacy log not found for: {review_id}")
    rdir = run_dir(review_id)
    if rdir.exists():
        if (rdir / "manifest.json").exists():
            return rdir
        raise FileExistsError(f"Run directory exists without manifest: {rdir}")
    legacy = json.loads(log_path.read_text(encoding="utf-8"))
    rdir.mkdir(parents=True)
    (rdir / "inputs").mkdir()
    (rdir / "outputs").mkdir()
    (rdir / "work").mkdir()
    (rdir / "proposals").mkdir()
    input_names = [str(name) for name in legacy.get("input_artifacts") or DEFAULT_ARTIFACTS]
    inputs = []
    legacy_input_dir = root_dir() / "inputs" / review_id
    for name in input_names:
        src = legacy_input_dir / name
        if not src.exists():
            src = artifact_root() / name
        if not src.exists():
            continue
        dst = rdir / "inputs" / name
        safe_copy2(src, dst)
        inputs.append({"name": name, "source_path": str(src.relative_to(root_dir())), "snapshot_path": str(dst.relative_to(rdir)), "sha256": sha256_file(dst)})
    criteria_path = criteria_path_for_version(str(legacy.get("criteria_version", "")))
    criteria = yaml.safe_load(criteria_path.read_text(encoding="utf-8")) or {}
    manifest = build_manifest(review_id, "legacy_review_bridge", inputs, criteria_path, criteria, [])
    manifest["status"] = "bridged"
    manifest["legacy_source"] = {"log": str(log_path.relative_to(root_dir())), "inputs": str(legacy_input_dir.relative_to(root_dir()))}
    review_json = {"issues": legacy.get("issues", []), "suggestions": legacy.get("suggestions", [])}
    write_json(rdir / "outputs" / "review_result.json", review_json)
    manifest["outputs"]["review_result_json"] = path_record(rdir / "outputs" / "review_result.json", rdir)
    legacy_output_dir = root_dir() / "outputs" / review_id
    for filename in ["review_result.md", "fix_plan.md", "recheck_result.md"]:
        src = legacy_output_dir / filename
        if src.exists():
            dst = rdir / "outputs" / filename
            safe_copy2(src, dst)
            manifest["outputs"][Path(filename).stem] = path_record(dst, rdir)
    proposal = legacy_output_dir / "criteria_change_proposal.md"
    if proposal.exists():
        dst = rdir / "proposals" / "criteria_change_proposal.md"
        safe_copy2(proposal, dst)
        manifest["outputs"]["criteria_change_proposal"] = path_record(dst, rdir)
    write_manifest(rdir, manifest)
    return rdir


def get_run_dir_or_bridge(run_id: str) -> Path:
    rdir = run_dir(run_id)
    if (rdir / "manifest.json").exists():
        return rdir
    return create_legacy_bridge_run(run_id)


def load_human_decision(rdir: Path) -> dict[str, Any]:
    path = rdir / "human_decision.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"run_id": rdir.name, "created_at": now_iso(), "feedbacks": [], "final_decisions": []}


def has_final_decision(rdir: Path, decision: str) -> bool:
    data = load_human_decision(rdir)
    return any(item.get("decision") == decision for item in data.get("final_decisions", []))


def render_review_packet(run_id: str, criteria_text: str, artifacts: str) -> str:
    return f"""# Review Packet: {run_id}

## Agent Task
Review the artifacts using the criteria. Produce `review_result.md`, `review_result.json`, and `fix_plan.md`. Do not call external APIs. Do not edit artifacts.

## Reviewer Prompt
{prompt_path('reviewer').read_text(encoding='utf-8')}

## Fix Suggester Prompt
{prompt_path('fix_suggester').read_text(encoding='utf-8')}

## Criteria
```yaml
{criteria_text}
```

## Output JSON Contract
```json
{{
  "issues": [{{"id":"string","category":"문제 | 확인 질문 | 제안","severity":"Critical | Major | Minor | Suggestion","view":"충분성 | 명확성 | 정합성 | 실행 가능성 | 적정성","location":{{"file":"string","line_start":1,"line_end":1,"text_snippet":"string"}},"summary":"string","reason":"string","impact":"string","recommendation":"string","evidence":["string"],"recheck_condition":"string"}}],
  "suggestions": [{{"id":"string","linked_issue_id":"string","target_artifact":"string","allowed_files":["artifacts/current/file.md"],"change_type":"추가 | 명확화 | 삭제 | 분리 | 재구성 | 검증 필요","proposed_change":"string","example":"string","rationale":"string","expected_effect":"string","recheck_condition":"string","change_risk":"auto_fix | approval_required | question_required","change_group_id":"string","risk_reason":"string","affected_areas":["docs_only | product_scope | system_design | api | db | auth | security | mvp | implementation_cost"],"requires_human_approval":false}}]
}}
```

## Risk Policy
- `auto_fix`: 문서 내부 근거가 명확한 정합성, 용어 통일, trace, 표현 명확화.
- `approval_required`: 제품 범위, 설계 방향, DB/API/Auth/Security, MVP, 개발 작업량에 영향.
- `question_required`: 문서만으로 어느 쪽이 맞는지 결정 불가.

## Artifacts
{artifacts}
"""


def render_recheck_packet(run_id: str, issues: list[dict[str, Any]], artifacts: str) -> str:
    return f"""# Recheck Packet: {run_id}

## Agent Task
Recheck only existing issues against current artifacts. Produce `recheck_result.md` and `recheck_result.json`. Do not call external APIs. Do not edit artifacts.

## Rechecker Prompt
{prompt_path('rechecker').read_text(encoding='utf-8')}

## Original Issues
```json
{json.dumps(issues, ensure_ascii=False, indent=2)}
```

## Output JSON Contract
```json
{{
  "recheck_results": [{{"issue_id":"string","status":"resolved | partially_resolved | unresolved | new_issue | pending | resolved_candidate","recheck_condition":"string","atomic_conditions":[{{"condition_id":"string","description":"string","passed":true,"evidence":{{"file":"string","line_start":1,"line_end":1,"observed_value":"string"}}}}],"finding":"string","rationale":"string","action_required":"string"}}]
}}
```

## Current Artifacts
{artifacts}
"""


def render_fix_packet(run_id: str, review_data: dict[str, Any], fix_plan: str, current_records: list[dict[str, str]], approved_only: bool) -> str:
    suggestions = review_data.get("suggestions", [])
    mode = "approved-only" if approved_only else "auto-and-proposal"
    if approved_only:
        task = "Apply only suggestions whose change_group_id has human approval. Do not apply unapproved or question_required changes."
    else:
        task = "Apply auto_fix suggestions to artifacts/current/*.md. Do not apply approval_required or question_required changes; write proposals/questions for them."
    return f"""# Fix Packet: {run_id}

## Agent Task
{task} Work only in `artifacts/current/`. Do not edit root docs, criteria, prompts, or harness rules. Do not mark issues resolved.

## Mode
{mode}

## Current Artifact Hashes
```json
{json.dumps(current_records, ensure_ascii=False, indent=2)}
```

## Fix Plan
{fix_plan}

## Structured Suggestions
```json
{json.dumps(suggestions, ensure_ascii=False, indent=2)}
```

## Fix Log JSON Contract
```json
{{
  "baseline_id": "string",
  "fixes": [{{
    "change_group_id": "string",
    "suggestion_ids": ["string"],
    "change_risk": "auto_fix | approval_required | question_required",
    "status": "auto_applied | approval_pending | question_pending | approved_applied | skipped",
    "affected_files": [{{"path":"artifacts/current/file.md","before_sha256":"string","after_sha256":"string"}}],
    "rationale": "string",
    "approval_summary": "string",
    "questions": ["string"]
  }}]
}}
```
"""


def render_criteria_packet(run_id: str, manifest: dict[str, Any], criteria_text: str, decision_text: str) -> str:
    return f"""# Criteria Proposal Packet: {run_id}

## Agent Task
Analyze feedback and run history. Produce `proposals/criteria_change_proposal.md` only. Do not apply criteria.

## Criteria Improver Prompt
{prompt_path('criteria_improver').read_text(encoding='utf-8')}

## Current Criteria
```yaml
{criteria_text}
```

## Manifest
```json
{json.dumps(manifest, ensure_ascii=False, indent=2)}
```

## Human Decisions
```json
{decision_text}
```
"""


def cmd_init(_: argparse.Namespace) -> None:
    ensure_dirs()
    copied = 0
    for filename in DEFAULT_ARTIFACTS:
        source = root_dir() / filename
        target = artifact_root() / filename
        if source.exists() and artifact_root() != root_dir() and not target.exists():
            safe_copy2(source, target)
            copied += 1
    print(f"[Harness] Initialized agent-led structure. Copied {copied} artifacts.")


def cmd_prepare_review(args: argparse.Namespace) -> None:
    ensure_dirs()
    run_id = resolve_run_id(args, "run_review")
    criteria_path, criteria, criteria_text = load_criteria()
    files = source_files_from_criteria(criteria, args.file)
    missing = [filename for filename in files if not (artifact_root() / filename).exists()]
    if missing:
        raise SystemExit("[Error] Missing artifact files: " + ", ".join(missing))
    validate_files_preflight(files)
    rdir = run_dir(run_id)
    if rdir.exists():
        raise SystemExit(f"[Error] Run already exists and is immutable: {rdir}")
    rdir.mkdir(parents=True)
    (rdir / "outputs").mkdir()
    (rdir / "work").mkdir()
    (rdir / "proposals").mkdir()
    inputs = snapshot_inputs(files, rdir)
    manifest = build_manifest(run_id, "review", inputs, criteria_path, criteria, ["reviewer", "fix_suggester"])
    
    groups = {
        "product": ["시스템정의서.md", "요구사항정의서.md", "유즈케이스.md", "MVP_SCOPE.md"],
        "contract": ["시스템설계서.md", "API_SPEC.md", "openapi_draft.yaml", "DB_SCHEMA.md", "schema_draft.sql"],
        "ai": ["AI_ANALYSIS_SPEC.md"]
    }

    for group_name, group_files in groups.items():
        group_inputs = [item for item in inputs if item["name"] in group_files]
        if not group_inputs:
            continue
        packet = rdir / "work" / f"review_packet_{group_name}.md"
        packet.write_text(render_review_packet(run_id, criteria_text, read_artifacts_from_run(rdir, group_inputs)), encoding="utf-8")
        manifest["work_packets"][f"review_{group_name}"] = path_record(packet, rdir)

    manifest["status"] = "review_prepared"
    write_manifest(rdir, manifest)

    # Static Enum discrepancy check
    run_static_enum_check(rdir)

    for group_name in groups:
        if f"review_{group_name}" in manifest["work_packets"]:
            p_path = rdir / manifest["work_packets"][f"review_{group_name}"]["path"]
            print(f"[Harness] Review packet prepared: {p_path}")


def cmd_record_review(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    review_json_src = Path(args.review_json)
    review_md_src = Path(args.review_md)
    fix_plan_src = Path(args.fix_plan_md)
    for src in [review_json_src, review_md_src, fix_plan_src]:
        if not src.exists():
            raise SystemExit(f"[Error] Missing record input: {src}")
    data = json.loads(review_json_src.read_text(encoding="utf-8"))
    validate_review_data(data)
    outputs = rdir / "outputs"
    outputs.mkdir(exist_ok=True)
    pass_name = args.pass_name

    base_json = outputs / f"review_{pass_name}.json"
    if not base_json.exists():
        json_target = base_json
        md_target = outputs / f"review_{pass_name}.md"
        plan_target = outputs / f"fix_plan_{pass_name}.md"
    else:
        idx = 2
        while True:
            candidate = base_json.with_name(f"review_{pass_name}_v{idx}.json")
            if not candidate.exists():
                json_target = candidate
                md_target = outputs / f"review_{pass_name}_v{idx}.md"
                plan_target = outputs / f"fix_plan_{pass_name}_v{idx}.md"
                break
            idx += 1

    targets = {
        f"review_{pass_name}_json": json_target,
        f"review_{pass_name}": md_target,
        f"fix_plan_{pass_name}": plan_target,
    }
    safe_copy2(review_json_src, targets[f"review_{pass_name}_json"])
    safe_copy2(review_md_src, targets[f"review_{pass_name}"])
    safe_copy2(fix_plan_src, targets[f"fix_plan_{pass_name}"])
    for key, target in targets.items():
        record_manifest_output(manifest, key, path_record(target, rdir))
    manifest["status"] = f"{pass_name}_review_recorded"
    write_manifest(rdir, manifest)
    print(f"[Harness] Review outputs recorded: {outputs}")


def calculate_fingerprint(issue: dict) -> str:
    rule_id = issue.get("rule_id", "")
    if not rule_id:
        rule_id = issue.get("category", "")
        
    file_path = ""
    loc = issue.get("location", {})
    if isinstance(loc, dict):
        file_path = loc.get("file", "")
    elif isinstance(loc, str):
        file_path = loc
        
    if ">" in file_path:
        file_path = file_path.split(">")[0].strip()
    file_path = file_path.strip()
    
    paths = [file_path]
    paths.sort()
    sorted_artifact_paths = "".join(paths)
    
    concept = issue.get("concept", "")
    if not concept:
        concept = issue.get("normalized_concept", "")
    normalized_concept = str(concept).strip().lower()
    
    if not normalized_concept:
        # unique fingerprint using original issue id
        issue_id = issue.get("id", "")
        return hashlib.sha256((rule_id + sorted_artifact_paths + issue_id).encode("utf-8")).hexdigest()
        
    raw_str = f"{rule_id}{sorted_artifact_paths}{normalized_concept}"
    return hashlib.sha256(raw_str.encode("utf-8")).hexdigest()


def render_merged_review_md(run_id: str, issues: list[dict], suggestions: list[dict], passes: list[str]) -> str:
    lines = []
    lines.append(f"# Consolidated Review Results: {run_id}")
    lines.append("")
    lines.append(f"- **Merged Passes**: {', '.join(passes)}")
    lines.append(f"- **Total Issues**: {len(issues)}")
    lines.append(f"- **Total Suggestions**: {len(suggestions)}")
    lines.append("")
    lines.append("## 1. Issues Summary")
    lines.append("")
    
    critical_major = [i for i in issues if i.get("severity") in ["Critical", "Major"]]
    minor_sugg = [i for i in issues if i.get("severity") in ["Minor", "Suggestion"]]
    
    if critical_major:
        lines.append("### Core Issues (Critical / Major)")
        for issue in critical_major:
            lines.append(f"#### [{issue.get('id')}] {issue.get('summary')}")
            lines.append(f"- **Severity**: {issue.get('severity')}")
            lines.append(f"- **View**: {issue.get('view')}")
            lines.append(f"- **Detected By**: {', '.join(issue.get('detected_by', []))}")
            location = issue.get("location", {})
            if isinstance(location, dict):
                lines.append(f"- **Location**: {location.get('file')} (L{location.get('line_start')}-{location.get('line_end')})")
            else:
                lines.append(f"- **Location**: {location}")
            lines.append(f"- **Reason**: {issue.get('reason')}")
            lines.append(f"- **Impact**: {issue.get('impact')}")
            lines.append(f"- **Recommendation**: {issue.get('recommendation')}")
            lines.append(f"- **Recheck Condition**: {issue.get('recheck_condition')}")
            lines.append("")
            
    if minor_sugg:
        lines.append("### Recommended Fixes (Minor / Suggestion)")
        for issue in minor_sugg:
            lines.append(f"#### [{issue.get('id')}] {issue.get('summary')}")
            lines.append(f"- **Severity**: {issue.get('severity')}")
            lines.append(f"- **View**: {issue.get('view')}")
            lines.append(f"- **Detected By**: {', '.join(issue.get('detected_by', []))}")
            location = issue.get("location", {})
            if isinstance(location, dict):
                lines.append(f"- **Location**: {location.get('file')} (L{location.get('line_start')}-{location.get('line_end')})")
            else:
                lines.append(f"- **Location**: {location}")
            lines.append(f"- **Reason**: {issue.get('reason')}")
            lines.append(f"- **Impact**: {issue.get('impact')}")
            lines.append(f"- **Recommendation**: {issue.get('recommendation')}")
            lines.append(f"- **Recheck Condition**: {issue.get('recheck_condition')}")
            lines.append("")

    lines.append("## 2. Recommended Suggestions")
    lines.append("")
    if suggestions:
        for sugg in suggestions:
            lines.append(f"### [{sugg.get('id')}] for Issue {sugg.get('linked_issue_id')}")
            lines.append(f"- **Target Artifact**: {sugg.get('target_artifact')}")
            lines.append(f"- **Change Type**: {sugg.get('change_type')}")
            lines.append(f"- **Change Risk**: {sugg.get('change_risk')} (Requires Approval: {sugg.get('requires_human_approval')})")
            lines.append(f"- **Change Group ID**: {sugg.get('change_group_id')}")
            lines.append(f"- **Risk Reason / Rationale**: {sugg.get('risk_reason') or sugg.get('rationale')}")
            lines.append(f"- **Affected Areas**: {', '.join(sugg.get('affected_areas', []))}")
            lines.append(f"- **Proposed Change**:")
            lines.append("```")
            lines.append(sugg.get("proposed_change", ""))
            lines.append("```")
            if sugg.get("example"):
                lines.append(f"- **Example**:")
                lines.append("```")
                lines.append(sugg.get("example", ""))
                lines.append("```")
            lines.append(f"- **Expected Effect**: {sugg.get('expected_effect')}")
            lines.append(f"- **Recheck Condition**: {sugg.get('recheck_condition')}")
            lines.append("")
    else:
        lines.append("*No suggestions recorded.*")
        lines.append("")
            
    return "\n".join(lines)


def cmd_merge_review(args: argparse.Namespace) -> None:
    ensure_dirs()
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    
    work_packets = manifest.get("work_packets", {})
    expected_passes = []
    for wp_key in work_packets:
        if wp_key.startswith("review_"):
            pass_name = wp_key[len("review_"):]
            expected_passes.append(pass_name)
            
    if not expected_passes:
        raise SystemExit("[Error] No review passes were prepared in work_packets.")
        
    outputs = manifest.get("outputs", {})
    missing_passes = []
    for pass_name in expected_passes:
        json_key = f"review_{pass_name}_json"
        if json_key not in outputs:
            missing_passes.append(pass_name)
            
    if missing_passes:
        raise SystemExit(f"[Error] Missing recorded review passes: {', '.join(missing_passes)}")
        
    all_issues = []
    all_suggestions = []
    merged_from = []
    for pass_name in expected_passes:
        ref = get_output_ref(manifest, f"review_{pass_name}_json")
        if not ref:
            raise SystemExit(f"[Error] Missing recorded review pass: {pass_name}")
        pass_json_path = rdir / ref["path"]
        merged_from.append({"pass_name": pass_name, "path": ref["path"], "sha256": sha256_file(pass_json_path)})
        pass_data = json.loads(pass_json_path.read_text(encoding="utf-8"))
        
        for issue in pass_data.get("issues", []):
            issue["_pass_name"] = pass_name
            all_issues.append(issue)
            
        for suggestion in pass_data.get("suggestions", []):
            all_suggestions.append(suggestion)

    merged_issues = []
    fingerprint_to_issue = {}
    issue_id_mapping = {}
    
    for issue in all_issues:
        fp = calculate_fingerprint(issue)
        issue["fingerprint"] = fp
        pass_name = issue.pop("_pass_name", "unknown")
        
        if fp not in fingerprint_to_issue:
            merged_issue = dict(issue)
            merged_issue["detected_by"] = [pass_name]
            original_id = issue.get("id")
            merged_issue["related_issue_ids"] = [original_id] if original_id else []
            
            evidence = issue.get("evidence", [])
            if isinstance(evidence, str):
                evidence = [evidence]
            merged_issue["evidence"] = list(dict.fromkeys(evidence))
            
            # Combine requirement_ids
            reqs = issue.get("requirement_ids") or []
            if isinstance(reqs, str):
                reqs = [reqs]
            merged_issue["requirement_ids"] = list(dict.fromkeys(reqs))
            
            fingerprint_to_issue[fp] = merged_issue
            merged_issues.append(merged_issue)
            if original_id:
                issue_id_mapping[original_id] = merged_issue["id"]
        else:
            merged_issue = fingerprint_to_issue[fp]
            if pass_name not in merged_issue["detected_by"]:
                merged_issue["detected_by"].append(pass_name)
                
            evidence = issue.get("evidence", [])
            if isinstance(evidence, str):
                evidence = [evidence]
            for ev in evidence:
                if ev not in merged_issue["evidence"]:
                    merged_issue["evidence"].append(ev)
                    
            # Combine requirement_ids
            reqs = issue.get("requirement_ids") or []
            if isinstance(reqs, str):
                reqs = [reqs]
            for r in reqs:
                if r not in merged_issue["requirement_ids"]:
                    merged_issue["requirement_ids"].append(r)
                    
            original_id = issue.get("id")
            if original_id and original_id not in merged_issue["related_issue_ids"]:
                merged_issue["related_issue_ids"].append(original_id)
                
            if original_id:
                issue_id_mapping[original_id] = merged_issue["id"]

    merged_suggestions = []
    seen_suggestion_ids = set()
    for sugg in all_suggestions:
        sugg_copy = dict(sugg)
        old_linked_id = sugg_copy.get("linked_issue_id")
        if old_linked_id in issue_id_mapping:
            sugg_copy["linked_issue_id"] = issue_id_mapping[old_linked_id]
            
        sugg_id = sugg_copy.get("id")
        if sugg_id:
            if sugg_id not in seen_suggestion_ids:
                seen_suggestion_ids.add(sugg_id)
                merged_suggestions.append(sugg_copy)
        else:
            merged_suggestions.append(sugg_copy)
            
    outputs_dir = rdir / "outputs"
    outputs_dir.mkdir(exist_ok=True)
    
    review_data = {"issues": merged_issues, "suggestions": merged_suggestions}
    # Quality Gate
    validate_review_data(review_data)
    check_static_findings_tracked(rdir, merged_issues)
    
    review_json_target = get_revision_path(outputs_dir / "review_merged.json")
    write_json(review_json_target, review_data)
    
    review_md_target = get_revision_path(outputs_dir / "review_merged.md")
    md_content = render_merged_review_md(run_id, merged_issues, merged_suggestions, expected_passes)
    review_md_target.write_text(md_content, encoding="utf-8")
    
    fix_plans = []
    for pass_name in expected_passes:
        plan_ref = get_output_ref(manifest, f"fix_plan_{pass_name}")
        if plan_ref:
            plan_path = rdir / plan_ref["path"]
            if plan_path.exists():
                content = plan_path.read_text(encoding="utf-8")
                fix_plans.append(f"## Fix Plan for {pass_name} Pass\n\n{content}")
    
    merged_fix_plan = "\n\n".join(fix_plans)
    fix_plan_merged_target = get_revision_path(outputs_dir / "fix_plan_merged.md")
    fix_plan_merged_target.write_text(merged_fix_plan, encoding="utf-8")
    
    merged_record = path_record(review_json_target, rdir)
    merged_record["merged_from"] = merged_from
    record_manifest_output(manifest, "review_merged_json", merged_record)
    record_manifest_output(manifest, "review_merged", path_record(review_md_target, rdir))
    record_manifest_output(manifest, "fix_plan_merged", path_record(fix_plan_merged_target, rdir))
    
    manifest["status"] = "review_merged"
    write_manifest(rdir, manifest)
    print(f"[Harness] Merged review outputs recorded: {outputs_dir}")


def cmd_prepare_fix(args: argparse.Namespace) -> None:
    ensure_dirs()
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    assert_merged_review_fresh(manifest, rdir)
    review_ref = get_output_ref(manifest, "review_merged_json") or get_output_ref(manifest, "review_result_json")
    if not review_ref:
        raise SystemExit("[Error] Review must be recorded and merged before prepare-fix.")
    review_json = rdir / review_ref["path"]
    fix_plan_ref = get_output_ref(manifest, "fix_plan_merged") or get_output_ref(manifest, "fix_plan")
    fix_plan_path = rdir / (fix_plan_ref["path"] if fix_plan_ref else "outputs/fix_plan.md")
    review_data = json.loads(review_json.read_text(encoding="utf-8"))
    validate_review_data(review_data, allow_legacy_defaults=True)
    check_static_findings_tracked(rdir, review_data.get("issues", []))
    approved_only = bool(getattr(args, "approved_only", False))
    if approved_only:
        approved = approved_change_groups(rdir)
        review_data["suggestions"] = [item for item in review_data.get("suggestions", []) if item.get("change_group_id") in approved and item.get("change_risk") == "approval_required"]
        if not review_data["suggestions"]:
            raise SystemExit("[Error] No approved change groups available for approved fix packet.")
    else:
        if manifest.get("work_packets", {}).get("fix"):
            raise SystemExit("[Error] Fix packet already exists and is immutable. Use prepare-approved-fix for approved groups.")
    if approved_only:
        existing = [key for key in manifest.get("work_packets", {}) if key.startswith("approved_fix")]
        packet_index = len(existing) + 1
        packet_name = f"approved_fix_packet_{packet_index:02d}.md"
        packet_key = f"approved_fix_{packet_index:02d}"
    else:
        packet_name = "fix_packet.md"
        packet_key = "fix"
    packet = rdir / "work" / packet_name
    if packet.exists():
        raise SystemExit(f"[Error] Fix packet already exists and is immutable: {packet}")
    current_records = current_artifact_records(manifest.get("inputs", []))
    baseline_id = append_fix_baseline(manifest, current_records, approved_only)
    packet.write_text(render_fix_packet(run_id, review_data, fix_plan_path.read_text(encoding="utf-8"), current_records, approved_only), encoding="utf-8")
    packet_record = path_record(packet, rdir)
    packet_record["baseline_id"] = baseline_id
    manifest.setdefault("work_packets", {})[packet_key] = packet_record
    manifest["status"] = "approved_fix_prepared" if approved_only else "fix_prepared"
    write_manifest(rdir, manifest)
    print(f"[Harness] Fix packet prepared: {packet}")


def cmd_record_fix(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    fix_json_src = Path(args.fix_log_json)
    fix_md_src = Path(args.fix_log_md)
    for src in [fix_json_src, fix_md_src]:
        if not src.exists():
            raise SystemExit(f"[Error] Missing record input: {src}")
    data = json.loads(fix_json_src.read_text(encoding="utf-8"))
    if not data.get("baseline_id") and manifest.get("run_type") != "legacy_review_bridge":
        raise SystemExit("[Error] fix_log baseline_id is required. Use the baseline_id from prepare-fix.")
    validate_fix_log(data)
    baseline_id = str(data.get("baseline_id") or latest_unused_fix_baseline_id(manifest))
    if not baseline_id:
        raise SystemExit("[Error] Missing fix baseline_id. Run prepare-fix before record-fix.")
    validate_fix_log_against_manifest(data, manifest, rdir, baseline_id)
    data.setdefault("baseline_id", baseline_id)

    # Gate: must have at least 1 fix entry
    fixes = data.get("fixes", [])
    if not fixes:
        raise SystemExit("[Error] fix_log must contain at least 1 fix entry")

    # Fail-closed git diff gate: only files inside artifacts/current/ may be changed
    verify_changed_files(root_dir())

    outputs = rdir / "outputs"
    outputs.mkdir(exist_ok=True)
    index = len(manifest.get("fixes", [])) + 1
    json_target = get_revision_path(outputs / f"fix_log_{index:02d}.json")
    md_target = get_revision_path(outputs / f"fix_log_{index:02d}.md")
    write_json(json_target, data)
    safe_copy2(fix_md_src, md_target)
    record = {
        "index": index,
        "created_at": now_iso(),
        "baseline_id": baseline_id,
        "fix_log_json": path_record(json_target, rdir),
        "fix_log": path_record(md_target, rdir),
    }
    manifest.setdefault("fixes", []).append(record)
    record_manifest_output(manifest, f"fix_log_{index:02d}_json", record["fix_log_json"])
    record_manifest_output(manifest, f"fix_log_{index:02d}", record["fix_log"])
    statuses = {item.get("status") for item in fixes}
    manifest["status"] = "fix_recorded"
    if "approval_pending" in statuses or "question_pending" in statuses:
        manifest["status"] = "fix_pending_human"
    if "approved_applied" in statuses:
        manifest["status"] = "approved_fix_recorded"
    write_manifest(rdir, manifest)
    print(f"[Harness] Fix outputs recorded: {outputs}")


def cmd_approve_change(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    path = rdir / "human_decision.json"
    decision = load_human_decision(rdir)
    entry = {"timestamp": now_iso(), "decision": "change_group_approved", "change_group_id": args.change_group_id, "source": "human"}
    if args.text:
        entry["text"] = args.text
    if getattr(args, "change_group_id", None):
        entry["change_group_id"] = args.change_group_id
    decision.setdefault("final_decisions", []).append(entry)
    write_json(path, decision)
    manifest["human_decision"] = "human_decision.json"
    write_manifest(rdir, manifest)
    print(f"[Harness] Approved change group in {path}")


def cmd_prepare_recheck(args: argparse.Namespace) -> None:
    ensure_dirs()
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    check_unresolved_static_findings(rdir)
    manifest = read_manifest(rdir)
    if not manifest.get("fixes") and manifest.get("run_type") != "legacy_review_bridge":
        raise SystemExit("[Error] Fix must be recorded before prepare-recheck. Run prepare-fix and record-fix first.")
    record_prompt(manifest, "rechecker")
    review_ref = get_output_ref(manifest, "review_merged_json") or get_output_ref(manifest, "review_result_json")
    if not review_ref:
        raise SystemExit("[Error] Review must be merged or recorded before preparing recheck.")
    review_json = rdir / review_ref["path"]
    if not review_json.exists():
        raise SystemExit(f"[Error] Review JSON not found: {review_json}")
    issues = json.loads(review_json.read_text(encoding="utf-8")).get("issues", [])
    if not issues:
        raise SystemExit("[Error] No issues found to recheck.")
    work = rdir / "work"
    work.mkdir(exist_ok=True)
    recheck_input_dir = work / "recheck_inputs"
    if recheck_input_dir.exists():
        raise SystemExit(f"[Error] Recheck inputs already exist and are immutable: {recheck_input_dir}")
    recheck_input_dir.mkdir()
    files = [item["name"] for item in manifest.get("inputs", [])]
    validate_files_preflight(files)
    artifacts = ""
    recheck_inputs = []
    for item in manifest.get("inputs", []):
        name = item["name"]
        src = artifact_root() / name
        if not src.exists():
            raise SystemExit(f"[Error] Current artifact not found for recheck: {src}")
        dst = recheck_input_dir / name
        safe_copy2(src, dst)
        recheck_inputs.append({"name": name, "source_path": str(src.relative_to(root_dir())), "snapshot_path": str(dst.relative_to(rdir)), "sha256": sha256_file(dst)})
        artifacts += f"\n\n=== FILE: {name} ===\n" + dst.read_text(encoding="utf-8")
    manifest["recheck_inputs"] = recheck_inputs
    packet = work / "recheck_packet.md"
    packet.write_text(render_recheck_packet(run_id, issues, artifacts), encoding="utf-8")
    manifest["work_packets"]["recheck"] = path_record(packet, rdir)
    manifest["status"] = "recheck_prepared"
    write_manifest(rdir, manifest)
    print(f"[Harness] Recheck packet prepared: {packet}")
 
 
def cmd_record_recheck(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    recheck_json_src = Path(args.recheck_json)
    recheck_md_src = Path(args.recheck_md)
    for src in [recheck_json_src, recheck_md_src]:
        if not src.exists():
            raise SystemExit(f"[Error] Missing record input: {src}")
    data = json.loads(recheck_json_src.read_text(encoding="utf-8"))
    validate_recheck_data(data)

    validate_recheck_coverage(manifest, rdir, data)

    results = data.get("recheck_results", [])
    for result in results:
        result["status"] = normalize_recheck_status(str(result.get("status", "")))
        atomic_checks = result.get("atomic_conditions", [])
        if atomic_checks:
            all_passed = all(check.get("passed", False) for check in atomic_checks)
            if not all_passed and result["status"] in {"resolved", "resolved_candidate"}:
                print(f"[Harness] Override: issue '{result['issue_id']}' status downgraded to 'partially_resolved' because not all atomic conditions passed.")
                result["status"] = "partially_resolved"
    outputs = rdir / "outputs"
    outputs.mkdir(exist_ok=True)
    normalized_json = get_revision_path(outputs / "recheck_result.json")
    write_json(normalized_json, {"recheck_results": results})
    recheck_md = get_revision_path(outputs / "recheck_result.md")
    safe_copy2(recheck_md_src, recheck_md)
    record_manifest_output(manifest, "recheck_result_json", path_record(normalized_json, rdir))
    record_manifest_output(manifest, "recheck_result", path_record(recheck_md, rdir))
    manifest["status"] = "rechecked"
    write_manifest(rdir, manifest)
    print(f"[Harness] Recheck outputs recorded: {outputs}")

    # Static Enum discrepancy check
    run_static_enum_check(rdir)
    check_unresolved_static_findings(rdir)


def cmd_validate_run(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)

    work_packets = manifest.get("work_packets", {})
    expected_passes = sorted(
        key[len("review_"):]
        for key in work_packets
        if key.startswith("review_")
    )
    if not expected_passes:
        raise SystemExit("[Error] No review passes were prepared.")
    missing_passes = [
        pass_name
        for pass_name in expected_passes
        if not get_output_ref(manifest, f"review_{pass_name}_json")
    ]
    if missing_passes:
        raise SystemExit(f"[Error] Missing recorded review passes: {', '.join(missing_passes)}")

    if not get_output_ref(manifest, "review_merged_json"):
        raise SystemExit("[Error] Missing merged review result. Run merge-review first.")
    assert_merged_review_fresh(manifest, rdir)

    check_unresolved_static_findings(rdir)

    fixes = manifest.get("fixes", [])
    if not fixes:
        raise SystemExit("[Error] Missing recorded fix log.")
    for fix_record in fixes:
        fix_ref = fix_record.get("fix_log_json")
        if not isinstance(fix_ref, dict) or not fix_ref.get("path"):
            raise SystemExit("[Error] Fix record is missing fix_log_json path.")
        fix_path = rdir / fix_ref["path"]
        if not fix_path.exists():
            raise SystemExit(f"[Error] Fix log not found: {fix_ref['path']}")
        fix_data = json.loads(fix_path.read_text(encoding="utf-8"))
        validate_fix_log(fix_data)
        validate_fix_log_against_manifest(
            fix_data,
            manifest,
            rdir,
            fix_record.get("baseline_id"),
            verify_current_after=False,
        )

    recheck_ref = get_output_ref(manifest, "recheck_result_json")
    if not recheck_ref:
        raise SystemExit("[Error] Missing recheck result.")
    recheck_path = rdir / recheck_ref["path"]
    if not recheck_path.exists():
        raise SystemExit(f"[Error] Recheck result not found: {recheck_ref['path']}")
    recheck_data = json.loads(recheck_path.read_text(encoding="utf-8"))
    validate_recheck_data(recheck_data)
    validate_recheck_coverage(manifest, rdir, recheck_data)
    validate_critical_major_recheck_status(manifest, rdir, recheck_data)
    assert_recheck_inputs_fresh(manifest)

    manifest["status"] = "validated"
    manifest["validated_at"] = now_iso()
    write_manifest(rdir, manifest)
    print(f"[Harness] Run validated: {run_id}")



def cmd_prepare_criteria(args: argparse.Namespace) -> None:
    ensure_dirs()
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    record_prompt(manifest, "criteria_improver")
    _, _, criteria_text = load_criteria()
    decision_path = rdir / "human_decision.json"
    decision_text = decision_path.read_text(encoding="utf-8") if decision_path.exists() else "{}"
    packet = rdir / "work" / "criteria_proposal_packet.md"
    packet.parent.mkdir(exist_ok=True)
    packet.write_text(render_criteria_packet(run_id, manifest, criteria_text, decision_text), encoding="utf-8")
    manifest["work_packets"]["criteria_proposal"] = path_record(packet, rdir)
    manifest["status"] = "criteria_proposal_prepared"
    write_manifest(rdir, manifest)
    print(f"[Harness] Criteria proposal packet prepared: {packet}")


def cmd_record_criteria(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    src = Path(args.proposal_md)
    if not src.exists():
        raise SystemExit(f"[Error] Missing proposal input: {src}")
    dst = rdir / "proposals" / "criteria_change_proposal.md"
    dst.parent.mkdir(exist_ok=True)
    safe_copy2(src, dst)
    manifest["outputs"]["criteria_change_proposal"] = path_record(dst, rdir)
    manifest["status"] = "criteria_proposed"
    write_manifest(rdir, manifest)
    print(f"[Harness] Criteria proposal recorded: {dst}")


def cmd_feedback(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    path = rdir / "human_decision.json"
    decision = load_human_decision(rdir)
    decision.setdefault("feedbacks", []).append({"timestamp": now_iso(), "issue_id": args.issue_id, "raw_feedback": args.text, "source": "human"})
    write_json(path, decision)
    manifest["human_decision"] = "human_decision.json"
    write_manifest(rdir, manifest)
    print(f"[Harness] Recorded human feedback in {path}")


def cmd_decide(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    path = rdir / "human_decision.json"
    decision = load_human_decision(rdir)
    entry = {"timestamp": now_iso(), "decision": args.decision, "source": "human"}
    if args.issue_id:
        entry["issue_id"] = args.issue_id
    if args.text:
        entry["text"] = args.text
    if getattr(args, "change_group_id", None):
        entry["change_group_id"] = args.change_group_id
    decision.setdefault("final_decisions", []).append(entry)
    write_json(path, decision)
    manifest["human_decision"] = "human_decision.json"
    write_manifest(rdir, manifest)
    print(f"[Harness] Recorded human decision in {path}")


def cmd_apply_criteria(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    if not has_final_decision(rdir, "criteria_approved"):
        raise SystemExit("[Error] Human criteria approval is required in human_decision.json before apply-criteria.")
    proposal_path = rdir / "proposals" / "criteria_change_proposal.md"
    if not proposal_path.exists():
        raise SystemExit(f"[Error] Criteria proposal not found: {proposal_path}")
    blocks = re.findall(r"```yaml\s*(.*?)\s*```", proposal_path.read_text(encoding="utf-8"), re.DOTALL)
    if not blocks:
        raise SystemExit("[Error] No YAML block found in criteria proposal.")
    parsed = yaml.safe_load(blocks[0]) or {}
    version = str(parsed.get("criteria_version", "")).strip()
    if not version:
        raise SystemExit("[Error] Proposed criteria YAML has no criteria_version.")
    target = policy_dir() / f"criteria_v{version}.yaml"
    if target.exists():
        raise SystemExit(f"[Error] Criteria version already exists: {target}")
    target.write_text(blocks[0].strip() + "\n", encoding="utf-8")
    changelog = policy_dir() / "criteria_changelog.md"
    with changelog.open("a", encoding="utf-8") as wf:
        wf.write(f"\n### v{version} ({datetime.now().strftime('%Y-%m-%d')})\n")
        wf.write(f"- **설명**: run `{run_id}`의 승인된 기준 변경 제안을 적용.\n")
        wf.write(f"- **근거 문서**: `{proposal_path.relative_to(root_dir())}`\n")
    print(f"[Harness] Applied approved criteria: {target}")


def call_gemini_api(prompt: str, api_key: str | None = None, response_json: bool = False, model: str = "gemini-1.5-flash") -> str:
    import urllib.request

    api_key = api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is required for provider runs.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload: dict[str, Any] = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if response_json:
        payload["generationConfig"] = {"responseMimeType": "application/json"}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req) as response:
        body = response.read().decode("utf-8")
    data = json.loads(body)
    candidates = data.get("candidates", [])
    if not candidates:
        raise RuntimeError("Gemini API returned no candidates: " + body)
    return candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")


def cmd_run_provider(args: argparse.Namespace) -> None:
    run_id = resolve_run_id(args, "run_review")
    rdir = get_run_dir_or_bridge(run_id)
    manifest = read_manifest(rdir)
    if args.provider != "gemini":
        raise SystemExit(f"[Error] Unsupported provider: {args.provider}")
    packet_key = {
        "review_product": "review_product",
        "review_contract": "review_contract",
        "review_ai": "review_ai",
        "recheck": "recheck",
        "criteria": "criteria_proposal"
    }[args.stage]
    packet_info = manifest.get("work_packets", {}).get(packet_key)
    if not packet_info:
        raise SystemExit(f"[Error] Missing packet for provider stage: {args.stage}")
    packet = rdir / packet_info["path"]
    result = call_gemini_api(packet.read_text(encoding="utf-8"), args.api_key, args.json, args.model)
    if args.json:
        json.loads(result)
    out = rdir / "outputs" / f"provider_gemini_{args.stage}.{'json' if args.json else 'md'}"
    out.parent.mkdir(exist_ok=True)
    out.write_text(result, encoding="utf-8")
    manifest.setdefault("external_provider_runs", []).append({"provider": "gemini", "stage": args.stage, "model": args.model, "output": path_record(out, rdir), "created_at": now_iso()})
    write_manifest(rdir, manifest)
    print(f"[Harness] Provider result recorded: {out}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AgentHub document review harness")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("init", help="Initialize agent-led harness structure")

    prep_review = subparsers.add_parser("prepare-review", help="Prepare review packet; no external API call")
    prep_review.add_argument("--run-id")
    prep_review.add_argument("--review-id", help="Legacy alias for --run-id")
    prep_review.add_argument("--file")

    review = subparsers.add_parser("review", help="Alias for prepare-review; no external API call")
    review.add_argument("--run-id")
    review.add_argument("--review-id", help="Legacy alias for --run-id")
    review.add_argument("--file")

    record_review = subparsers.add_parser("record-review", help="Record agent-produced review outputs")
    record_review.add_argument("--run-id")
    record_review.add_argument("--review-id", help="Legacy alias for --run-id")
    record_review.add_argument("--review-json", required=True)
    record_review.add_argument("--review-md", required=True)
    record_review.add_argument("--fix-plan-md", required=True)
    record_review.add_argument("--pass-name", required=True, choices=["product", "contract", "ai"])

    prep_fix = subparsers.add_parser("prepare-fix", help="Prepare fix packet for agent auto-fix/proposals")
    prep_fix.add_argument("--run-id")
    prep_fix.add_argument("--review-id", help="Legacy alias for --run-id")

    record_fix = subparsers.add_parser("record-fix", help="Record agent-produced fix log")
    record_fix.add_argument("--run-id")
    record_fix.add_argument("--review-id", help="Legacy alias for --run-id")
    record_fix.add_argument("--fix-log-json", required=True)
    record_fix.add_argument("--fix-log-md", required=True)

    approve_change = subparsers.add_parser("approve-change", help="Approve a high-impact change group")
    approve_change.add_argument("--run-id")
    approve_change.add_argument("--review-id", help="Legacy alias for --run-id")
    approve_change.add_argument("--change-group-id", required=True)
    approve_change.add_argument("--text")

    prep_approved_fix = subparsers.add_parser("prepare-approved-fix", help="Prepare fix packet for approved change groups only")
    prep_approved_fix.add_argument("--run-id")
    prep_approved_fix.add_argument("--review-id", help="Legacy alias for --run-id")
    prep_approved_fix.set_defaults(approved_only=True)

    prep_recheck = subparsers.add_parser("prepare-recheck", help="Prepare recheck packet; no external API call")
    prep_recheck.add_argument("--run-id")
    prep_recheck.add_argument("--review-id", help="Legacy alias for --run-id")

    recheck = subparsers.add_parser("recheck", help="Alias for prepare-recheck; no external API call")
    recheck.add_argument("--run-id")
    recheck.add_argument("--review-id", help="Legacy alias for --run-id")

    record_recheck = subparsers.add_parser("record-recheck", help="Record agent-produced recheck outputs")
    record_recheck.add_argument("--run-id")
    record_recheck.add_argument("--review-id", help="Legacy alias for --run-id")
    record_recheck.add_argument("--recheck-json", required=True)
    record_recheck.add_argument("--recheck-md", required=True)

    feedback = subparsers.add_parser("feedback", help="Record human feedback")
    feedback.add_argument("--run-id")
    feedback.add_argument("--review-id", help="Legacy alias for --run-id")
    feedback.add_argument("--issue-id", required=True)
    feedback.add_argument("--text", required=True)

    decide = subparsers.add_parser("decide", help="Record final human decision")
    decide.add_argument("--run-id")
    decide.add_argument("--review-id", help="Legacy alias for --run-id")
    decide.add_argument("--issue-id")
    decide.add_argument("--change-group-id")
    decide.add_argument("--decision", required=True, choices=["resolved", "false_positive", "criteria_approved", "prompt_approved", "rule_approved", "change_group_approved", "rejected"])
    decide.add_argument("--text")

    prop = subparsers.add_parser("prepare-criteria-proposal", help="Prepare criteria proposal packet")
    prop.add_argument("--run-id")
    prop.add_argument("--review-id", help="Legacy alias for --run-id")

    prop_alias = subparsers.add_parser("propose-criteria", help="Alias for prepare-criteria-proposal")
    prop_alias.add_argument("--run-id")
    prop_alias.add_argument("--review-id", help="Legacy alias for --run-id")

    record_prop = subparsers.add_parser("record-criteria-proposal", help="Record agent-produced criteria proposal")
    record_prop.add_argument("--run-id")
    record_prop.add_argument("--review-id", help="Legacy alias for --run-id")
    record_prop.add_argument("--proposal-md", required=True)

    apply = subparsers.add_parser("apply-criteria", help="Apply approved criteria proposal")
    apply.add_argument("--run-id")
    apply.add_argument("--review-id", help="Legacy alias for --run-id")

    provider = subparsers.add_parser("run-provider", help="Optional external provider run")
    provider.add_argument("--run-id")
    provider.add_argument("--review-id", help="Legacy alias for --run-id")
    provider.add_argument("--provider", required=True, choices=["gemini"])
    provider.add_argument("--stage", required=True, choices=["review_product", "review_contract", "review_ai", "recheck", "criteria"])
    provider.add_argument("--api-key")
    provider.add_argument("--model", default="gemini-1.5-flash")
    provider.add_argument("--json", action="store_true")

    merge_review = subparsers.add_parser("merge-review", help="Merge multiple recorded review passes")
    merge_review.add_argument("--run-id")
    merge_review.add_argument("--review-id", help="Legacy alias for --run-id")

    validate_run = subparsers.add_parser("validate-run", help="Validate all fail-closed run gates")
    validate_run.add_argument("--run-id")
    validate_run.add_argument("--review-id", help="Legacy alias for --run-id")

    return parser


def main(argv: list[str] | None = None) -> None:
    if jsonschema is None:
        raise SystemExit(
            "[Error] Required dependency 'jsonschema' is not installed.\n"
            "Install project dependencies before running the harness."
        )
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "init":
        cmd_init(args)
    elif args.command in ["prepare-review", "review"]:
        cmd_prepare_review(args)
    elif args.command == "record-review":
        cmd_record_review(args)
    elif args.command == "merge-review":
        cmd_merge_review(args)
    elif args.command == "prepare-fix":
        args.approved_only = False
        cmd_prepare_fix(args)
    elif args.command == "record-fix":
        cmd_record_fix(args)
    elif args.command == "approve-change":
        cmd_approve_change(args)
    elif args.command == "prepare-approved-fix":
        cmd_prepare_fix(args)
    elif args.command in ["prepare-recheck", "recheck"]:
        cmd_prepare_recheck(args)
    elif args.command == "record-recheck":
        cmd_record_recheck(args)
    elif args.command == "validate-run":
        cmd_validate_run(args)
    elif args.command == "feedback":
        cmd_feedback(args)
    elif args.command == "decide":
        cmd_decide(args)
    elif args.command in ["prepare-criteria-proposal", "propose-criteria"]:
        cmd_prepare_criteria(args)
    elif args.command == "record-criteria-proposal":
        cmd_record_criteria(args)
    elif args.command == "apply-criteria":
        cmd_apply_criteria(args)
    elif args.command == "run-provider":
        cmd_run_provider(args)
    else:
        parser.print_help()
