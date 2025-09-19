#!/usr/bin/env python3
"""
Manion Batch Test Client
여러 이미지를 한 번에 처리하는 배치 테스트 스크립트
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.a_logic.a_logic import MathProblemProcessor

def process_images_in_folder(folder_path, output_folder=None, verbose=False):
    """폴더 내의 모든 이미지를 처리"""
    folder_path = Path(folder_path)
    
    if not folder_path.exists():
        print(f"❌ 폴더를 찾을 수 없습니다: {folder_path}")
        return False
    
    # 지원하는 이미지 확장자
    image_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.bmp']
    
    # 이미지 파일 찾기
    image_files = []
    for ext in image_extensions:
        image_files.extend(folder_path.glob(f"*{ext}"))
        image_files.extend(folder_path.glob(f"*{ext.upper()}"))
    
    if not image_files:
        print(f"❌ 폴더에서 이미지 파일을 찾을 수 없습니다: {folder_path}")
        return False
    
    print(f"📁 발견된 이미지 파일: {len(image_files)}개")
    print("=" * 50)
    
    # 결과 저장용
    results = []
    processor = MathProblemProcessor()
    
    for i, image_file in enumerate(image_files, 1):
        print(f"🔄 처리 중 ({i}/{len(image_files)}): {image_file.name}")
        
        try:
            # 출력 파일명 생성
            output_filename = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
            
            # 이미지 처리
            result = processor.process_problem_image(str(image_file), output_filename)
            
            if "error" in result:
                print(f"  ❌ 오류: {result['error']}")
                results.append({
                    "file": str(image_file),
                    "status": "error",
                    "error": result["error"]
                })
            else:
                print(f"  ✅ 완료: {result.get('saved_path', 'Unknown')}")
                results.append({
                    "file": str(image_file),
                    "status": "success",
                    "saved_path": result.get("saved_path", ""),
                    "problem_text": result.get("problem_text_raw", "")[:100] + "..." if result.get("problem_text_raw") else ""
                })
                
        except Exception as e:
            print(f"  ❌ 예외 발생: {str(e)}")
            results.append({
                "file": str(image_file),
                "status": "exception",
                "error": str(e)
            })
        
        print("-" * 30)
    
    # 배치 결과 요약
    print("📊 배치 처리 결과 요약")
    print("=" * 50)
    
    success_count = sum(1 for r in results if r["status"] == "success")
    error_count = sum(1 for r in results if r["status"] == "error")
    exception_count = sum(1 for r in results if r["status"] == "exception")
    
    print(f"✅ 성공: {success_count}개")
    print(f"❌ 오류: {error_count}개")
    print(f"⚠️  예외: {exception_count}개")
    print(f"📁 총 처리: {len(results)}개")
    
    # 배치 결과를 JSON으로 저장
    batch_result_file = Path("Output/a_logic") / f"batch_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    batch_result_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(batch_result_file, 'w', encoding='utf-8') as f:
        json.dump({
            "batch_info": {
                "timestamp": datetime.now().isoformat(),
                "total_files": len(results),
                "success_count": success_count,
                "error_count": error_count,
                "exception_count": exception_count
            },
            "results": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"📄 배치 결과 저장: {batch_result_file}")
    
    return success_count > 0

def main():
    parser = argparse.ArgumentParser(description='Manion Batch Test Client - 여러 이미지 일괄 처리')
    parser.add_argument('folder_path', help='처리할 이미지가 있는 폴더 경로')
    parser.add_argument('-v', '--verbose', action='store_true', help='상세 출력')
    
    args = parser.parse_args()
    
    print("🚀 Manion Batch Test Client 시작")
    print("=" * 50)
    
    success = process_images_in_folder(args.folder_path, verbose=args.verbose)
    
    if success:
        print("🎉 배치 처리 완료!")
        return 0
    else:
        print("❌ 배치 처리 실패!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
