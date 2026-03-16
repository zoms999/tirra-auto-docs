import psycopg2
import os
import json

class Cache:
    def __init__(self):
        self.db_url = os.getenv("DATABASE_URL")
        if not self.db_url:
            raise ValueError("DATABASE_URL environment variable is required for PostgreSQL caching.")
        self.conn = psycopg2.connect(self.db_url)
        self._init_db()
        
    def _init_db(self):
        try:
            with self.conn.cursor() as cursor:
                # Enable pgvector extension
                cursor.execute('CREATE EXTENSION IF NOT EXISTS vector;')
                
                # 캐시 테이블
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS chunk_cache (
                        code_hash TEXT PRIMARY KEY,
                        analysis_result TEXT,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # 코드 청크 테이블 (임베딩 포함)
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS code_chunks (
                        id SERIAL PRIMARY KEY,
                        repo_name TEXT NOT NULL,
                        file_path TEXT NOT NULL,
                        class_name TEXT,
                        method_name TEXT,
                        chunk_type TEXT NOT NULL,
                        source_code TEXT NOT NULL,
                        ai_summary TEXT,
                        embedding vector(768),
                        start_line int4 NULL,
                        end_line int4 NULL,
                        code_hash text NULL,
                        is_winforms_form bool DEFAULT false NULL,
                        is_event_handler bool DEFAULT false NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # 기존 테이블 대비 컬럼 추가
                cursor.execute('''
                    ALTER TABLE code_chunks
                    ADD COLUMN IF NOT EXISTS start_line int4,
                    ADD COLUMN IF NOT EXISTS end_line int4,
                    ADD COLUMN IF NOT EXISTS code_hash text,
                    ADD COLUMN IF NOT EXISTS is_winforms_form bool DEFAULT false,
                    ADD COLUMN IF NOT EXISTS is_event_handler bool DEFAULT false;
                ''')
                
                # 임베딩 HNSW 인덱스
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS code_chunks_embedding_idx 
                    ON code_chunks USING hnsw (embedding vector_cosine_ops);
                ''')
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            print(f"Database initialization error: {e}")
        
    def get_cached_analysis(self, code_hash: str) -> dict | None:
        try:
            with self.conn.cursor() as cursor:
                cursor.execute('SELECT analysis_result FROM chunk_cache WHERE code_hash = %s', (code_hash,))
                row = cursor.fetchone()
                
                if row:
                    try:
                        return json.loads(row[0])
                    except json.JSONDecodeError:
                        return None
                return None
        except Exception as e:
            self.conn.rollback()
            print(f"Cache read error: {e}")
            return None
            
    def set_cached_analysis(self, code_hash: str, analysis_result: dict):
        try:
            with self.conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO chunk_cache (code_hash, analysis_result)
                    VALUES (%s, %s)
                    ON CONFLICT (code_hash) DO UPDATE 
                    SET analysis_result = EXCLUDED.analysis_result,
                        updated_at = CURRENT_TIMESTAMP
                ''', (code_hash, json.dumps(analysis_result)))
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            print(f"Cache write error: {e}")

    def save_to_code_chunks(self, repo_name: str, chunk, analysis_result: dict, embedding: list[float] | None = None):
        try:
            with self.conn.cursor() as cursor:
                summary = analysis_result.get("summary", "")
                
                # Simple heuristic for class/method names
                class_name = chunk.name if chunk.chunk_type == 'class' else ""
                method_name = chunk.name if chunk.chunk_type in ['method', 'event_handler'] else ""
                
                cursor.execute('''
                    INSERT INTO code_chunks (
                        repo_name, file_path, class_name, method_name, 
                        chunk_type, source_code, ai_summary, embedding,
                        start_line, end_line, code_hash, is_winforms_form, is_event_handler
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ''', (
                    repo_name,
                    chunk.file_path,
                    class_name,
                    method_name,
                    chunk.chunk_type,
                    chunk.source_code,
                    summary,
                    embedding,
                    getattr(chunk, 'start_line', None),
                    getattr(chunk, 'end_line', None),
                    getattr(chunk, 'code_hash', None),
                    getattr(chunk, 'is_winforms_form', False),
                    getattr(chunk, 'is_event_handler', False)
                ))
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            print(f"Error saving to code_chunks: {e}")

