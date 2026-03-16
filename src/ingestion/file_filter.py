"""
파일 필터링 유틸리티

자동 생성 파일 및 불필요한 파일을 제외하는 로직
"""

import os
from pathlib import Path
from typing import List


class FileFilter:
    """C# 프로젝트 파일 필터링"""
    
    # 제외할 디렉토리
    EXCLUDED_DIRS = {
        'bin', 'obj', '.git', '.vs', '.vscode', 
        'packages', 'node_modules', 'TestResults'
    }
    
    # 제외할 파일 패턴 (소문자)
    # Designer.cs는 제외하지 않음 - UI 구조와 이벤트 연결 정보가 필요
    EXCLUDED_PATTERNS = {
        'g.cs',             # WPF 자동 생성 파일
        'g.i.cs',           # WPF 자동 생성 파일
        'assemblyinfo.cs',  # 어셈블리 정보
        'assemblyattributes.cs',
        'temporarygeneratedfile',
    }
    
    # 제외할 확장자
    EXCLUDED_EXTENSIONS = {
        '.resx', '.designer', '.settings', '.csproj.user',
        '.suo', '.user', '.cache', '.dll', '.exe', '.pdb'
    }
    
    @staticmethod
    def should_analyze(file_path: str) -> bool:
        """
        파일을 분석해야 하는지 판단
        
        Args:
            file_path: 파일 경로
            
        Returns:
            True: 분석 대상, False: 제외
        """
        path = Path(file_path)
        
        # 1. 확장자 체크
        if not file_path.endswith('.cs'):
            return False
        
        # 2. 제외 확장자 체크
        for ext in FileFilter.EXCLUDED_EXTENSIONS:
            if file_path.endswith(ext):
                return False
        
        # 3. 파일명 패턴 체크 (대소문자 무관)
        filename_lower = path.name.lower()
        for pattern in FileFilter.EXCLUDED_PATTERNS:
            if pattern in filename_lower:
                return False
        
        # 4. 디렉토리 체크
        for part in path.parts:
            if part in FileFilter.EXCLUDED_DIRS:
                return False
        
        return True
    
    @staticmethod
    def is_designer_file(file_path: str) -> bool:
        """
        Designer.cs 파일인지 확인
        
        Args:
            file_path: 파일 경로
            
        Returns:
            True: Designer 파일, False: 일반 파일
        """
        filename_lower = Path(file_path).name.lower()
        return 'designer.cs' in filename_lower
    
    @staticmethod
    def filter_files(file_paths: List[str]) -> List[str]:
        """
        파일 목록을 필터링
        
        Args:
            file_paths: 파일 경로 리스트
            
        Returns:
            필터링된 파일 경로 리스트
        """
        return [f for f in file_paths if FileFilter.should_analyze(f)]
    
    @staticmethod
    def scan_directory(root_dir: str, target_path: str = None) -> List[str]:
        """
        디렉토리를 스캔하여 분석 대상 파일 수집
        
        Args:
            root_dir: 루트 디렉토리
            target_path: 특정 경로 필터 (선택)
            
        Returns:
            분석 대상 파일 경로 리스트
        """
        result = []
        
        for root, dirs, files in os.walk(root_dir):
            # 제외 디렉토리 필터링 (in-place 수정)
            dirs[:] = [d for d in dirs if d not in FileFilter.EXCLUDED_DIRS]
            
            for file in files:
                if not file.endswith('.cs'):
                    continue
                
                file_path = os.path.join(root, file)
                
                # 파일 필터링
                if not FileFilter.should_analyze(file_path):
                    continue
                
                # 타겟 경로 필터링
                if target_path:
                    rel_path_norm = os.path.normpath(os.path.relpath(file_path, root_dir))
                    target_paths = [os.path.normpath(p.strip()) for p in target_path.split('|') if p.strip()]
                    
                    matched = False
                    for p in target_paths:
                        if p in rel_path_norm:
                            matched = True
                            break
                            
                    if not matched:
                        continue
                
                result.append(file_path)
        
        return result


# 사용 예시
if __name__ == "__main__":
    # 테스트
    test_files = [
        "FormMain.cs",
        "FormMain.Designer.cs",
        "FormMain.designer.cs",
        "bin/Debug/FormMain.cs",
        "obj/Debug/FormMain.cs",
        "AssemblyInfo.cs",
        "UserControl.g.cs",
        "App.xaml.g.i.cs",
        "Helper.cs",
        "Service.cs",
    ]
    
    print("파일 필터링 테스트:")
    for file in test_files:
        result = "✅ 분석" if FileFilter.should_analyze(file) else "❌ 제외"
        print(f"{result}: {file}")
