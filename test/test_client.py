#!/usr/bin/env python3
"""
Manion Test Client
서버 없이 직접 이미지 처리를 테스트할 수 있는 클라이언트 스크립트
"""

import os
import sys
import json
import argparse
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.a_logic.a_logic import MathProblemProcessor

def main():
    parser = argparse.ArgumentParser(description='Manion Test Client - 이미지 처리 테스트')
    parser.add_argument('image_path', help='처리할 이미지 파일 경로')
    parser.add_argument('-o', '--output', help='출력 파일명 (확장자 제외)')
    parser.add_argument('-v', '--verbose', action='store_true', help='상세 출력')
    
    args = parser.parse_args()
    
    # 이미지 파일 존재 확인
    image_path = Path(args.image_path)
    if not image_path.exists():
        print(f"❌ 오류: 이미지 파일을 찾을 수 없습니다: {image_path}")
        return 1
    
    if not image_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
        print(f"❌ 오류: 지원하지 않는 파일 형식입니다: {image_path.suffix}")
        return 1
    
    print(f"🚀 이미지 처리 시작: {image_path}")
    print("=" * 50)
    
    try:
        # MathProblemProcessor 초기화
        processor = MathProblemProcessor()
        
        if args.verbose:
            print("✅ MathProblemProcessor 초기화 완료")
            print(f"📁 프롬프트 파일: {processor.prompt_file}")
        
        # 이미지 처리
        result = processor.process_problem_image(str(image_path), args.output)
        
        if "error" in result:
            print(f"❌ 처리 중 오류 발생: {result['error']}")
            return 1
        
        print("✅ 이미지 처리 완료!")
        print("=" * 50)
        
        # 결과 출력
        if args.verbose:
            print("📋 처리 결과:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("📋 처리 결과 요약:")
            if "problem_text_raw" in result:
                print(f"  - 문제 텍스트: {result['problem_text_raw'][:100]}...")
            if "outline" in result:
                sections = result.get("outline", {}).get("sections", [])
                print(f"  - 섹션 수: {len(sections)}")
                for section in sections:
                    print(f"    * {section.get('id', 'Unknown')}: {section.get('role', 'Unknown')}")
            if "saved_path" in result:
                print(f"  - 저장 경로: {result['saved_path']}")
        
        print("=" * 50)
        print("🎉 테스트 완료!")
        
        return 0
        
    except Exception as e:
        print(f"❌ 예상치 못한 오류 발생: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
