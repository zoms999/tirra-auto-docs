import sys
import traceback
from dotenv import load_dotenv
import os

load_dotenv()

from src.vector_store.pgvector_store import PgVectorStore

def main():
    try:
        store = PgVectorStore()
        with store.conn.cursor() as cur:
            query = """
                SELECT 
                    id,
                    COALESCE(class_name, method_name, 'Unknown') as name,
                    repo_name as repo,
                    CASE 
                        WHEN chunk_type = 'class' THEN 'Class'
                        WHEN chunk_type = 'method' THEN 'Method'
                        WHEN chunk_type = 'event_handler' THEN 'Event'
                        ELSE 'Other'
                    END as type,
                    COALESCE(ai_summary, 'No summary available') as summary,
                    LENGTH(source_code) as lines,
                    CASE WHEN chunk_type = 'event_handler' THEN 1 ELSE 0 END as events,
                    created_at as "updatedAt"
                FROM code_chunks
                WHERE 1=1
                ORDER BY created_at DESC LIMIT 100
            """
            cur.execute(query)
            print("Rows:", cur.fetchall())
    except Exception as e:
        print("Error details:")
        traceback.print_exc()

if __name__ == "__main__":
    main()
