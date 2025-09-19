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


class MathProblemProcessor:
    def __init__(self):
        """수학 문제 처리 클래스 초기화"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("환경 변수에 OPENAI_API_KEY가 없습니다. .env 파일을 확인하세요.")

        self.openai_client = openai.OpenAI(api_key=api_key)
        self.prompt_file = Path(__file__).parent / "a_prompt.txt"

    def load_prompt(self) -> str:
        """a_prompt.txt 파일을 읽어서 문자열 반환"""
        if not self.prompt_file.exists():
            raise FileNotFoundError("a_prompt.txt 파일을 찾을 수 없습니다.")
        with open(self.prompt_file, "r", encoding="utf-8") as f:
            return f.read()

    def process_image_with_gpt(self, image_path: str) -> Dict[str, Any]:
        """이미지를 GPT에 전송하여 JSON 응답을 받음"""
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

            result_text = response.choices[0].message.content
            return json.loads(result_text)

        except Exception as e:
            return {"error": str(e)}

    def save_result_to_output(self, result: Dict[str, Any], output_filename: str = None) -> str:
        """결과를 Output/a_logic 폴더에 JSON으로 저장"""
        try:
            output_dir = Path("Output") / "a_logic"
            output_dir.mkdir(parents=True, exist_ok=True)

            if not output_filename:
                output_filename = "a_logicoutput.json"

            if not output_filename.endswith(".json"):
                output_filename += ".json"

            output_path = output_dir / output_filename
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

            return str(output_path)
        except Exception as e:
            print(f"❌ 결과 저장 오류: {e}")
            return ""

    def process_problem_image(self, image_path: str, output_filename: str = None) -> Dict[str, Any]:
        """문제 이미지 처리 파이프라인"""
        if not os.path.exists(image_path):
            return {"error": f"이미지 파일을 찾을 수 없습니다: {image_path}"}

        result = self.process_image_with_gpt(image_path)

        if "error" not in result:
            saved_path = self.save_result_to_output(result, output_filename)
            result["saved_path"] = saved_path

        return result


# 모듈 단독 실행 시 테스트
if __name__ == "__main__":
    processor = MathProblemProcessor()
    test_image = "Input/1.png"
    if os.path.exists(test_image):
        result = processor.process_problem_image(test_image)
        print("처리 결과:")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"⚠️ 테스트 이미지 {test_image} 가 없습니다.")
