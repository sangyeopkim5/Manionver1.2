import os
import json
import base64
from typing import Dict, Any
from pathlib import Path
import openai

# ===== 1️⃣ .env 파일 로드 =====
def load_env_file():
    """
    프로젝트 루트의 .env 파일을 UTF-8로 읽어 환경변수에 설정.
    필수 키 확인 (OPENAI_API_KEY).
    """
    env_file = Path(".env")
    if not env_file.exists():
        raise FileNotFoundError(".env 파일이 프로젝트 루트에 없습니다. OPENAI_API_KEY를 추가하세요.")

    try:
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()
        print("✅ .env 파일 로드 완료 (UTF-8)")
    except UnicodeDecodeError:
        raise Exception(".env 파일이 UTF-8 인코딩이 아닙니다. VSCode에서 'UTF-8(BOM 없음)'으로 다시 저장하세요.")
    except Exception as e:
        raise Exception(f".env 로드 중 오류: {e}")

# 실행 시 즉시 로드
load_env_file()


class GeometrySpecGenerator:
    def __init__(self):
        """기하학적 spec.json 생성 클래스 초기화"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("환경 변수에 OPENAI_API_KEY가 없습니다. .env 파일을 확인하세요.")

        self.openai_client = openai.OpenAI(api_key=api_key)
        self.prompt_file = Path(__file__).parent / "b_geo_cod_prompt.txt"

    def load_prompt(self) -> str:
        """b_geo_cod_prompt.txt 파일을 읽어서 문자열 반환"""
        if not self.prompt_file.exists():
            raise FileNotFoundError("b_geo_cod_prompt.txt 파일을 찾을 수 없습니다.")
        with open(self.prompt_file, "r", encoding="utf-8") as f:
            return f.read()


    def process_with_gpt(self, image_path: str) -> str:
        """GPT에 이미지만 전송하여 spec.json 생성"""
        try:
            prompt_text = self.load_prompt()

            # 이미지 base64 인코딩
            with open(image_path, "rb") as img:
                image_data = base64.b64encode(img.read()).decode("utf-8")

            response = self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt_text},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_data}"}}
                        ]
                    }
                ]
            )

            result_text = response.choices[0].message.content.strip()
            
            # 빈 문자열이면 그래프로 판단된 경우
            if not result_text:
                return ""
            
            # JSON 유효성 검사
            try:
                json.loads(result_text)
                return result_text
            except json.JSONDecodeError:
                # JSON이 아닌 경우 그대로 반환 (프롬프트에서 JSON만 반환하라고 했으므로)
                return result_text

        except Exception as e:
            raise Exception(f"GPT 처리 중 오류: {e}")

    def save_spec_to_output(self, spec_content: str, output_filename: str = "b_specini.json") -> str:
        """spec.json을 Output/b_geo_codegen 폴더에 저장"""
        try:
            output_dir = Path("Output") / "b_geo_codegen"
            output_dir.mkdir(parents=True, exist_ok=True)

            if not output_filename.endswith(".json"):
                output_filename += ".json"

            output_path = output_dir / output_filename
            
            # 빈 문자열인 경우 (그래프로 판단된 경우) 빈 파일로 저장
            if not spec_content:
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write("")
                return str(output_path)
            
            # JSON인 경우 파싱해서 저장
            try:
                spec_data = json.loads(spec_content)
                with open(output_path, "w", encoding="utf-8") as f:
                    json.dump(spec_data, f, ensure_ascii=False, indent=2)
            except json.JSONDecodeError:
                # JSON이 아닌 경우 그대로 저장
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(spec_content)

            return str(output_path)
        except Exception as e:
            print(f"❌ spec 저장 오류: {e}")
            return ""

    def generate_geometry_spec(self, image_path: str, output_filename: str = "b_specini.json") -> Dict[str, Any]:
        """기하학적 spec.json 생성 파이프라인"""
        try:
            # 입력 파일 존재 확인
            if not os.path.exists(image_path):
                return {"error": f"이미지 파일을 찾을 수 없습니다: {image_path}"}
            
            # GPT로 spec 생성
            spec_content = self.process_with_gpt(image_path)
            
            # 결과 저장
            saved_path = self.save_spec_to_output(spec_content, output_filename)
            
            return {
                "success": True,
                "spec_content": spec_content,
                "saved_path": saved_path,
                "is_graph": not bool(spec_content)  # 빈 문자열이면 그래프로 판단
            }

        except Exception as e:
            return {"error": str(e)}


# 모듈 단독 실행 시 테스트
if __name__ == "__main__":
    generator = GeometrySpecGenerator()
    
    # 테스트 파일 경로
    test_image = "Input/1.png"
    
    if os.path.exists(test_image):
        result = generator.generate_geometry_spec(test_image)
        print("처리 결과:")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"⚠️ 테스트 파일이 없습니다:")
        print(f"  - 이미지: {test_image} ({'존재' if os.path.exists(test_image) else '없음'})")
