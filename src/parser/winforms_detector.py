from src.parser.models import CodeChunk
import re

class WinFormsDetector:
    def __init__(self):
        self.event_pattern = re.compile(r'\(object\s+\w+,\s*EventArgs\s+\w+\)')
        self.show_dialog_pattern = re.compile(r'([A-Za-z0-9_]+)\.ShowDialog\(\)')
        self.show_pattern = re.compile(r'([A-Za-z0-9_]+)\.Show\(\)')

    def enhance_chunks(self, chunks: list[CodeChunk]) -> list[CodeChunk]:
        """
        Adds WinForms specific flags and extracts called forms
        Designer.cs의 이벤트 바인딩 정보를 활용하여 이벤트 핸들러 매칭
        """
        enhanced_chunks = []
        
        # Designer에서 추출한 이벤트 바인딩 정보 수집
        event_bindings_map = {}
        for chunk in chunks:
            if chunk.chunk_type == 'designer_events' and chunk.event_bindings:
                for binding in chunk.event_bindings:
                    handler_name = binding['handler']
                    event_bindings_map[handler_name] = {
                        'control': binding['control'],
                        'event': binding['event']
                    }
        
        for chunk in chunks:
            enhanced_chunk = chunk
            
            if chunk.chunk_type == 'class':
                # Basic heuristic for Form class (usually inherits from Form)
                if ' : Form' in chunk.source_code or ' : System.Windows.Forms.Form' in chunk.source_code:
                    enhanced_chunk.is_winforms_form = True
            
            elif chunk.chunk_type == 'method':
                # 1. Designer 이벤트 바인딩 정보로 먼저 확인
                if chunk.name in event_bindings_map:
                    enhanced_chunk.is_event_handler = True
                    enhanced_chunk.chunk_type = 'event_handler'
                    print(f"  -> Matched event handler via Designer: {chunk.name} "
                          f"({event_bindings_map[chunk.name]['control']}.{event_bindings_map[chunk.name]['event']})")
                
                # 2. 시그니처로도 확인 (Designer 정보가 없는 경우 대비)
                elif self.event_pattern.search(chunk.source_code):
                    enhanced_chunk.is_event_handler = True
                    enhanced_chunk.chunk_type = 'event_handler'
                    print(f"  -> Detected event handler via signature: {chunk.name}")
                
                # Detect Form calls
                called_forms = []
                for match in self.show_dialog_pattern.finditer(chunk.source_code):
                    called_forms.append(match.group(1))
                for match in self.show_pattern.finditer(chunk.source_code):
                    called_forms.append(match.group(1))
                    
                # De-duplicate
                enhanced_chunk.called_forms = list(set(called_forms))
                
            enhanced_chunks.append(enhanced_chunk)
            
        return enhanced_chunks
