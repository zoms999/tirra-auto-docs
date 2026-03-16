import os
from src.parser.models import CodeChunk

class XmlCommentInjector:
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        
    def inject_comments(self, file_path: str, chunks: list[CodeChunk], ai_results: dict):
        if not os.path.exists(file_path):
            return
            
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        # We need to inject from bottom to top to avoid altering line numbers of preceding chunks
        sorted_chunks = sorted(chunks, key=lambda c: c.start_line, reverse=True)
        
        for chunk in sorted_chunks:
            if chunk.existing_comment:
                continue # Skip if already has comment
                
            result = ai_results.get(chunk.code_hash, {})
            xml_comment = result.get('xml_comment')
            
            if xml_comment:
                # Basic indentation matching (very naive approach)
                target_line = lines[chunk.start_line - 1]
                indent = len(target_line) - len(target_line.lstrip())
                indent_str = target_line[:indent]
                
                comment_lines = xml_comment.split('\n')
                indented_comment_lines = [indent_str + line + '\n' for line in comment_lines]
                
                # Inject just before the signature
                lines.insert(chunk.start_line - 1, "".join(indented_comment_lines))
                
        if self.dry_run:
            print(f"--- Dry Run: Would inject comments into {file_path}")
            return
            
        # Create backup
        backup_path = file_path + ".bak"
        try:
            os.replace(file_path, backup_path)
        except Exception as e:
            print(f"Warning: Could not create backup for {file_path}: {e}")
            pass # Keep going even if backup fails
        
        # Write new content
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
            
        print(f"Injected comments and saved to {file_path}")
