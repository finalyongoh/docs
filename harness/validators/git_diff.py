import subprocess
from pathlib import Path


def get_git_diff_files(repo_root: Path) -> list[str]:
    """Returns list of modified/untracked file paths via git status --porcelain=v1 -z.
    Raises SystemExit on git subprocess failure."""
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain=v1", "-z"],
            capture_output=True,
            text=True,
            cwd=str(repo_root),
            check=True,  # raises CalledProcessError on non-zero exit
        )
        # -z flag outputs NUL-separated entries
        entries = [e for e in result.stdout.split("\0") if e.strip()]
        files = []
        for entry in entries:
            # Porcelain v1 format: "XY filename" — XY is always exactly 2 chars.
            # Do NOT strip the entry before slicing or the leading space of XY is lost.
            raw = entry  # keep raw, NUL-separated entry
            if " -> " in raw:
                # Rename: take the destination path (after " -> ")
                filename = raw.split(" -> ")[-1].strip()
            else:
                # Skip the 2-char XY status code and the separating space (3 chars total)
                filename = raw[3:].strip()
            if filename:
                files.append(filename)
        return files
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"[Error] git status failed: {e.stderr}")
    except FileNotFoundError:
        raise SystemExit("[Error] git is not installed or not in PATH")


def verify_changed_files(repo_root: Path) -> bool:
    """Returns True if all changed files are within artifacts/current/.
    Raises SystemExit if any file outside artifacts/current/ has changed."""
    changed = get_git_diff_files(repo_root)
    violations = []
    for f in changed:
        # Normalize to forward slashes for comparison
        normalized = f.replace("\\", "/")
        if not normalized.startswith("artifacts/current/"):
            violations.append(f)
    if violations:
        raise SystemExit(
            f"[Error] Unauthorized file changes detected outside artifacts/current/:\n"
            + "\n".join(f"  - {v}" for v in violations)
        )
    return True
