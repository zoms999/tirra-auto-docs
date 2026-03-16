import os
from src.parser.models import CodeChunk

class MarkdownGenerator:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
    def generate_form_md(self, form_name: str, chunks: list[CodeChunk], ai_results: dict) -> str:
        md_content = f"# {form_name}\n\n"
        
        # Aggregate AI Summaries
        for chunk in chunks:
            if chunk.chunk_type == 'class' and chunk.name == form_name:
                md_content += f"## `{form_name}` (class)\n\n"
                summary = ai_results.get(chunk.code_hash, {}).get('summary', 'WinForms 화면')
                md_content += f"{summary}\n\n"
                md_content += "---\n\n"

        # Methods and Event Handlers
        methods_and_handlers = [c for c in chunks if c.chunk_type in ['method', 'event_handler']]
        for mh in methods_and_handlers:
            chunk_label = "method" if mh.chunk_type == 'method' else "method"  # Actually both look like method in Tirra v1, but we can do (method) for both
            md_content += f"## `{mh.name}` (method)\n\n"
            result = ai_results.get(mh.code_hash, {})
            summary = result.get('summary', '')
            md_content += f"{summary}\n\n"
            md_content += "---\n\n"
            
        # Write to file
        file_path = os.path.join(self.output_dir, f"{form_name}.md")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
            
        return file_path
