# Manion Test Suite

서버 없이 직접 이미지 처리를 테스트할 수 있는 클라이언트 도구들입니다.

## 파일 구조

```
test/
├── test_client.py      # 단일 이미지 처리 테스트
├── batch_test.py       # 여러 이미지 일괄 처리 테스트
├── run_tests.py        # 모든 테스트 실행
└── README.md           # 이 파일
```

## 사용법

### 1. 단일 이미지 처리 테스트

```bash
# 기본 사용법
python test/test_client.py Input/1.png

# 상세 출력과 함께
python test/test_client.py Input/1.png -v

# 출력 파일명 지정
python test/test_client.py Input/1.png -o my_result
```

### 2. 여러 이미지 일괄 처리 테스트

```bash
# Input 폴더의 모든 이미지 처리
python test/batch_test.py Input

# 상세 출력과 함께
python test/batch_test.py Input -v
```

### 3. 모든 테스트 실행

```bash
# 모든 테스트를 순차적으로 실행
python test/run_tests.py
```

## Windows에서 실행하는 방법

### 방법 1: Python 명령어 사용 (권장)

```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정 (.env 파일에 OpenAI API 키 설정)
# .env 파일 내용:
# OPENAI_API_KEY=your_openai_api_key_here

# 테스트 실행
python test/test_client.py Input/1.png -v
```

### 방법 2: py 명령어 사용

```bash
# Python 3.11이 설치되어 있다면
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
py test/test_client.py Input/1.png -v
```

### 방법 3: 전체 경로 사용

```bash
# Python 실행 파일의 전체 경로 사용
C:\Python311\python.exe -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
C:\Python311\python.exe test/test_client.py Input/1.png -v
```

## 테스트 전 준비사항

1. **OpenAI API 키 설정**
   - `.env` 파일에 `OPENAI_API_KEY=your_api_key_here` 추가

2. **테스트용 이미지 준비**
   - `Input/` 폴더에 수학 문제 이미지 파일들 추가
   - 지원 형식: PNG, JPG, JPEG, GIF, BMP

3. **의존성 설치**
   ```bash
   pip install -r requirements.txt
   ```

## 출력 결과

### 단일 이미지 처리
- 결과는 `Output/a_logic/` 폴더에 JSON 파일로 저장
- 파일명: `YYYYMMDD_HHMMSS_result.json`

### 배치 처리
- 각 이미지별로 개별 JSON 파일 생성
- 배치 결과 요약: `batch_result_YYYYMMDD_HHMMSS.json`

## 문제 해결

### 1. Python 명령어를 찾을 수 없는 경우
```bash
# Python 설치 확인
python --version
# 또는
py --version

# PATH 환경변수에 Python 경로 추가
```

### 2. 모듈을 찾을 수 없는 경우
```bash
# 프로젝트 루트에서 실행하는지 확인
cd C:\Users\PC\Desktop\Manion
python test/test_client.py Input/1.png
```

### 3. OpenAI API 키 오류
```bash
# .env 파일 확인
cat .env
# 또는
type .env

# API 키가 올바른지 확인
```

## 예시 실행 결과

```
🚀 이미지 처리 시작: Input/1.png
==================================================
✅ MathProblemProcessor 초기화 완료
📁 프롬프트 파일: app\a_logic\a_prompt.txt
✅ 이미지 처리 완료!
==================================================
📋 처리 결과 요약:
  - 문제 텍스트: 다음 수학 문제를 해결하시오...
  - 섹션 수: 4
    * SEC_PROBLEM: 문제 제시
    * SEC_GIVENS: 조건 분석
    * SEC_WORK: 풀이(전략)
    * SEC_RESULT: 결과 정리
  - 저장 경로: Output\a_logic\20241201_143022_result.json
==================================================
🎉 테스트 완료!
```
