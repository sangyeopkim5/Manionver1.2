from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
import json
from pathlib import Path
from a_logic.a_logic import MathProblemProcessor
from b_geo_codegen.b_geo import GeometrySpecGenerator
from c_geo_compute import solve_in_problem_dir

app = FastAPI(
    title="Manion API",
    version="1.0.0",
    description="Manion Backend API"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Welcome to Manion API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/process-image")
async def process_math_problem_image(file: UploadFile = File(...)):
    """
    수학 문제 이미지를 업로드하고 GPT로 처리하여 JSON 결과를 반환합니다.
    """
    try:
        # 파일 확장자 검증
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            raise HTTPException(status_code=400, detail="지원하지 않는 파일 형식입니다. 이미지 파일만 업로드해주세요.")
        
        # Input 폴더 생성 (없으면)
        input_dir = Path("Input")
        input_dir.mkdir(exist_ok=True)
        
        # 업로드된 파일을 Input 폴더에 저장
        file_path = input_dir / file.filename
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # MathProblemProcessor로 이미지 처리
        processor = MathProblemProcessor()
        result = processor.process_problem_image(str(file_path))
        
        # 에러가 있으면 HTTP 에러 반환
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"처리 중 오류가 발생했습니다: {str(e)}")


@app.get("/process-existing-image/{filename}")
async def process_existing_image(filename: str):
    """
    Input 폴더에 있는 기존 이미지 파일을 처리합니다.
    """
    try:
        # 파일 경로 확인
        file_path = Path("Input") / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="파일을 찾을 수 없습니다.")
        
        # MathProblemProcessor로 이미지 처리
        processor = MathProblemProcessor()
        result = processor.process_problem_image(str(file_path))
        
        # 에러가 있으면 HTTP 에러 반환
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"처리 중 오류가 발생했습니다: {str(e)}")


@app.get("/list-input-files")
async def list_input_files():
    """
    Input 폴더의 파일 목록을 반환합니다.
    """
    try:
        input_dir = Path("Input")
        if not input_dir.exists():
            return {"files": []}
        
        files = []
        for file_path in input_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
                files.append({
                    "filename": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": file_path.stat().st_mtime
                })
        
        return {"files": files}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"파일 목록 조회 중 오류가 발생했습니다: {str(e)}")


@app.get("/list-output-files")
async def list_output_files():
    """
    Output/a_logic 폴더의 JSON 파일 목록을 반환합니다.
    """
    try:
        output_dir = Path("Output") / "a_logic"
        if not output_dir.exists():
            return {"files": []}
        
        files = []
        for file_path in output_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() == '.json':
                files.append({
                    "filename": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": file_path.stat().st_mtime
                })
        
        return {"files": files}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"파일 목록 조회 중 오류가 발생했습니다: {str(e)}")


@app.post("/generate-geometry-spec")
async def generate_geometry_spec(
    image_filename: str,
    output_filename: str = "b_specini.json"
):
    """
    이미지를 받아서 기하학적 spec.json을 생성합니다.
    """
    try:
        # 파일 경로 확인
        image_path = Path("Input") / image_filename
        
        if not image_path.exists():
            raise HTTPException(status_code=404, detail=f"이미지 파일을 찾을 수 없습니다: {image_filename}")
        
        # GeometrySpecGenerator로 spec 생성
        generator = GeometrySpecGenerator()
        result = generator.generate_geometry_spec(str(image_path), output_filename)
        
        # 에러가 있으면 HTTP 에러 반환
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"spec 생성 중 오류가 발생했습니다: {str(e)}")


@app.get("/list-geo-output-files")
async def list_geo_output_files():
    """
    Output/b_geo_codegen 폴더의 JSON 파일 목록을 반환합니다.
    """
    try:
        output_dir = Path("Output") / "b_geo_codegen"
        if not output_dir.exists():
            return {"files": []}
        
        files = []
        for file_path in output_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() == '.json':
                files.append({
                    "filename": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": file_path.stat().st_mtime
                })
        
        return {"files": files}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"파일 목록 조회 중 오류가 발생했습니다: {str(e)}")


@app.post("/validate-geometry")
async def validate_geometry(
    spec_filename: str = "b_specini.json"
):
    """
    b_specini.json을 받아서 c_geo_compute로 기하학적 검증을 수행합니다.
    - b_specini.json 내용은 그대로 보존하고,
    - planner 계산 결과(points, warnings, scale_factor)만 덧붙여 c_specfin.json 저장.
    """
    import shutil
    from c_geo_compute.planner import np_encoder  # numpy array safe encoder

    # 파일 경로 확인
    b_specini_path = Path("Output") / "b_geo_codegen" / spec_filename
    if not b_specini_path.exists():
        raise HTTPException(status_code=404, detail=f"Spec 파일을 찾을 수 없습니다: {spec_filename}")

    temp_dir = Path("temp_c_geo_compute")
    try:
        temp_dir.mkdir(exist_ok=True)
        spec_file = temp_dir / "spec.json"
        shutil.copy2(b_specini_path, spec_file)

        # solve 실행
        result = solve_in_problem_dir(str(temp_dir), overwrite=True)

        # 원본 spec 불러오기
        with spec_file.open("r", encoding="utf-8") as f:
            original_spec = json.load(f)

        # result와 병합 → b_specini.json 구조 유지
        merged_result = {
            "status": result.get("status", "unknown"),
            "points": result.get("points", {}),
            "scale_factor": result.get("scale_factor", 1.0),
            "warnings": result.get("warnings", []),
            "spec": original_spec,
            "meta": {
                "source": "c_geo_compute",
                "input_file": str(b_specini_path),
                "processing_stage": "geometry_validation"
            }
        }

        # 결과 저장
        output_dir = Path("Output/c_geo_compute")
        output_dir.mkdir(parents=True, exist_ok=True)
        result_file = output_dir / "c_specfin.json"
        with result_file.open("w", encoding="utf-8") as f:
            json.dump(merged_result, f, ensure_ascii=False, indent=2, default=np_encoder)

        # 에러 체크
        if result.get("status") == "error":
            raise HTTPException(status_code=500, detail=result.get("error", "검증 중 오류가 발생했습니다."))

        return JSONResponse(content=merged_result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"기하학적 검증 중 오류가 발생했습니다: {str(e)}")
    finally:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)


@app.get("/list-geo-compute-output-files")
async def list_geo_compute_output_files():
    """
    Output/c_geo_compute 폴더의 JSON 파일 목록을 반환합니다.
    """
    try:
        output_dir = Path("Output") / "c_geo_compute"
        if not output_dir.exists():
            return {"files": []}
        
        files = []
        for file_path in output_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() == '.json':
                files.append({
                    "filename": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": file_path.stat().st_mtime
                })
        
        return {"files": files}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"파일 목록 조회 중 오류가 발생했습니다: {str(e)}")


@app.get("/get-geo-compute-result")
async def get_geo_compute_result():
    """
    c_geo_compute의 최신 결과(c_specfin.json)를 반환합니다.
    """
    try:
        result_file = Path("Output") / "c_geo_compute" / "c_specfin.json"
        
        if not result_file.exists():
            raise HTTPException(status_code=404, detail="c_geo_compute 결과 파일을 찾을 수 없습니다.")
        
        with open(result_file, "r", encoding="utf-8") as f:
            result = json.load(f)
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"결과 파일 읽기 중 오류가 발생했습니다: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
