# 임베딩 처리 현황 분석 보고서

## 1. 현재 구현 상태 요약

### 1.1 임베딩 처리 여부

**현재 상태: ❌ 미구현**

프로젝트는 코드 청크 분석 및 PostgreSQL 저장까지는 구현되어 있으나, **임베딩 벡터 생성 및 저장 기능은 구현되지 않음**

### 1.2 구현된 기능

- ✅ Git 저장소 연동 (`src/ingestion/git_client.py`)
- ✅ C# AST 파싱 (`src/parser/csharp_parser.py`)
- ✅ WinForms 특화 분석 (`src/parser/winforms_detector.py`)
- ✅ Gemini AI 코드 분석 (`src/ai_engine/gemini_client.py`)
- ✅ PostgreSQL 캐시 및 메타데이터 저장 (`src/ai_engine/cache.py`)
- ✅ Markdown/Mermaid 문서 생성 (`src/generator/`)

### 1.3 미구현 기능

- ❌ 임베딩 벡터 생성 모듈 (`src/ai_engine/embedding.py` - 파일 없음)
- ❌ pgvector 확장 활용 (테이블에 embedding 컬럼 없음)
- ❌ 시맨틱 검색 API (`src/api/server.py` - 파일 없음)
- ❌ VSCode 플러그인 연동 인터페이스

---

## 2. 데이터베이스 스키마 비교

### 2.1 현재 구현된 스키마 (cache.py)

```python
# src/ai_engine/cache.py - _init_db()
CREATE TABLE IF NOT EXISTS chunk_cache (
    code_hash TEXT PRIMARY KEY,
    analysis_result TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

# save_to_code_chunks() 메서드에서 사용하는 테이블
INSERT INTO code_chunks (
    repo_name, file_path, class_name, method_name,
    chunk_type, source_code, ai_summary
)
```

**특징:**

- 기본적인 메타데이터만 저장
- `embedding` 컬럼 없음
- pgvector 확장 미사용
- 단순 캐싱 용도로만 활용

### 2.2 설계 문서의 목표 스키마 (tirra_mvpv2.md)

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE code_chunks (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100),
    file_path VARCHAR(255),
    class_name VARCHAR(100),
    method_name VARCHAR(100),
    chunk_type VARCHAR(50),
    source_code TEXT,
    ai_summary TEXT,
    embedding vector(768),  -- ⭐ 임베딩 벡터 컬럼
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- HNSW 인덱스로 빠른 벡터 검색 지원
CREATE INDEX ON code_chunks USING hnsw (embedding vector_cosine_ops);
```

**특징:**

- `embedding vector(768)` 컬럼 추가
- HNSW 인덱스로 고속 시맨틱 검색 지원
- 자연어 질의 → 벡터 검색 가능

---

## 3. 임베딩 미구현으로 인한 제약사항

### 3.1 불가능한 기능

| 기능                 | 현재 상태      | 임베딩 구현 시                           |
| -------------------- | -------------- | ---------------------------------------- |
| 자연어 코드 검색     | ❌ 불가능      | ✅ "로그인 처리하는 폼 찾아줘" 검색 가능 |
| 유사 코드 탐색       | ❌ 불가능      | ✅ 비슷한 패턴의 코드 자동 발견          |
| VSCode 플러그인 연동 | ❌ 불가능      | ✅ IDE에서 실시간 코드 참조              |
| RAG 기반 질의응답    | ❌ 불가능      | ✅ "이 에러는 어디서 처리?" 질문 가능    |
| 중복 코드 감지       | ⚠️ 해시 기반만 | ✅ 의미적 유사도 기반 감지               |

### 3.2 현재 가능한 기능

- 코드 해시 기반 캐싱 (동일 코드 재분석 방지)
- 파일 경로/클래스명 기반 단순 검색
- Markdown 문서 생성
- AI 요약 텍스트 저장

---

## 4. 임베딩 구현 시 아키텍처 변화

### 4.1 현재 파이프라인

```
Git Clone → AST 파싱 → Gemini 분석 → PostgreSQL 저장 → Markdown 생성
                                          ↓
                                    (텍스트만 저장)
```

### 4.2 임베딩 구현 후 파이프라인

```
Git Clone → AST 파싱 → Gemini 분석 → Embedding 생성 → PostgreSQL 저장
                                          ↓                ↓
                                    (텍스트 + 벡터)    (pgvector)
                                                          ↓
                                                    시맨틱 검색 API
                                                          ↓
                                                    VSCode 플러그인
```

---

## 5. 임베딩 구현을 위한 필요 작업

### 5.1 신규 모듈 개발

#### `src/ai_engine/embedding.py` (미구현)

```python
from google.generativeai import embed_content

class EmbeddingGenerator:
    def __init__(self, model_name="models/text-embedding-004"):
        self.model_name = model_name

    def generate_embedding(self, text: str) -> list[float]:
        """텍스트를 768차원 벡터로 변환"""
        result = embed_content(
            model=self.model_name,
            content=text,
            task_type="retrieval_document"
        )
        return result['embedding']

    def generate_query_embedding(self, query: str) -> list[float]:
        """검색 쿼리를 벡터로 변환"""
        result = embed_content(
            model=self.model_name,
            content=query,
            task_type="retrieval_query"
        )
        return result['embedding']
```

#### `src/storage/vector_store.py` (미구현)

```python
import psycopg2
from pgvector.psycopg2 import register_vector

class VectorStore:
    def __init__(self, db_url: str):
        self.conn = psycopg2.connect(db_url)
        register_vector(self.conn)
        self._init_schema()

    def _init_schema(self):
        with self.conn.cursor() as cursor:
            cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cursor.execute("""
                ALTER TABLE code_chunks
                ADD COLUMN IF NOT EXISTS embedding vector(768)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS code_chunks_embedding_idx
                ON code_chunks USING hnsw (embedding vector_cosine_ops)
            """)
        self.conn.commit()

    def save_with_embedding(self, chunk_data: dict, embedding: list[float]):
        """코드 청크와 임베딩을 함께 저장"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO code_chunks
                (repo_name, file_path, class_name, method_name,
                 chunk_type, source_code, ai_summary, embedding)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (*chunk_data.values(), embedding))
        self.conn.commit()

    def semantic_search(self, query_embedding: list[float], limit: int = 5):
        """벡터 유사도 기반 검색"""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT file_path, class_name, method_name, ai_summary,
                       1 - (embedding <=> %s) as similarity
                FROM code_chunks
                ORDER BY embedding <=> %s
                LIMIT %s
            """, (query_embedding, query_embedding, limit))
            return cursor.fetchall()
```

#### `src/api/server.py` (미구현)

```python
from fastapi import FastAPI
from src.ai_engine.embedding import EmbeddingGenerator
from src.storage.vector_store import VectorStore

app = FastAPI()
embedding_gen = EmbeddingGenerator()
vector_store = VectorStore(os.getenv("DATABASE_URL"))

@app.post("/search")
def semantic_search(query: str):
    """자연어 질의로 코드 검색"""
    query_vec = embedding_gen.generate_query_embedding(query)
    results = vector_store.semantic_search(query_vec, limit=5)
    return {"results": results}
```

### 5.2 기존 코드 수정

#### `src/ai_engine/cache.py` 수정

```python
# save_to_code_chunks() 메서드에 임베딩 파라미터 추가
def save_to_code_chunks(self, repo_name: str, chunk,
                        analysis_result: dict, embedding: list[float]):
    with self.conn.cursor() as cursor:
        cursor.execute('''
            INSERT INTO code_chunks (
                repo_name, file_path, class_name, method_name,
                chunk_type, source_code, ai_summary, embedding
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ''', (..., embedding))  # 임베딩 추가
```

#### `main.py` 파이프라인 수정

```python
from src.ai_engine.embedding import EmbeddingGenerator
from src.storage.vector_store import VectorStore

# 초기화
embedding_gen = EmbeddingGenerator()
vector_store = VectorStore(os.getenv("DATABASE_URL"))

# AI 분석 후 임베딩 생성
for chunk in all_chunks:
    result = gemini_client.analyze_chunk(chunk)

    # 임베딩 생성 (소스코드 + AI 요약 결합)
    text_to_embed = f"{chunk.source_code}\n\n{result['summary']}"
    embedding = embedding_gen.generate_embedding(text_to_embed)

    # 벡터와 함께 저장
    vector_store.save_with_embedding(chunk_data, embedding)
```

---

## 6. 성능 및 비용 비교

### 6.1 API 호출 비용

| 항목            | 현재 (임베딩 없음) | 임베딩 구현 시    |
| --------------- | ------------------ | ----------------- |
| Gemini 분석 API | 청크당 1회         | 청크당 1회 (동일) |
| Embedding API   | 0회                | 청크당 1회 (추가) |
| 총 API 호출     | N회                | 2N회              |

**비용 예시 (1000개 청크 기준):**

- Gemini 분석: $0.50 (가정)
- Embedding 생성: $0.10 (가정)
- **총 비용 증가: 약 20%**

### 6.2 검색 성능

| 검색 방식             | 현재                      | 임베딩 구현 시     |
| --------------------- | ------------------------- | ------------------ |
| 키워드 검색           | LIKE 쿼리 (느림)          | HNSW 인덱스 (빠름) |
| 검색 정확도           | 낮음 (정확한 키워드 필요) | 높음 (의미 기반)   |
| 검색 속도 (10만 청크) | ~500ms                    | ~50ms              |
| 자연어 질의           | 불가능                    | 가능               |

### 6.3 저장 공간

| 항목               | 현재            | 임베딩 구현 시       |
| ------------------ | --------------- | -------------------- |
| 청크당 데이터 크기 | ~5KB (텍스트만) | ~8KB (텍스트 + 벡터) |
| 10만 청크 기준     | ~500MB          | ~800MB               |
| **증가율**         | -               | **+60%**             |

---

## 7. 실제 사용 시나리오 비교

### 7.1 시나리오: "로그인 처리하는 코드 찾기"

#### 현재 방식 (임베딩 없음)

```sql
SELECT * FROM code_chunks
WHERE ai_summary LIKE '%로그인%'
   OR source_code LIKE '%Login%';
```

**문제점:**

- "인증", "사용자 확인" 등 유사 표현 검색 불가
- 오타나 다른 언어 표현 처리 불가
- 검색 결과 정확도 낮음

#### 임베딩 구현 시

```python
# 자연어 질의
query = "로그인 처리하는 코드 찾아줘"
query_vec = embedding_gen.generate_query_embedding(query)
results = vector_store.semantic_search(query_vec)
```

**장점:**

- "인증", "로그인", "사용자 확인" 모두 검색됨
- 의미적으로 유사한 코드 자동 발견
- 검색 결과 유사도 점수 제공

### 7.2 시나리오: VSCode에서 실시간 코드 참조

#### 현재 방식

- 불가능 (API 서버 없음)
- 개발자가 수동으로 Markdown 문서 검색

#### 임베딩 구현 시

1. 개발자가 VSCode에서 "이 폼에서 데이터 저장 로직 어디?" 질문
2. 플러그인이 API 서버로 질의 전송
3. 서버가 벡터 검색으로 관련 코드 찾기
4. VSCode가 해당 파일의 정확한 라인으로 이동

---

## 8. 권장 사항

### 8.1 단계별 구현 로드맵

#### Phase 1: 기본 임베딩 (1주)

- [ ] `src/ai_engine/embedding.py` 구현
- [ ] `src/storage/vector_store.py` 구현
- [ ] PostgreSQL에 pgvector 확장 설치
- [ ] `code_chunks` 테이블에 embedding 컬럼 추가
- [ ] `main.py` 파이프라인에 임베딩 생성 추가

#### Phase 2: 검색 API (1주)

- [ ] `src/api/server.py` FastAPI 서버 구현
- [ ] 시맨틱 검색 엔드포인트 개발
- [ ] 검색 결과 랭킹 알고리즘 구현

#### Phase 3: VSCode 플러그인 (2주)

- [ ] VSCode Extension 프로젝트 생성
- [ ] API 서버 연동
- [ ] 검색 UI 구현
- [ ] 코드 네비게이션 기능 구현

### 8.2 즉시 적용 가능한 개선

현재 코드에 최소한의 수정으로 임베딩 기능을 추가하려면:

1. **requirements.txt에 추가**

   ```
   sentence-transformers>=2.2.0  # 로컬 임베딩 모델 (Gemini 대안)
   ```

2. **간단한 임베딩 생성 추가**

   ```python
   from sentence_transformers import SentenceTransformer

   model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
   embedding = model.encode(chunk.source_code)
   ```

3. **PostgreSQL 스키마 업데이트**
   ```sql
   ALTER TABLE code_chunks ADD COLUMN embedding vector(384);
   ```

---

## 9. 결론

### 9.1 현재 상태

프로젝트는 **코드 분석 및 문서화 기능은 완성**되었으나, **임베딩 기반 시맨틱 검색 기능은 미구현** 상태입니다.

### 9.2 임베딩 구현의 가치

- ✅ 자연어 기반 코드 검색 가능
- ✅ VSCode 플러그인 연동 가능
- ✅ RAG 기반 질의응답 시스템 구축 가능
- ✅ 유사 코드 자동 탐색 가능

### 9.3 구현 비용

- 개발 기간: 약 2-3주
- API 비용 증가: 약 20%
- 저장 공간 증가: 약 60%

### 9.4 최종 권장

**임베딩 기능 구현을 강력히 권장합니다.**

현재 시스템은 "문서 생성 도구"에 가깝지만, 임베딩을 추가하면 **"AI 기반 코드 탐색 플랫폼"**으로 진화할 수 있습니다. 특히 레거시 WinForms 코드베이스의 이해도를 높이는 데 임베딩 기반 검색은 필수적입니다.

---

**작성일:** 2026-03-08  
**버전:** 1.0  
**작성자:** Kiro AI Assistant
