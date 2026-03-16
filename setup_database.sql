-- Tirra Auto-Docs Database Setup
-- Phase 2: Semantic Search 지원 (pgvector)

-- ============================================================
-- 0. pgvector 확장 활성화 (반드시 먼저 실행)
-- ============================================================
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- 1. 분석 캐시 테이블
-- ============================================================
CREATE TABLE IF NOT EXISTS chunk_cache (
    code_hash TEXT PRIMARY KEY,
    analysis_result TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_chunk_cache_updated ON chunk_cache(updated_at);

-- ============================================================
-- 2. 코드 청크 테이블 (임베딩 포함)
-- ============================================================
CREATE TABLE IF NOT EXISTS code_chunks (
    id           SERIAL PRIMARY KEY,
    repo_name    TEXT NOT NULL,
    file_path    TEXT NOT NULL,
    class_name   TEXT,
    method_name  TEXT,
    chunk_type   TEXT NOT NULL,        -- 'class' | 'method' | 'event_handler'
    source_code  TEXT NOT NULL,
    start_line   INTEGER,
    end_line     INTEGER,
    code_hash    TEXT,
    is_winforms_form BOOLEAN DEFAULT FALSE,
    is_event_handler BOOLEAN DEFAULT FALSE,
    ai_summary   TEXT,
    embedding    vector(768),           -- gemini-embedding-001 (768차원)
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 기본 인덱스
CREATE INDEX IF NOT EXISTS idx_code_chunks_repo ON code_chunks(repo_name);
CREATE INDEX IF NOT EXISTS idx_code_chunks_file ON code_chunks(file_path);
CREATE INDEX IF NOT EXISTS idx_code_chunks_type ON code_chunks(chunk_type);

-- HNSW 벡터 인덱스 (코사인 유사도 검색용)
CREATE INDEX IF NOT EXISTS code_chunks_embedding_hnsw_idx
  ON code_chunks
  USING hnsw (embedding vector_cosine_ops)
  WITH (m = 16, ef_construction = 64);

-- ============================================================
-- 3. 기존 테이블에 embedding 컬럼 추가 (이미 생성된 경우)
-- ============================================================
ALTER TABLE code_chunks ADD COLUMN IF NOT EXISTS embedding vector(768);
