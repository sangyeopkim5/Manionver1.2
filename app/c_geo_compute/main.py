from __future__ import annotations
import json, shutil, sys
from pathlib import Path
import numpy as np

from app.c_geo_compute.planner import solve_in_problem_dir
from app.c_geo_compute.planner import np_encoder  # numpy 직렬화 헬퍼 사용

def main(input_spec_path: str):
    print(f"🚀 c_geo_compute 시작: {input_spec_path}")

    input_spec = Path(input_spec_path)
    if not input_spec.exists():
        print(f"❌ Spec 파일 없음: {input_spec}")
        sys.exit(1)

    # temp 작업 디렉터리 준비
    temp_dir = Path("temp_c_geo_compute")
    temp_dir.mkdir(exist_ok=True)
    spec_path = temp_dir / "spec.json"
    shutil.copy(input_spec, spec_path)
    print(f"📁 Spec 파일 준비: {spec_path}")

    # solve 실행
    result = solve_in_problem_dir(temp_dir, overwrite=True)

    # spec.json 내용 다시 로드해서 result에 병합
    try:
        with spec_path.open("r", encoding="utf-8") as f:
            spec_data = json.load(f)
        result["spec"] = spec_data
    except Exception as e:
        print(f"⚠️ spec 로드 실패: {e}")

    # meta 추가
    result.setdefault("meta", {})
    result["meta"]["source"] = "c_geo_compute"
    result["meta"]["input_file"] = str(input_spec)
    result["meta"]["processing_stage"] = "geometry_validation"

    # 결과 저장
    output_dir = Path("Output/c_geo_compute")
    output_dir.mkdir(parents=True, exist_ok=True)
    result_path = output_dir / "c_specfin.json"

    with result_path.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=np_encoder)

    print(f"✅ 완료! 결과 저장: {result_path}")
    print(f"📊 상태: {result.get('status', 'unknown')}")
    if result.get("status") == "error":
        print(f"❌ 에러: {result.get('error')}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m app.c_geo_compute.main <specini.json>")
        sys.exit(1)
    main(sys.argv[1])
