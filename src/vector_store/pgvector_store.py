"""
pgvector_store.py
-----------------
PostgreSQL + pgvector 기반 시맨틱 검색 엔진.

주요 기능:
- 코사인 유사도 벡터 검색 (HNSW 인덱스)
- 필터 지원 (repo_name, chunk_type, class_name)
- 검색 결과 포매팅
"""

import os
import json
import psycopg2
import psycopg2.extras
from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:
    """시맨틱 검색 결과 단위"""
    chunk_id: int
    repo_name: str
    file_path: str
    class_name: Optional[str]
    method_name: Optional[str]
    chunk_type: str
    source_code: str
    ai_summary: Optional[str]
    similarity: float          # 코사인 유사도 (0 ~ 1, 높을수록 유사)

    def to_dict(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "repo_name": self.repo_name,
            "file_path": self.file_path,
            "class_name": self.class_name,
            "method_name": self.method_name,
            "chunk_type": self.chunk_type,
            "source_code": self.source_code,
            "ai_summary": self.ai_summary,
            "similarity": round(self.similarity, 4),
        }


class PgVectorStore:
    """
    PostgreSQL + pgvector 벡터 저장소 및 검색 엔진.

    사용 예:
        store = PgVectorStore()
        results = store.search(query_embedding, top_k=5)
    """

    def __init__(self, db_url: Optional[str] = None):
        self.db_url = db_url or os.getenv("DATABASE_URL")
        if not self.db_url:
            raise ValueError("DATABASE_URL 환경 변수 또는 db_url 인수가 필요합니다.")
        self.conn = psycopg2.connect(self.db_url)
        self._ensure_schema()

    # ------------------------------------------------------------------
    # 스키마 보장
    # ------------------------------------------------------------------

    def _ensure_schema(self):
        """필요한 확장 및 인덱스가 없으면 생성"""
        with self.conn.cursor() as cur:
            # pgvector 확장
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")

            # code_chunks 테이블 생성
            cur.execute("""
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
                );
            """)

            # 기존 테이블인 경우 대비 컬럼 추가
            cur.execute("""
                ALTER TABLE code_chunks
                ADD COLUMN IF NOT EXISTS embedding vector(768),
                ADD COLUMN IF NOT EXISTS start_line int4,
                ADD COLUMN IF NOT EXISTS end_line int4,
                ADD COLUMN IF NOT EXISTS code_hash text,
                ADD COLUMN IF NOT EXISTS is_winforms_form bool DEFAULT false,
                ADD COLUMN IF NOT EXISTS is_event_handler bool DEFAULT false;
            """)

            # HNSW 인덱스 (없으면 생성)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS code_chunks_embedding_hnsw_idx
                ON code_chunks
                USING hnsw (embedding vector_cosine_ops)
                WITH (m = 16, ef_construction = 64);
            """)
        self.conn.commit()

    # ------------------------------------------------------------------
    # 검색
    # ------------------------------------------------------------------

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        repo_name: Optional[str] = None,
        chunk_type: Optional[str] = None,
        class_name: Optional[str] = None,
        similarity_threshold: float = 0.0,
    ) -> list[SearchResult]:
        """
        쿼리 임베딩과 가장 유사한 코드 청크를 반환합니다.

        Args:
            query_embedding: 검색 쿼리의 임베딩 벡터 (768차원)
            top_k: 반환할 최대 결과 수
            repo_name: 특정 저장소로 필터
            chunk_type: 'class' | 'method' | 'event_handler' 필터
            class_name: 특정 클래스명 필터
            similarity_threshold: 이 값 미만의 유사도 결과 제거 (0.0 = 전체)

        Returns:
            SearchResult 리스트 (유사도 내림차순)
        """
        vector_str = "[" + ",".join(str(v) for v in query_embedding) + "]"

        # 동적 WHERE 절
        where_clauses = ["embedding IS NOT NULL"]
        params = []

        if repo_name:
            where_clauses.append("repo_name = %s")
            params.append(repo_name)
        if chunk_type:
            where_clauses.append("chunk_type = %s")
            params.append(chunk_type)
        if class_name:
            where_clauses.append("class_name ILIKE %s")
            params.append(f"%{class_name}%")

        where_sql = " AND ".join(where_clauses)

        sql = f"""
            SELECT
                id,
                repo_name,
                file_path,
                class_name,
                method_name,
                chunk_type,
                source_code,
                ai_summary,
                1 - (embedding <=> %s::vector) AS similarity
            FROM code_chunks
            WHERE {where_sql}
            ORDER BY embedding <=> %s::vector
            LIMIT %s;
        """
        # vector 파라미터가 두 번 사용됨 (SELECT + ORDER BY)
        params_final = [vector_str] + params + [vector_str, top_k]

        try:
            with self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                cur.execute(sql, params_final)
                rows = cur.fetchall()

            results = []
            for row in rows:
                sim = float(row["similarity"])
                if sim < similarity_threshold:
                    continue
                results.append(SearchResult(
                    chunk_id=row["id"],
                    repo_name=row["repo_name"],
                    file_path=row["file_path"],
                    class_name=row["class_name"],
                    method_name=row["method_name"],
                    chunk_type=row["chunk_type"],
                    source_code=row["source_code"],
                    ai_summary=row["ai_summary"],
                    similarity=sim,
                ))
            return results

        except Exception as e:
            self.conn.rollback()
            print(f"[PgVectorStore] 검색 오류: {e}")
            return []

    # ------------------------------------------------------------------
    # 저장
    # ------------------------------------------------------------------

    def upsert_chunk(
        self,
        repo_name: str,
        file_path: str,
        class_name: Optional[str],
        method_name: Optional[str],
        chunk_type: str,
        source_code: str,
        ai_summary: Optional[str],
        embedding: list[float],
        start_line: Optional[int] = None,
        end_line: Optional[int] = None,
        code_hash: Optional[str] = None,
        is_winforms_form: bool = False,
        is_event_handler: bool = False,
    ) -> Optional[int]:
        """
        코드 청크와 임베딩을 저장하거나 업데이트합니다.
        file_path + method_name + chunk_type 조합으로 중복 체크합니다.

        Returns:
            저장된 행의 id
        """
        vector_str = "[" + ",".join(str(v) for v in embedding) + "]"
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO code_chunks
                        (repo_name, file_path, class_name, method_name,
                         chunk_type, source_code, ai_summary, embedding,
                         start_line, end_line, code_hash, is_winforms_form, is_event_handler)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s::vector, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                    RETURNING id;
                """, (
                    repo_name, file_path, class_name, method_name,
                    chunk_type, source_code, ai_summary, vector_str,
                    start_line, end_line, code_hash, is_winforms_form, is_event_handler
                ))
                row = cur.fetchone()
            self.conn.commit()
            return row[0] if row else None
        except Exception as e:
            self.conn.rollback()
            print(f"[PgVectorStore] upsert 오류: {e}")
            return None

    # ------------------------------------------------------------------
    # 통계
    # ------------------------------------------------------------------

    def get_stats(self) -> dict:
        """저장된 데이터 통계 반환"""
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        COUNT(*) AS total_chunks,
                        COUNT(embedding) AS embedded_chunks,
                        COUNT(DISTINCT repo_name) AS repos,
                        COUNT(DISTINCT file_path) AS files
                    FROM code_chunks;
                """)
                row = cur.fetchone()
                return {
                    "total_chunks": row[0],
                    "embedded_chunks": row[1],
                    "repos": row[2],
                    "files": row[3],
                }
        except Exception as e:
            self.conn.rollback()
            print(f"[PgVectorStore] 통계 조회 오류: {e}")
            return {}

    def close(self):
        if self.conn and not self.conn.closed:
            self.conn.close()

    def __del__(self):
        self.close()
