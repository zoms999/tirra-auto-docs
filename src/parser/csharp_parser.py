import tree_sitter_c_sharp
from tree_sitter import Language, Parser
from src.parser.models import CodeChunk
import hashlib

class CSharpParser:
    def __init__(self):
        self.language = Language(tree_sitter_c_sharp.language(), "c_sharp")
        self.parser = Parser()
        self.parser.set_language(self.language)

    def parse_file(self, file_path: str, source_code: bytes) -> list[CodeChunk]:
        tree = self.parser.parse(source_code)
        root_node = tree.root_node
        
        chunks = []
        source_lines = source_code.decode('utf-8').split('\n')
        
        # Simple extraction of classes and methods
        for node in self._walk_tree(root_node):
            if node.type == 'class_declaration':
                name_node = node.child_by_field_name('name')
                if name_node:
                    class_name = source_code[name_node.start_byte:name_node.end_byte].decode('utf-8')
                    chunk_code = source_code[node.start_byte:node.end_byte].decode('utf-8')
                    code_hash = hashlib.md5(chunk_code.encode()).hexdigest()
                    
                    chunks.append(CodeChunk(
                        name=class_name,
                        chunk_type='class',
                        source_code=chunk_code,
                        start_line=node.start_point[0] + 1,
                        end_line=node.end_point[0] + 1,
                        code_hash=code_hash,
                        file_path=file_path
                    ))
            
            elif node.type in ['method_declaration', 'constructor_declaration']:
                name_node = node.child_by_field_name('name')
                if name_node:
                    method_name = source_code[name_node.start_byte:name_node.end_byte].decode('utf-8')
                    chunk_code = source_code[node.start_byte:node.end_byte].decode('utf-8')
                    code_hash = hashlib.md5(chunk_code.encode()).hexdigest()
                    
                    # check for existing XML comments visually preceding the node
                    existing_comment = None
                    if node.start_point[0] > 0:
                        prev_line = source_lines[node.start_point[0]-1].strip()
                        if prev_line.startswith('///'):
                            existing_comment = prev_line
                    
                    chunks.append(CodeChunk(
                        name=method_name,
                        chunk_type='method',
                        source_code=chunk_code,
                        start_line=node.start_point[0] + 1,
                        end_line=node.end_point[0] + 1,
                        existing_comment=existing_comment,
                        code_hash=code_hash,
                        file_path=file_path
                    ))
                    
        return chunks

    def _walk_tree(self, node):
        yield node
        for child in node.children:
            yield from self._walk_tree(child)
