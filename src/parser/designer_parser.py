"""
WinForms Designer.cs 파일 파서

Designer.cs에서 UI 구조 이해에 필요한 핵심 정보만 추출:
1. InitializeComponent() 메서드 내용
2. 컨트롤 멤버 변수 선언
3. 이벤트 핸들러 연결 정보
"""

import tree_sitter_c_sharp
from tree_sitter import Language, Parser
from src.parser.models import CodeChunk
import hashlib
import re


class DesignerParser:
    def __init__(self):
        self.language = Language(tree_sitter_c_sharp.language(), "c_sharp")
        self.parser = Parser()
        self.parser.set_language(self.language)
        
        # 이벤트 연결 패턴: this.button1.Click += new System.EventHandler(this.button1_Click);
        self.event_pattern = re.compile(
            r'this\.(\w+)\.(\w+)\s*\+=\s*new\s+[\w.]+\(this\.(\w+)\)'
        )
    
    def parse_designer_file(self, file_path: str, source_code: bytes) -> list[CodeChunk]:
        """
        Designer.cs 파일에서 필요한 정보만 추출
        
        Args:
            file_path: 파일 경로
            source_code: 소스 코드 (bytes)
            
        Returns:
            추출된 CodeChunk 리스트
        """
        tree = self.parser.parse(source_code)
        root_node = tree.root_node
        
        chunks = []
        
        # 1. InitializeComponent() 메서드 추출
        init_component = self._extract_init_component(root_node, source_code)
        if init_component:
            chunks.append(init_component)
        
        # 2. 컨트롤 멤버 변수 선언 추출
        control_fields = self._extract_control_fields(root_node, source_code, file_path)
        chunks.extend(control_fields)
        
        # 3. 이벤트 연결 정보 추출
        event_bindings = self._extract_event_bindings(source_code, file_path)
        if event_bindings:
            chunks.append(event_bindings)
        
        return chunks
    
    def _extract_init_component(self, root_node, source_code: bytes) -> CodeChunk | None:
        """InitializeComponent() 메서드 추출"""
        for node in self._walk_tree(root_node):
            if node.type == 'method_declaration':
                name_node = node.child_by_field_name('name')
                if name_node:
                    method_name = source_code[name_node.start_byte:name_node.end_byte].decode('utf-8')
                    
                    if method_name == 'InitializeComponent':
                        chunk_code = source_code[node.start_byte:node.end_byte].decode('utf-8')
                        code_hash = hashlib.md5(chunk_code.encode()).hexdigest()
                        
                        return CodeChunk(
                            name='InitializeComponent',
                            chunk_type='designer_init',
                            source_code=chunk_code,
                            start_line=node.start_point[0] + 1,
                            end_line=node.end_point[0] + 1,
                            code_hash=code_hash,
                            file_path='[Designer]'
                        )
        return None
    
    def _extract_control_fields(self, root_node, source_code: bytes, file_path: str) -> list[CodeChunk]:
        """컨트롤 멤버 변수 선언 추출"""
        fields = []
        
        for node in self._walk_tree(root_node):
            if node.type == 'field_declaration':
                # 변수 타입과 이름 추출
                field_code = source_code[node.start_byte:node.end_byte].decode('utf-8')
                
                # WinForms 컨트롤인지 확인 (간단한 휴리스틱)
                if any(control_type in field_code for control_type in [
                    'Button', 'TextBox', 'Label', 'ComboBox', 'DataGridView',
                    'Panel', 'GroupBox', 'TabControl', 'MenuStrip', 'ToolStrip',
                    'ListView', 'TreeView', 'PictureBox', 'CheckBox', 'RadioButton'
                ]):
                    code_hash = hashlib.md5(field_code.encode()).hexdigest()
                    
                    fields.append(CodeChunk(
                        name='UI Controls',
                        chunk_type='designer_controls',
                        source_code=field_code,
                        start_line=node.start_point[0] + 1,
                        end_line=node.end_point[0] + 1,
                        code_hash=code_hash,
                        file_path='[Designer]'
                    ))
        
        # 모든 컨트롤 선언을 하나의 청크로 합치기
        if fields:
            combined_code = '\n'.join([f.source_code for f in fields])
            code_hash = hashlib.md5(combined_code.encode()).hexdigest()
            
            return [CodeChunk(
                name='UI Controls Declaration',
                chunk_type='designer_controls',
                source_code=combined_code,
                start_line=fields[0].start_line,
                end_line=fields[-1].end_line,
                code_hash=code_hash,
                file_path='[Designer]'
            )]
        
        return []
    
    def _extract_event_bindings(self, source_code: bytes, file_path: str) -> CodeChunk | None:
        """이벤트 핸들러 연결 정보 추출"""
        source_text = source_code.decode('utf-8')
        
        bindings = []
        for match in self.event_pattern.finditer(source_text):
            control_name = match.group(1)
            event_name = match.group(2)
            handler_name = match.group(3)
            
            bindings.append({
                'control': control_name,
                'event': event_name,
                'handler': handler_name,
                'line': match.group(0)
            })
        
        if bindings:
            # 이벤트 연결 정보를 구조화된 텍스트로 변환
            binding_text = "// Event Handler Bindings:\n"
            for binding in bindings:
                binding_text += f"// {binding['control']}.{binding['event']} -> {binding['handler']}()\n"
            
            # 실제 코드 라인도 포함
            binding_text += "\n// Actual code:\n"
            for binding in bindings:
                binding_text += f"{binding['line']}\n"
            
            code_hash = hashlib.md5(binding_text.encode()).hexdigest()
            
            return CodeChunk(
                name='Event Bindings',
                chunk_type='designer_events',
                source_code=binding_text,
                start_line=0,
                end_line=0,
                code_hash=code_hash,
                file_path='[Designer]',
                event_bindings=bindings
            )
        
        return None
    
    def _walk_tree(self, node):
        """트리 순회"""
        yield node
        for child in node.children:
            yield from self._walk_tree(child)
