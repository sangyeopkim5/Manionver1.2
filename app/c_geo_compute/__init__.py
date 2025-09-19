"""Deterministic geo-compute stage wrappers with auto-fix retry."""

from pathlib import Path
from typing import Dict, Any
from .planner import solve_spec, solve_spec_file, solve_in_problem_dir as _solve_in_problem_dir, solve_all_specs_in_problem_dir as _solve_all_specs
from .error_handler import retry_with_fix

__all__ = ["solve_spec", "solve_spec_file", "solve_in_problem_dir", "solve_all_specs_in_problem_dir"]


def solve_in_problem_dir(problem_dir, overwrite=True) -> Dict[str, Any]:
    """
    solve_in_problem_dir wrapper with automatic GPT-based spec.json fix.
    1) First try normal solve
    2) If fails -> call retry_with_fix()
    """
    result = _solve_in_problem_dir(problem_dir, overwrite=overwrite)
    if result.get("status") == "error":
        spec_path = Path(problem_dir) / "spec.json"
        err_msg = result.get("error", "Unknown error")
        print(f"[geo_compute] Error encountered, retrying with GPT fix: {err_msg}")
        return retry_with_fix(Path(problem_dir), spec_path, err_msg)
    return result


def solve_all_specs_in_problem_dir(problem_dir, overwrite=True):
    """
    Batch solve all spec_*.json files in problem_dir.
    If any spec fails, attempt GPT auto-fix + retry for that spec only.
    """
    results = []
    raw_results = _solve_all_specs(problem_dir, overwrite=overwrite)
    for res in raw_results:
        if res.get("status") == "error":
            spec_path = Path(res["spec_path"])
            err_msg = res.get("error", "Unknown error")
            print(f"[geo_compute] Error in {spec_path.name}, retrying with GPT fix...")
            fix_result = retry_with_fix(Path(problem_dir), spec_path, err_msg)
            results.append(fix_result)
        else:
            results.append(res)
    return results
