import os
from src.parser.models import CodeChunk

class MermaidGenerator:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
    def generate_flowchart(self, chunks: list[CodeChunk], ai_results: dict, output_filename: str = "flowchart.md"):
        md_content = "```mermaid\nflowchart TD\n\n"
        
        edges = set()
        
        for chunk in chunks:
            if chunk.called_forms:
                # Find the form this chunk belongs to by heuristic (assuming the source file contains the class)
                # In a robust system, the chunk would have a explicit parent_class reference
                result = ai_results.get(chunk.code_hash, {})
                trigger = result.get('trigger', '흐름')
                
                # We need a proper way to know which form calls this, for now use 'UnknownForm' if parent is missing
                # A more thorough AST parsing would map methods to classes.
                parent_form = "UnknownForm"
                if "Form" in chunk.file_path:
                    parent_form = os.path.basename(chunk.file_path).replace('.cs', '')
                    
                for called_form in chunk.called_forms:
                    edge = f"    {parent_form} -->|\"{trigger}\"| {called_form}"
                    edges.add(edge)
                    
        for edge in edges:
            md_content += edge + "\n"
            
        md_content += "```\n"
        
        file_path = os.path.join(self.output_dir, output_filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
            
        return file_path
