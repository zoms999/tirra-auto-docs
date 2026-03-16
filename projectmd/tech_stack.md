# Tirra Auto-Docs v2 기술 스택

## 핵심 기술

### 개발 언어
- **Python 3.11+**
  - 비동기 처리 지원
  - 타입 힌팅 활용
  - dataclass 기반 모델링

### AI 모델
- **gemini-2.5-flash** (문서 생성)
  - 한국어 문서 자동 생성
  - JSON 구조화 응답
  - 타입별 프롬프트 최적화
  
- **gemini-embedding-001** (임베딩)
  - 768차원 벡터 생성
  - 코사인 유사도 검색
  - RAG 기반 Q&A

### 오케스트레이션
- **LangChain** (단일 프레임워크)
  - 프롬프트 템플릿 관리
  - RAG Chain 구성
  - VectorStore 통합
  - TextSplitter 활용

### 데이터베이스
- **PostgreSQL 15+**
  - 코드 메타데이터 저장
  - AI 분석 결과 캐시
  - Git 분석 이력 관리
  - Form 관계 정보 저장

- **pgvector 확장**
  - 768차원 벡터 저장
  - ivfflat 인덱스
  - 코사인 유사도 검색
  - Top-K 검색 최적화

### Git 연동
- **GitPython**
  - HTTP/SSH 인증
  - 레포 클론/풀
  - diff 기반 변경 감지
  - 커밋 이력 추적

### C# 파싱
- **tree-sitter-c-sharp**
  - AST 기반 파싱
  - 클래스/메서드 추출
  - 네임스페이스 분석
  - partial class 병합

### 문서 생성
- **MkDocs**
  - HTML 사이트 빌드
  - Material 테마
  - 검색 기능
  - 반응형 디자인

- **Mermaid**
  - 클래스 다이어그램
  - 플로우차트
  - 화면 전환 흐름도

### API 서버
- **FastAPI**
  - REST API 엔드포인트
  - 비동기 처리
  - Pydantic 검증
  - OpenAPI 문서 자동 생성

### 스케줄링
- **APScheduler**
  - 주기적 Git 스캔
  - 증분 분석 자동화
  - Webhook 트리거

## 의존성 패키지

```txt
# Git 연동
GitPython>=3.1.40

# C# 파싱
tree-sitter>=0.21.3
tree-sitter-c-sharp>=0.21.2

# AI 모델
google-genai  # Gemini API (최신 SDK)

# 오케스트레이션
langchain>=0.1.13

# 데이터 모델
pydantic>=2.7.0

# 문서 생성
mkdocs>=1.5.3

# 데이터베이스
psycopg2-binary>=2.9.9  # PostgreSQL 드라이버
pgvector>=0.2.5         # 벡터 확장

# 환경 변수
python-dotenv>=1.0.0
```

## 데이터베이스 스키마

### code_chunks (코드 청크)
```sql
CREATE TABLE code_chunks (
  id SERIAL PRIMARY KEY,
  repo_name VARCHAR(255) NOT NULL,
  file_path TEXT NOT NULL,
  class_name VARCHAR(255),
  method_name VARCHAR(255),
  chunk_type VARCHAR(50) NOT NULL,
  source_code TEXT NOT NULL,
  start_line INTEGER NOT NULL,
  end_line INTEGER NOT NULL,
  code_hash VARCHAR(64) UNIQUE NOT NULL,
  is_winforms_form BOOLEAN DEFAULT FALSE,
  is_event_handler BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_code_chunks_hash ON code_chunks(code_hash);
CREATE INDEX idx_code_chunks_repo ON code_chunks(repo_name);
CREATE INDEX idx_code_chunks_type ON code_chunks(chunk_type);
```

### code_embeddings (임베딩)
```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE code_embeddings (
  id SERIAL PRIMARY KEY,
  chunk_id INTEGER REFERENCES code_chunks(id) ON DELETE CASCADE,
  embedding vector(768) NOT NULL,
  model VARCHAR(50) DEFAULT 'gemini-embedding-001',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 코사인 유사도 검색 인덱스
CREATE INDEX ON code_embeddings 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### analysis_cache (AI 분석 캐시)
```sql
CREATE TABLE analysis_cache (
  id SERIAL PRIMARY KEY,
  code_hash VARCHAR(64) UNIQUE NOT NULL,
  chunk_type VARCHAR(50) NOT NULL,
  analysis_result JSONB NOT NULL,
  model VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP
);

CREATE INDEX idx_analysis_cache_hash ON analysis_cache(code_hash);
CREATE INDEX idx_analysis_cache_expires ON analysis_cache(expires_at);
```

### form_relations (Form 관계)
```sql
CREATE TABLE form_relations (
  id SERIAL PRIMARY KEY,
  repo_name VARCHAR(255) NOT NULL,
  source_form VARCHAR(255) NOT NULL,
  event_name VARCHAR(255),
  target_form VARCHAR(255) NOT NULL,
  relation_type VARCHAR(50) DEFAULT 'ShowDialog',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_form_relations_source ON form_relations(source_form);
CREATE INDEX idx_form_relations_target ON form_relations(target_form);
```

### git_analysis_history (분석 이력)
```sql
CREATE TABLE git_analysis_history (
  id SERIAL PRIMARY KEY,
  repo_name VARCHAR(255) NOT NULL,
  commit_hash VARCHAR(64) NOT NULL,
  branch_name VARCHAR(255),
  files_analyzed INTEGER DEFAULT 0,
  chunks_created INTEGER DEFAULT 0,
  analysis_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  status VARCHAR(50) DEFAULT 'completed'
);

CREATE INDEX idx_git_history_repo ON git_analysis_history(repo_name);
CREATE INDEX idx_git_history_commit ON git_analysis_history(commit_hash);
```

## 환경 변수 (.env)

```bash
# Gemini API
GEMINI_API_KEY=your_api_key_here

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=tirra_docs
POSTGRES_USER=tirra_user
POSTGRES_PASSWORD=your_password_here

# Git 인증 (선택)
GIT_USERNAME=your_username
GIT_PASSWORD=your_password_or_token

# 애플리케이션 설정
OUTPUT_DIR=./docs
LOG_LEVEL=INFO
```

## 배포 환경

### Docker Compose
```yaml
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_DB: tirra_docs
      POSTGRES_USER: tirra_user
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  tirra-api:
    build: .
    environment:
      GEMINI_API_KEY: ${GEMINI_API_KEY}
      POSTGRES_HOST: postgres
    depends_on:
      - postgres
    ports:
      - "8000:8000"

volumes:
  postgres_data:
```

## 성능 최적화

### 캐싱 전략
- code_hash 기반 중복 분석 방지
- PostgreSQL 캐시 테이블 활용
- 캐시 만료 시간 설정 가능

### 배치 처리
- 10개 청크씩 배치 분석
- Rate limit 준수 (15 req/min)
- 지수 백오프 재시도

### 인덱싱
- code_hash 인덱스
- 벡터 유사도 인덱스 (ivfflat)
- 복합 인덱스 (repo_name, chunk_type)

### 증분 분석
- Git diff 기반 변경 감지
- 마지막 커밋 SHA 추적
- 변경 파일만 재분석

## 보안

### API 키 관리
- .env 파일 사용
- 환경 변수 주입
- .gitignore 등록

### 데이터베이스 보안
- 비밀번호 암호화
- SSL 연결 지원
- 최소 권한 원칙

### Git 인증
- SSH 키 기반 인증 권장
- Personal Access Token 지원
- 자격 증명 캐싱

## 모니터링

### 로깅
- Python logging 모듈
- 레벨별 로그 (DEBUG, INFO, WARNING, ERROR)
- 파일 로테이션

### 메트릭
- 분석 파일 수
- API 호출 횟수
- 캐시 히트율
- 처리 시간

## 확장성

### 수평 확장
- FastAPI 멀티 워커
- PostgreSQL 읽기 복제본
- 로드 밸런서

### 수직 확장
- PostgreSQL 메모리 튜닝
- pgvector 인덱스 최적화
- 배치 크기 조정
