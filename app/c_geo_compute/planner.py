from __future__ import annotations
import json, os, math, numpy as np
from pathlib import Path
import glob

from .geom_utils import v3, rotate, fit_into_box, compute_point_from_angle, construct_polygon_points
from .angle_rules import measured_inner_deg, measured_outer_deg
from .templates import solve_quad_diaglen_ang, solve_square_with_ADE

# ==========================
# 🔧 NumPy 안전 직렬화 헬퍼
# ==========================
def np_encoder(obj):
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.float32, np.float64)):
        return float(obj)
    if isinstance(obj, (np.int32, np.int64)):
        return int(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

def _serialize_points(points: dict) -> dict:
    return {k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in points.items()}

# ==========================
# 📥 Spec 로드
# ==========================
def load_spec(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

# ==========================
# 🧠 Spec 해석 & 검증
# ==========================
def plan_and_solve(spec: dict):
    t = spec["type"]

    # --- 1) 좌표 해석 ---
    if t == "quad_diag2len2ang":
        A = v3(*spec["seed"]["A"])
        D = v3(*spec["seed"]["D"])
        sol = solve_quad_diaglen_ang(
            A, D,
            spec["angles"]["DAC"], spec["angles"]["ADB"],
            spec["lengths"]["AC"], spec["lengths"]["BD"]
        )
        if sol is None:
            raise RuntimeError("조건을 만족하는 사각형을 못 찾음")
        points = sol

    elif t == "square_with_ADE":
        points = solve_square_with_ADE(spec["lengths"]["side"], spec["angles"]["ADE"])

    elif t == "triangle":
        points = solve_triangle(spec)

    elif t == "quadrilateral":
        points = solve_quadrilateral(spec)

    elif t == "parallelogram":
        points = solve_parallelogram(spec)

    elif t == "polygon":
        points = solve_polygon(spec)

    elif t == "circle_case":
        points = solve_circle_case(spec)

    else:
        raise NotImplementedError(f"unknown spec.type={t}")

    # --- 2) 각도 검증 ---
    warnings = []
    for ex in spec.get("extras", []):
        if ex.get("type") == "angle" and ex.get("deg") is not None:
            apex, p, q = ex["apex"], ex["p"], ex["q"]
            if apex in points and p in points and q in points:
                V, P, Q = points[apex], points[p], points[q]
                mode = ex.get("mode", "inner").lower()
                measured = measured_outer_deg(V, P, Q) if mode == "outer" else measured_inner_deg(V, P, Q)
                given = float(ex["deg"])
                if abs(measured - given) > spec.get("solver", {}).get("tolerance", 1.0):
                    warnings.append({
                        "type": "angle_mismatch",
                        "apex": apex,
                        "p": p,
                        "q": q,
                        "given_deg": given,
                        "measured_deg": measured,
                        "diff": measured - given
                    })

    return {"points": points, "warnings": warnings}

# ==========================
# 📐 Solver 함수들
# ==========================
def solve_triangle(spec):
    lengths = spec.get("lengths", {})
    angles = spec.get("angles", {})

    AB = lengths.get("AB")
    AC = lengths.get("AC")
    BC = lengths.get("BC")

    angleA = angles.get("A") if "A" in angles else None
    if isinstance(angleA, dict):
        angleA = angleA.get("deg", angleA)

    pts = {}
    pts["A"] = np.array([0.0, 0.0, 0.0])
    if AB is None:
        AB = 1.0
    pts["B"] = np.array([AB, 0.0, 0.0])

    if AC and angleA:
        pts["C"] = v3(*compute_point_from_angle(pts["A"], AB, angleA, AC))
    elif AC and BC:
        cosA = (AB**2 + AC**2 - BC**2) / (2 * AB * AC)
        cosA = max(min(cosA, 1), -1)
        angleA = math.degrees(math.acos(cosA))
        pts["C"] = v3(*compute_point_from_angle(pts["A"], AB, angleA, AC))
    else:
        raise ValueError("[planner.solve_triangle] 삼각형 해석 불가: 조건 부족")

    return pts

def solve_quadrilateral(spec):
    return construct_polygon_points(spec["border_order"], spec.get("lengths", {}), spec.get("angles", {}))

def solve_parallelogram(spec):
    AB = spec["lengths"]["AB"]
    BC = spec["lengths"]["BC"]
    angleA = spec["angles"]["A"]
    if isinstance(angleA, dict):
        angleA = angleA.get("deg", angleA)

    pts = {}
    pts["A"] = v3(0, 0)
    pts["B"] = v3(AB, 0)
    Cx, Cy = compute_point_from_angle(pts["A"], AB, angleA, BC)
    pts["C"] = v3(Cx, Cy)
    pts["D"] = v3(Cx - AB, Cy)
    return pts

def solve_polygon(spec):
    return construct_polygon_points(spec["border_order"], spec.get("lengths", {}), spec.get("angles", {}))

def solve_circle_case(spec):
    circle_info = spec["constraints"]["circle"]["circle1"]
    center_name = circle_info["center"]
    radius = circle_info["radius"]

    pts = {center_name: v3(0, 0)}
    tangents = spec["constraints"].get("tangent", [])
    for tg in tangents:
        if tg[1] == "circle1":
            pts[tg[0]] = v3(radius, 0.0)
    return pts

# ==========================
# 📏 스케일링
# ==========================
def scale_into_box(points: dict, box):
    box_min = np.array(box["min"] + [0.0])
    box_max = np.array(box["max"] + [0.0])
    order = list(points.keys())
    arr, s = fit_into_box([points[k] for k in order], box_min, box_max, margin=box.get("margin", 0.2))
    return {k: arr[i] for i, k in enumerate(order)}, s

# ==========================
# 🚀 고수준 solve 함수들 (spec 유지)
# ==========================
def _inject_solution_into_spec(spec: dict, points: dict, scale_factor: float, warnings: list):
    spec["original_points"] = _serialize_points(points)
    if "box" in spec:
        scaled_points, _ = scale_into_box(points, spec["box"])
        spec["seed"] = _serialize_points(scaled_points)
        spec["scale_factor"] = scale_factor
    else:
        spec["seed"] = _serialize_points(points)
        spec["scale_factor"] = 1.0
    spec["warnings"] = warnings
    spec["status"] = "solved"
    return spec

def solve_in_problem_dir(problem_dir, overwrite=True):
    problem_dir = Path(problem_dir)
    spec_path = problem_dir / "spec.json"
    result_path = problem_dir / "geo_result.json"

    if not spec_path.exists():
        return {"status": "error", "error": f"spec.json not found in {problem_dir}"}

    try:
        spec = load_spec(str(spec_path))
        solve_result = plan_and_solve(spec)
        points, warnings = solve_result["points"], solve_result.get("warnings", [])
        scaled_points, scale_factor = (scale_into_box(points, spec["box"]) if "box" in spec else (points, 1.0))
        final_spec = _inject_solution_into_spec(spec, points, scale_factor, warnings)

        with result_path.open("w", encoding="utf-8") as f:
            json.dump(final_spec, f, ensure_ascii=False, indent=2, default=np_encoder)

        return final_spec
    except Exception as e:
        return {"status": "error", "error": str(e)}

def solve_spec(spec: dict) -> dict:
    try:
        solve_result = plan_and_solve(spec)
        points, warnings = solve_result["points"], solve_result.get("warnings", [])
        scaled_points, scale_factor = (scale_into_box(points, spec["box"]) if "box" in spec else (points, 1.0))
        return _inject_solution_into_spec(spec, points, scale_factor, warnings)
    except Exception as e:
        return {"status": "error", "error": str(e)}

def solve_spec_file(spec_path: str) -> dict:
    try:
        spec = load_spec(spec_path)
        return solve_spec(spec)
    except Exception as e:
        return {"status": "error", "error": f"Failed to load or solve spec from {spec_path}: {str(e)}"}

def solve_all_specs_in_problem_dir(problem_dir, overwrite=True):
    problem_dir = Path(problem_dir)
    results = []
    spec_files = sorted(glob.glob(str(problem_dir / "spec_*.json")))

    for spec_file in spec_files:
        try:
            spec = load_spec(spec_file)
            solve_result = plan_and_solve(spec)
            points, warnings = solve_result["points"], solve_result.get("warnings", [])
            scaled_points, scale_factor = (scale_into_box(points, spec["box"]) if "box" in spec else (points, 1.0))
            final_spec = _inject_solution_into_spec(spec, points, scale_factor, warnings)

            result_path = Path(spec_file).with_name(f"geo_result_{Path(spec_file).stem.split('_')[1]}.json")
            with result_path.open("w", encoding="utf-8") as f:
                json.dump(final_spec, f, ensure_ascii=False, indent=2, default=np_encoder)

            results.append(final_spec)
        except Exception as e:
            results.append({"status": "error", "error": str(e)})
    return results
