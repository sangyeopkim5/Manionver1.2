#!/usr/bin/env python3
"""
Manion Test Runner
모든 테스트를 실행하는 메인 스크립트
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """명령어 실행 및 결과 출력"""
    print(f"🔄 {description}")
    print(f"   명령어: {command}")
    print("-" * 50)
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print(f"✅ {description} 성공")
            if result.stdout:
                print("출력:")
                print(result.stdout)
        else:
            print(f"❌ {description} 실패")
            if result.stderr:
                print("오류:")
                print(result.stderr)
        
        print("=" * 50)
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ {description} 중 예외 발생: {str(e)}")
        print("=" * 50)
        return False

def main():
    print("🚀 Manion Test Suite 시작")
    print("=" * 50)
    
    # 현재 디렉토리를 프로젝트 루트로 설정
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # 테스트 목록
    tests = [
        {
            "command": "python test/test_client.py Input/1.png -v",
            "description": "단일 이미지 처리 테스트"
        },
        {
            "command": "python test/batch_test.py Input -v",
            "description": "배치 이미지 처리 테스트"
        }
    ]
    
    # Input 폴더에 이미지가 있는지 확인
    input_dir = Path("Input")
    if not input_dir.exists() or not any(input_dir.glob("*")):
        print("⚠️  Input 폴더에 이미지가 없습니다. 테스트용 이미지를 추가해주세요.")
        print("   예: Input/1.png, Input/2.jpg 등")
        return 1
    
    # 각 테스트 실행
    success_count = 0
    total_count = len(tests)
    
    for i, test in enumerate(tests, 1):
        print(f"📋 테스트 {i}/{total_count}: {test['description']}")
        if run_command(test["command"], test["description"]):
            success_count += 1
    
    # 결과 요약
    print("📊 테스트 결과 요약")
    print("=" * 50)
    print(f"✅ 성공: {success_count}/{total_count}")
    print(f"❌ 실패: {total_count - success_count}/{total_count}")
    
    if success_count == total_count:
        print("🎉 모든 테스트 통과!")
        return 0
    else:
        print("⚠️  일부 테스트 실패")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
