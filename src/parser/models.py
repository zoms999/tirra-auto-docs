from dataclasses import dataclass
from typing import List, Optional

@dataclass
class CodeChunk:
    name: str # Class name, Method name, etc
    chunk_type: str # 'class', 'method', 'event_handler', 'designer_init', 'designer_controls', 'designer_events'
    source_code: str
    start_line: int
    end_line: int
    is_winforms_form: bool = False
    is_event_handler: bool = False
    called_forms: List[str] = None
    existing_comment: Optional[str] = None
    code_hash: str = ""
    file_path: str = ""
    event_bindings: List[dict] = None  # Designer.cs의 이벤트 연결 정보
    parse_time_ms: float = 0.0  # 파싱 소요 시간 (밀리초)
    
    def __post_init__(self):
        if self.called_forms is None:
            self.called_forms = []
        if self.event_bindings is None:
            self.event_bindings = []
