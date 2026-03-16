import os
import psycopg2
import re
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.getenv("DATABASE_URL"))
with conn.cursor() as cur:
    # 1. Get all forms in the repo
    cur.execute("""
        SELECT DISTINCT class_name 
        FROM code_chunks 
        WHERE repo_name = 'UB4R' AND chunk_type = 'class' AND is_winforms_form = true
        AND class_name IS NOT NULL AND class_name != '';
    """)
    forms = [row[0] for row in cur.fetchall()]
    print(f"Forms found: {len(forms)}")
    print(forms)

    # 2. Get all source code chunks to look for form instantiations
    cur.execute("""
        SELECT file_path, class_name, source_code 
        FROM code_chunks 
        WHERE repo_name = 'UB4R' AND source_code IS NOT NULL;
    """)
    chunks = cur.fetchall()

print("Analyzing linkages...")
edges = set()
for file_path, class_name, source_code in chunks:
    # Use class_name if available, else derive from file_path
    caller_form = class_name
    if not caller_form:
        caller_form = os.path.splitext(os.path.basename(file_path))[0]
    
    # We only care if caller is a known form (or we can just show all files)
    # the simplest regex: looking for instantiation of known forms
    for target_form in forms:
        if caller_form == target_form:
            continue
        
        # Check if source_code contains `new TargetForm` or similar
        # simple check:
        if f"new {target_form}" in source_code or f"{target_form} " in source_code:
            edges.add((caller_form, target_form))

for e in edges:
    print(f"{e[0]} -> {e[1]}")

conn.close()
