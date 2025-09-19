# Manion Backend API

수학 문제 이미지를 GPT로 처리하여 JSON 결과를 반환하는 FastAPI 기반 백엔드 API 서버입니다.

## 기능

- 수학 문제 이미지 업로드 및 처리
- GPT-4 Vision을 통한 이미지 분석
- JSON 형태의 구조화된 결과 반환
- Input/Output 폴더 관리

## 설치 및 실행

### 1. 가상환경 생성 및 활성화

```bash
# 가상환경 생성
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 환경 변수 설정

`.env` 파일을 생성하고 OpenAI API 키를 설정하세요:

```bash
# .env 파일 내용
OPENAI_API_KEY=your_openai_api_key_here
DEBUG=True
```

### 4. 서버 실행

```bash
a실행
python app/main.py
```
b실행


서버는 `http://localhost:8000`에서 실행됩니다.

# 5. 테스트 실행
a
python test/test_client.py Input/1.png -v

b
python app/b_geo_codegen/b_geo.py

c
python -m app.c_geo_compute.main Output/b_geo_codegen/b_specini.json
## API 문서

서버 실행 후 다음 URL에서 API 문서를 확인할 수 있습니다:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API 엔드포인트

### 이미지 처리
- `POST /process-image` - 이미지 파일 업로드하여 처리
- `GET /process-existing-image/{filename}` - Input 폴더의 기존 이미지 처리
- `GET /list-input-files` - Input 폴더 파일 목록 조회
- `GET /list-output-files` - Output/a_logic 폴더 JSON 파일 목록 조회

### 기본
- `GET /` - API 상태 확인
- `GET /health` - 헬스 체크

## 파일 구조

```
Manion/
├── app/
│   ├── a_logic/
│   │   ├── a_logic.py          # 핵심 처리 로직
│   │   ├── a_prompt.txt        # GPT 프롬프트
│   │   └── *.json              # 처리 결과 JSON 파일들
│   ├── core/
│   │   └── config.py           # 설정
│   └── main.py                 # FastAPI 서버
├── Input/                      # 업로드된 이미지 저장
│   └── *.png, *.jpg, etc.
├── Output/
│   └── a_logic/                # 처리 결과 JSON 저장
│       └── *.json
├── .env                        # 환경 변수
├── requirements.txt            # 의존성
└── README.md
```

## 사용 예시

### 서버 실행 후 API 사용

1. 이미지 업로드:
```bash
curl -X POST "http://localhost:8000/process-image" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_math_problem.png"
```

2. 기존 이미지 처리:
```bash
curl -X GET "http://localhost:8000/process-existing-image/1.png"
```

### 서버 없이 직접 테스트

1. 단일 이미지 처리:
```bash
python test/test_client.py Input/1.png -v
```

2. 여러 이미지 일괄 처리:
```bash
python test/batch_test.py Input -v
```

3. 모든 테스트 실행:
```bash
python test/run_tests.py
```

## 라이선스

MIT License