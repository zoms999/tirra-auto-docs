"""
Designer Parser 테스트 스크립트
"""

from src.parser.designer_parser import DesignerParser
from src.ingestion.file_filter import FileFilter
import os

def test_designer_parser():
    """AboutBox.designer.cs 파일로 테스트"""
    
    designer_file = ".repos/UB4R/AboutBox.designer.cs"
    
    if not os.path.exists(designer_file):
        print(f"테스트 파일을 찾을 수 없습니다: {designer_file}")
        return
    
    print(f"테스트 파일: {designer_file}")
    print(f"Designer 파일 확인: {FileFilter.is_designer_file(designer_file)}")
    print()
    
    # 파서 초기화
    parser = DesignerParser()
    
    # 파일 읽기
    with open(designer_file, 'rb') as f:
        source_code = f.read()
    
    # 파싱
    print("파싱 시작...")
    chunks = parser.parse_designer_file(designer_file, source_code)
    
    print(f"\n추출된 청크 수: {len(chunks)}")
    print("=" * 80)
    
    # 결과 출력
    for i, chunk in enumerate(chunks, 1):
        print(f"\n[청크 {i}]")
        print(f"이름: {chunk.name}")
        print(f"타입: {chunk.chunk_type}")
        print(f"라인: {chunk.start_line}-{chunk.end_line}")
        print(f"코드 길이: {len(chunk.source_code)} 문자")
        
        if chunk.chunk_type == 'designer_events' and chunk.event_bindings:
            print(f"\n이벤트 바인딩 ({len(chunk.event_bindings)}개):")
            for binding in chunk.event_bindings:
                print(f"  - {binding['control']}.{binding['event']} -> {binding['handler']}()")
        
        print(f"\n코드 미리보기 (처음 200자):")
        print("-" * 80)
        print(chunk.source_code[:200])
        if len(chunk.source_code) > 200:
            print("...")
        print("-" * 80)

if __name__ == "__main__":
    test_designer_parser()
