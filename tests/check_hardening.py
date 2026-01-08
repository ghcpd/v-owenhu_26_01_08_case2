"""Standalone hardening checker for a target source file.

Usage:
  python tests/check_hardening.py <path/to/file.py> [--should-pass|--should-fail]

Exit codes:
  0 - checks behaved as expected (pass when should-pass, fail when should-fail)
  2 - hardening checks failed but were expected to pass
  3 - file unexpectedly passed when it was expected to fail
  1 - usage/runtime error

The script performs static pattern checks and a small functional smoke-test for the hardened `UserManager`.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import List

STATIC_PATTERNS = {
    "eval_usage": r"\beval\(",
    "pickle_load": r"pickle\.load\(",
    "pickle_loads": r"pickle\.loads\(",
    "subprocess_shell": r"subprocess\.[a-zA-Z_]+\([^\)]*shell\s*=\s*True",
    "sql_string_format": r"WHERE username=['\"]",  # crude indicator of string-formatted SQL
    "weak_hash_md5": r"hashlib\.md5\(",
    "hardcoded_secrets": r"\b(API_KEY|DB_PASSWORD|SECRET_KEY)\b\s*=\s*[\"']",
    "logging_secrets": r"DB_PASSWORD|API_KEY|SECRET_KEY",
}


def load_source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_static_checks(src: str) -> List[str]:
    findings: List[str] = []
    for name, pat in STATIC_PATTERNS.items():
        if re.search(pat, src):
            findings.append(f"{name}: pattern matched ({pat})")
    return findings


def import_module_from_path(path: Path, mod_name: str = "target_mod"):
    spec = importlib.util.spec_from_file_location(mod_name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError("could not load module")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_functional_checks(path: Path) -> List[str]:
    issues: List[str] = []
    # Import module and exercise UserManager create/authenticate
    m = import_module_from_path(path, mod_name=f"mod_{path.stem}")
    if not hasattr(m, "UserManager"):
        issues.append("UserManager class not found")
        return issues
    UM = getattr(m, "UserManager")
    # Use a temporary db path to avoid touching user's files
    with tempfile.TemporaryDirectory() as td:
        dbp = Path(td) / "test_users.db"
        um = UM(dbp) if "db_path" in UM.__init__.__code__.co_varnames else UM()
        try:
            # initialize_schema may not exist in older version; skip if missing
            if hasattr(um, "initialize_schema"):
                um.initialize_schema()
            created = um.create_user("alice", "s3cr3t-pass")
            if not created:
                issues.append("create_user failed to create a new user")
            auth_ok = um.authenticate_user("alice", "s3cr3t-pass")
            if not auth_ok:
                issues.append("authenticate_user failed for correct password")
            auth_bad = um.authenticate_user("alice", "wrong-pass")
            if auth_bad:
                issues.append("authenticate_user accepted wrong password")
        except Exception as e:
            issues.append(f"functional test raised: {e!r}")
        finally:
            # ensure DB handles are released on Windows so TemporaryDirectory cleanup succeeds
            try:
                del um
            except Exception:
                pass
            import gc
            gc.collect()
    return issues


def main(argv: List[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--should-pass", dest="should_pass", action="store_true", default=True)
    group.add_argument("--should-fail", dest="should_pass", action="store_false")
    args = p.parse_args(argv)

    path = args.file
    if not path.exists():
        print(f"ERROR: {path} not found", file=sys.stderr)
        return 1

    src = load_source(path)
    static_findings = run_static_checks(src)

    # If the file is expected to pass, there must be zero static findings
    if args.should_pass and static_findings:
        print("STATIC CHECKS FAILED:\n" + "\n".join(static_findings), file=sys.stderr)
        return 2

    if not args.should_pass and not static_findings:
        print("EXPECTED FAIL BUT NO STATIC ISSUES FOUND", file=sys.stderr)
        return 3

    # Functional checks only when expecting a pass
    if args.should_pass:
        func_issues = run_functional_checks(path)
        if func_issues:
            print("FUNCTIONAL CHECKS FAILED:\n" + "\n".join(func_issues), file=sys.stderr)
            return 2

    # Success
    print(json.dumps({
        "file": str(path),
        "static_findings": static_findings,
        "functional_issues": [] if args.should_pass else None,
        "status": "OK" if args.should_pass else "HAS_ISSUES"
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
