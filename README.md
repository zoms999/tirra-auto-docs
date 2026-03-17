# WinForms C# 소스 자동 문서화 AI

## Phase 1 MVP · 3주 완성 개발 플랜

Python + Gemini API + tree-sitter-c-sharp 기반으로
**사내 Git 저장소의 WinForms C# 코드를 자동 분석하여 Markdown 문서, HTML 문서 사이트, XML 주석까지 생성하는 AI 문서화 시스템**

---

# 1. 프로젝트 개요

본 프로젝트는 **WinForms 기반 C# 코드베이스를 자동으로 분석하고 문서화하는 AI 도구**를 구축하는 것을 목표로 한다.

AI 기반 코드 분석을 통해 다음을 자동 생성한다.

- 클래스 및 메서드 문서
- WinForms 이벤트 핸들러 설명
- Form 화면 흐름 다이어그램
- XML 주석
- Markdown 문서
- HTML 문서 사이트

이를 통해 **신규 개발자 온보딩, 코드 이해도 향상, 유지보수 효율 향상**을 달성할 수 있다.

---

# 2. 전체 아키텍처 (v2 - 현재 구현)

```
┌─────────────────────────────────────────────────────────┐
│  1. Git Ingestion (구현 완료)                              │
│     └─ GitClient → .cs 파일 수집 (Designer.cs 제외)        │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  2. C# Parser (구현 완료)                                  │
│     ├─ CSharpParser → AST 파싱 (tree-sitter)             │
│     └─ WinFormsDetector → Form/이벤트 감지                │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  3. 이중 처리 (Dual Processing) - 구현 완료                 │
│     ├─ GeminiClient → 한국어 문서 생성                      │
│     │   └─ gemini-2.5-flash                             │
│     └─ EmbeddingClient → 벡터 생성 (신규)                  │
│         └─ gemini-embedding-001 (768차원)                │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  4. PostgreSQL + pgvector (구현 완료)                      │
│     ├─ code_chunks (메타데이터)                           │
│     ├─ code_embeddings (벡터)                            │
│     ├─ analysis_cache (AI 캐시)                          │
│     └─ form_relations (화면 관계)                         │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  5. 출력 (구현 완료)                                        │
│     ├─ Markdown 문서 (MkDocs 호환)                        │
│     ├─ Mermaid 다이어그램                                 │
│     ├─ XML 주석 삽입                                      │
│     └─ RAG Q&A API (FastAPI) ✅                          │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  6. Web Dashboard (Phase 2 완료) ✅                       │
│     ├─ Next.js 14 프론트엔드                              │
│     ├─ 저장소 관리 (/repos)                               │
│     ├─ 문서 검색 (/docs)                                  │
│     ├─ RAG 채팅 (/chat)                                  │
│     ├─ 전체 분석 (/analysis)                              │
│     └─ 흐름 다이어그램 (/flow)                             │
└─────────────────────────────────────────────────────────┘
```

## 핵심 특징

### ✅ 구현 완료

- Git 연동 (HTTP/SSH)
- C# AST 파싱 (tree-sitter)
- WinForms 특화 분석
- AI 문서 생성 (한국어)
- 임베딩 생성 (768차원)
- PostgreSQL 저장
- Markdown/Mermaid 출력
- XML 주석 삽입
- **RAG Q&A API (FastAPI)** ✅
- **Vector 검색 (pgvector)** ✅
- **사내 웹 대시보드 (Next.js + FastAPI)** ✅

### 🚀 Phase 2 완료 (2026년 3월)

- RAG 기반 자연어 질의응답 시스템
- pgvector 코사인 유사도 검색
- Next.js 14 기반 웹 대시보드
- 실시간 분석 로그 스트리밍 (SSE)
- 저장소 관리 및 파일 분석

---

# 3. 개발 일정 (3주)

## Week 1 — 기반 시스템 구축

### Day 1–2 · 환경 세팅

- 프로젝트 구조 생성
- `.cursorrules` 작성
- Python 개발 환경 구성
- 의존성 패키지 설치

주요 패키지

- GitPython
- tree-sitter
- tree-sitter-c-sharp
- google-generativeai
- LangChain
- MkDocs

---

### Day 3–4 · Git 연동

Git 저장소에서 WinForms 프로젝트 소스를 자동 수집하는 기능 구현

구현 모듈

```
src/ingestion/git_ingestion.py
```

주요 기능

- 사내 Git 서버 HTTP / SSH 인증
- Repository clone 및 pull
- 마지막 분석 커밋 이후 diff 기반 변경 파일 감지
- 변경된 `.cs` 파일 목록 반환

데이터 구조

```
GitFileChange
```

사용 기술

- GitPython
- dataclass
- async

---

### Day 5 · C# Parser 기초

C# 소스 코드를 AST 기반으로 분석

구현 모듈

```
src/parser/csharp_parser.py
```

기능

- 클래스 추출
- 메서드 추출
- 프로퍼티 및 필드 추출
- 네임스페이스 분석
- 기존 XML 주석 추출

사용 기술

- tree-sitter
- tree-sitter-c-sharp

---

# Week 2 — WinForms 분석 + AI 엔진

## Day 6–7 · WinForms Parser

WinForms 특화 코드 분석

구현 모듈

```
src/parser/winforms_detector.py
```

기능

- `Form` 상속 클래스 감지
- 이벤트 핸들러 자동 탐지

예

```
Button_Click
Form_Load
```

이벤트 패턴

```
(object sender, EventArgs e)
```

Form 화면 전환 분석

```
ShowDialog()
Show()
```

이를 통해 **Form 간 화면 이동 관계 추출**

---

## Day 8–9 · AI 분석 엔진

Gemini API 기반 코드 분석

구현 모듈

```
src/ai_engine/gemini_engine.py
```

기능

- 코드 청크 분석
- 타입별 프롬프트 적용
- JSON 구조 응답 생성
- batch 처리 (10개)
- 실패 자동 재시도

사용 모델

```
gemini-2.5-flash
```

사용 기술

- LangChain
- PromptTemplate

---

### Analysis Cache

Gemini 호출 비용 절감을 위한 캐시

구현 모듈

```
src/ai_engine/cache.py
```

기능

- 코드 해시 기반 캐시
- 동일 코드 재분석 방지
- 캐시 히트율 통계
- TTL 기반 캐시 만료

저장 방식

```
PostgreSQL
```

---

# Day 10 · 문서 생성기

## MarkdownGenerator

구현 모듈

```
src/generator/markdown_gen.py
```

기능

- 클래스별 Markdown 문서 생성
- 메서드 테이블 자동 생성
- 이벤트 핸들러 섹션 분리
- docs 폴더 저장

예

```
docs/FormMain.md
```

---

## MermaidGenerator

구현 모듈

```
src/generator/mermaid_gen.py
```

자동 생성 다이어그램

### 클래스 관계

```
classDiagram
```

### 화면 흐름

```
flowchart TD
```

ShowDialog 호출 경로 자동 시각화

---

## XmlCommentInjector

구현 모듈

```
src/generator/xml_injector.py
```

기능

- public 메서드 XML 주석 자동 삽입
- 기존 주석 없는 메서드만 적용
- 원본 파일 자동 백업
- dry-run 미리보기 지원

예

```csharp
/// <summary>
/// 사용자 로그인 처리 메서드
/// </summary>
```

---

# Week 3 — 통합 및 배포

## Day 11–12 · Pipeline 통합

전체 분석 파이프라인 구성

구현 파일

```
pipeline.py
main.py
```

구성

- Dependency Injection
- config.yaml 설정
- CLI 실행 인터페이스

---

## Day 13–14 · MkDocs 문서 배포

문서 사이트 자동 생성

```
docs/
```

MkDocs 기반 HTML 사이트 생성

배포 대상

- 사내 Dev Portal
- 사내 문서 서버

---

## Day 15 · 마무리

최종 단계

- 버그 수정
- 성능 테스트
- 문서 정리
- 팀 데모

---

# 4. CodeChunk 데이터 모델

코드 분석 단위

```
src/parser/models.py
```

```python
@dataclass
class CodeChunk:
    name: str
    chunk_type: str
    source_code: str
    start_line: int
    end_line: int
    is_winforms_form: bool
    is_event_handler: bool
    called_forms: list[str]
    existing_comment: str | None
    code_hash: str
```

---

# 5. AI 프롬프트 구조

WinForms 이벤트 핸들러 분석 프롬프트

```
src/ai_engine/prompts/event_prompt.txt
```

AI 출력 형식

```
{
  "summary": "한 줄 요약",
  "trigger": "어떤 UI 동작에서 실행되는지",
  "ui_changes": [],
  "side_effects": [],
  "called_forms": [],
  "xml_comment": "/// <summary> ... </summary>"
}
```

---

# 6. 출력 문서 예시

## FormMain.md

```
# FormMain

메인 화면 · WinForms Form

## 개요
사용자가 로그인 후 진입하는 메인 대시보드 화면

## 연결 화면

FormDetail
FormSearch
FormSetting

## 이벤트 핸들러

| 핸들러 | 트리거 | 동작 |
|------|------|------|
| btnSearch_Click | 검색 버튼 | FormSearch 열기 |
| btnDetail_Click | 상세 버튼 | FormDetail ShowDialog |
| Form_Load | 화면 로드 | 초기 데이터 조회 |
```

---

# 7. Mermaid 흐름 다이어그램

```
flowchart TD

FormLogin -->|로그인 성공| FormMain
FormMain -->|검색 클릭| FormSearch
FormMain -->|상세 클릭| FormDetail
FormMain -->|설정 클릭| FormSetting
```

---

# 8. CLI 실행 인터페이스

### 전체 분석

```
python main.py \
  --repo-url http://사내git/myproject.git \
  --output-dir ./docs \
  --mode full
```

### 증분 분석

```
python main.py \
  --repo-url http://사내git/myproject.git \
  --mode incremental
```

### XML 주석 삽입

```
python main.py \
  --mode xml-only \
  --dry-run
```

---

# 9. MVP 완료 기준 (Definition of Done)

### Git 연결

사내 Git 서버에서 `.cs` 파일 자동 수집

---

### WinForms 파싱

Form / 이벤트 핸들러 / 메서드 자동 감지

---

### AI 문서 생성

Gemini API 기반 코드 설명 생성

---

### Markdown 문서

클래스별 Markdown 문서 자동 생성

---

### HTML 문서 사이트

MkDocs 기반 문서 사이트 자동 생성

---

### XML 주석 삽입

C# 코드에 `/// <summary>` 자동 삽입

---

### 증분 분석

변경된 파일만 재분석

---

### CLI 인터페이스

```
full
incremental
xml-only
dry-run
```

모드 지원

---

# 10. 기대 효과

본 시스템 도입 시 다음 효과를 기대할 수 있다.

### 개발 생산성 향상

- 코드 구조 자동 문서화
- 신규 개발자 온보딩 시간 단축

### 유지보수 효율 증가

- 코드 이해도 향상
- UI 흐름 자동 분석

### AI 기반 코드 탐색

- WinForms 화면 흐름 자동 이해
- 코드 기능 자동 설명

---

# 11. 상세 시스템 아키텍처 다이어그램 (v2 - 현재 구현)

```mermaid
flowchart TD
    subgraph "1. Source Phase - 구현 완료"
        Git[사내 Git 서버<br>HTTP/SSH]
    end

    subgraph "2. Ingestion & Parsing - 구현 완료"
        FileFilter[FileFilter<br>Designer.cs 제외]
        CSharpParser[CSharpParser<br>tree-sitter-c-sharp]
        WinFormsDetector[WinFormsDetector<br>Form/이벤트 감지]

        Git -->|Clone/Pull| FileFilter
        FileFilter -->|.cs 파일| CSharpParser
        CSharpParser -->|CodeChunk| WinFormsDetector
    end

    subgraph "3. AI Analysis & Embedding - 구현 완료"
        GeminiDoc[GeminiClient<br>gemini-2.5-flash<br>문서 생성]
        GeminiEmbed[EmbeddingClient<br>gemini-embedding-001<br>768차원 벡터]
        Cache[Cache<br>code_hash 기반]

        WinFormsDetector -->|CodeChunk| Cache
        Cache -->|캐시 미스| GeminiDoc
        Cache -->|캐시 미스| GeminiEmbed
        GeminiDoc -->|AI 분석 결과| Cache
        GeminiEmbed -->|임베딩 벡터| Cache
    end

    subgraph "4. Storage Layer - 구현 완료"
        PG[(PostgreSQL 15+<br>pgvector 확장)]

        Cache -->|메타데이터| PG
        Cache -->|벡터 저장| PG
    end

    subgraph "5. Output & Delivery - 구현 완료"
        MarkdownGen[MarkdownGenerator<br>클래스별 문서]
        MermaidGen[MermaidGenerator<br>다이어그램]
        XmlInjector[XmlCommentInjector<br>주석 삽입]
        MkDocs[MkDocs<br>HTML 사이트]

        WinFormsDetector -->|청크 그룹| MarkdownGen
        WinFormsDetector -->|Form 관계| MermaidGen
        GeminiDoc -->|XML 주석| XmlInjector
        MarkdownGen -->|.md 파일| MkDocs
        MermaidGen -->|다이어그램| MkDocs
    end

    subgraph "6. Web Dashboard & RAG API - Phase 2 완료 ✅"
        RagAPI[RAG Q&A API<br>FastAPI]
        VectorSearch[Vector Search<br>pgvector 코사인 유사도]
        WebDashboard[웹 대시보드<br>Next.js 14]

        PG -->|시맨틱 검색| VectorSearch
        VectorSearch -->|컨텍스트| RagAPI
        RagAPI -->|자연어 답변| WebDashboard
        WebDashboard -->|분석 요청| GeminiDoc
    end

    style Git fill:#00d4aa,stroke:#00d4aa,color:#000
    style FileFilter fill:#00d4aa,stroke:#00d4aa,color:#000
    style CSharpParser fill:#00d4aa,stroke:#00d4aa,color:#000
    style WinFormsDetector fill:#00d4aa,stroke:#00d4aa,color:#000
    style GeminiDoc fill:#ff6b35,stroke:#ff6b35,color:#000
    style GeminiEmbed fill:#ff6b35,stroke:#ff6b35,color:#000
    style Cache fill:#ff6b35,stroke:#ff6b35,color:#000
    style PG fill:#0096ff,stroke:#0096ff,color:#000
    style MarkdownGen fill:#a855f7,stroke:#a855f7,color:#000
    style MermaidGen fill:#a855f7,stroke:#a855f7,color:#000
    style XmlInjector fill:#a855f7,stroke:#a855f7,color:#000
    style MkDocs fill:#a855f7,stroke:#a855f7,color:#000
    style RagAPI fill:#10b981,stroke:#10b981,color:#000
    style VectorSearch fill:#10b981,stroke:#10b981,color:#000
    style WebDashboard fill:#10b981,stroke:#10b981,color:#000
```

## 색상 범례

- 🟢 **초록색 (Teal)**: Git Ingestion & Parsing (구현 완료)
- 🟠 **주황색 (Orange)**: AI Engine (구현 완료)
- 🔵 **파란색 (Blue)**: Storage Layer (구현 완료)
- 🟣 **보라색 (Purple)**: Document Generator (구현 완료)
- 🟢 **에메랄드 (Emerald)**: Web Dashboard & RAG API (Phase 2 완료)

---

# 12. 전체 폴더 구조 (v2 - 현재 구현)

확장성과 유지보수를 고려한 **모듈형 아키텍처**로 구성합니다.

```text
tirra-auto-docs/
├── src/
│   ├── ingestion/          # Git 연동 및 소스 수집 ✅
│   │   ├── git_client.py           # Git clone/pull
│   │   └── file_filter.py          # Designer.cs 제외 필터
│   │
│   ├── parser/             # AST 분석 및 WinForms 구조 파악 ✅
│   │   ├── csharp_parser.py        # tree-sitter 파싱
│   │   ├── winforms_detector.py    # Form/이벤트 감지
│   │   └── models.py               # CodeChunk 모델
│   │
│   ├── ai_engine/          # Gemini API 호출 및 프롬프트 관리 ✅
│   │   ├── gemini_client.py        # 문서 생성 (gemini-2.5-flash)
│   │   ├── embedding_client.py     # 임베딩 생성 (gemini-embedding-001)
│   │   ├── cache.py                # PostgreSQL 캐시
│   │   ├── RULES.md                # AI 분석 규칙
│   │   └── prompts/
│   │       ├── class_prompt.txt
│   │       ├── method_prompt.txt
│   │       └── event_handler_prompt.txt
│   │
│   ├── vector_store/       # PostgreSQL / pgvector 연동 ✅
│   │   ├── pgvector_store.py       # 벡터 저장/검색
│   │   └── retriever.py            # RAG 검색 로직
│   │
│   ├── generator/          # 문서 및 XML 주석 생성 ✅
│   │   ├── markdown_gen.py         # Markdown 생성
│   │   ├── mermaid_gen.py          # 다이어그램 생성
│   │   └── xml_injector.py         # XML 주석 삽입
│   │
│   └── api/                # REST API 서버 ✅
│       └── rag_api.py              # FastAPI RAG Q&A
│
├── frontend/               # Next.js 14 웹 대시보드 ✅
│   ├── src/
│   │   ├── app/
│   │   │   ├── (dashboard)/
│   │   │   │   ├── page.tsx            # 대시보드 홈
│   │   │   │   ├── repos/              # 저장소 관리
│   │   │   │   ├── docs/               # 문서 검색
│   │   │   │   ├── chat/               # RAG 채팅
│   │   │   │   ├── analysis/           # 전체 분석
│   │   │   │   └── flow/               # 흐름 다이어그램
│   │   │   └── layout.tsx
│   │   ├── components/
│   │   │   ├── layout/                 # 레이아웃 컴포넌트
│   │   │   └── ui/                     # shadcn/ui 컴포넌트
│   │   ├── lib/
│   │   │   └── api/                    # API 클라이언트
│   │   │       ├── repos.ts
│   │   │       ├── docs.ts
│   │   │       ├── chat.ts
│   │   │       ├── analysis.ts
│   │   │       └── flow.ts
│   │   ├── store/                      # Zustand 상태 관리
│   │   │   ├── chatStore.ts
│   │   │   └── analysisStore.ts
│   │   └── hooks/
│   │       └── useSSE.ts               # Server-Sent Events
│   ├── package.json
│   └── next.config.ts
│
├── docs/                   # 생성된 Markdown 문서 ✅
│   ├── AboutBox.md
│   ├── flowchart.md
│   └── mechanism.md
│
├── html/                   # 아키텍처 문서 (Vercel 배포) ✅
│   └── index.html
│
├── projectmd/              # 프로젝트 문서 ✅
│   ├── 아키텍처.md
│   ├── 아키텍처.html
│   ├── architecture_summary.md
│   ├── tech_stack.md
│   └── tirra_mvp_v4.md
│
├── .repos/                 # Git 클론 디렉토리 ✅
│   └── UB4R/
│
├── config.yaml             # 전체 파이프라인 설정 ✅
├── main.py                 # CLI 진입점 ✅
├── requirements.txt        # Python 의존성 ✅
├── .env                    # API Key 및 DB 접속 정보 ✅
├── setup_database.sql      # PostgreSQL 스키마 ✅
├── vercel.json             # Vercel 배포 설정 ✅
└── package.json            # npm 스크립트 ✅
```

## 범례

- ✅ **구현 완료**: 현재 동작하는 모듈 (Phase 1 + Phase 2 완료)

---

# 13. 데이터베이스 설계 (PostgreSQL + pgvector) - 현재 구현

AI 분석 결과와 소스코드의 시맨틱 검색(Semantic Search)을 지원하기 위해 **PostgreSQL과 pgvector** 확장을 사용합니다.

## 주요 테이블 스키마 (구현 완료)

### 1. chunk_cache (AI 분석 캐시)

```sql
CREATE TABLE IF NOT EXISTS chunk_cache (
    code_hash TEXT PRIMARY KEY,
    analysis_result TEXT,                   -- AI 분석 결과 (JSON)
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_chunk_cache_updated ON chunk_cache(updated_at);
```

### 2. code_chunks (코드 청크 메타데이터 및 임베딩 벡터)

임베딩 검색의 속도를 높이고 조인(JOIN) 오버헤드를 줄이기 위해 코드 메타데이터와 벡터를 단일 테이블로 통합 관리합니다.

```sql
CREATE EXTENSION IF NOT EXISTS vector;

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
```

## 주요 기능

### ✅ 구현 완료 (Phase 1 + Phase 2)

- **code_hash 기반 캐시**: 동일 코드 재분석 방지 (비용 절감)
- **임베딩 저장**: 768차원 벡터 저장 (gemini-embedding-001)
- **메타데이터 관리**: 파일 경로, 클래스명, 메서드명 등
- **Form 관계 추적**: ShowDialog/Show 호출 관계
- **시맨틱 검색**: "로그인 처리하는 윈폼 화면 찾아줘" 자연어 질의 ✅
- **RAG 컨텍스트**: 검색된 코드 청크를 LLM에 전달 ✅
- **HNSW 인덱스**: 코사인 유사도 고속 검색 ✅
- **Top-K 검색**: 유사도 기반 상위 8개 결과 반환 ✅
- **구조화된 프롬프트**: 정확성, 코드 분석, 가독성 지침 포함 ✅

---

# 14. 웹 대시보드 (Phase 2 완료) ✅

## Next.js 14 기반 웹 대시보드

브라우저에서 바로 접근 가능한 **웹 대시보드**로 코드베이스를 관리하고 자연어로 질의합니다.

### RAG 채팅 플로우 (구현 완료 ✅)

```
┌─────────────────────────────────────────────────────────┐
│  1. 개발자 질의                                            │
│     "이 폼에서 데이터 저장하는 로직이 어딨지?"                │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  2. Next.js 웹 대시보드 (/chat)                           │
│     └─ FastAPI 서버로 질의 전송                            │
│        POST /api/ask                                     │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  3. RAG API (FastAPI)                                    │
│     ├─ 질의 임베딩 생성 (gemini-embedding-001)            │
│     └─ pgvector 코사인 유사도 검색 (Top 8)                │
│     └─ HNSW 인덱스 활용 (고속 검색)                        │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  4. LLM 답변 생성 (gemini-2.5-flash)                      │
│     ├─ 검색된 코드 청크 → 컨텍스트 (최대 12,000자)         │
│     ├─ 구조화된 프롬프트 (정확성, 코드 분석, 가독성)        │
│     ├─ Markdown 형식 답변 생성                            │
│     └─ 소스 위치 반환 (파일명, 클래스, 메서드, 유사도)      │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  5. 웹 대시보드 응답 표시                                   │
│     ├─ ReactMarkdown으로 답변 렌더링                      │
│     ├─ 코드 블록 하이라이팅 (Prism.js)                     │
│     ├─ 소스 참조 버튼 (파일명, 유사도 표시)                 │
│     └─ 사이드 패널에서 전체 코드 보기                       │
└─────────────────────────────────────────────────────────┘
```

### 웹 대시보드 주요 기능 (구현 완료 ✅)

#### 1. 저장소 관리 (/repos)

- `.repos` 폴더 자동 스캔
- Git 브랜치 정보 표시
- C# 파일 수 및 Form 수 통계
- 저장소별 파일 목록 조회
- 저장소 추가/삭제 기능

#### 2. 문서 검색 (/docs)

- 분석된 코드 청크 검색
- 파일별 그룹화 표시
- AI 요약 미리보기
- 전체 소스코드 모달 뷰
- 저장소 필터링

#### 3. RAG 채팅 (/chat)

- 자연어 질의응답
- 실시간 답변 생성
- 소스 참조 링크 (유사도 표시)
- 코드 스니펫 하이라이팅
- 대화 이력 관리 (Zustand persist)
- 예시 질의 버튼
- 대화 초기화 기능

#### 4. 전체 분석 (/analysis)

- 저장소 선택 및 분석 시작
- 실시간 로그 스트리밍 (SSE)
- 분석 진행 상태 표시
- 분석 중지 기능
- 에러 로그 표시

#### 5. 흐름 다이어그램 (/flow)

- Mermaid 기반 화면 흐름도
- Form 간 관계 시각화
- ShowDialog/Show 호출 추적
- 인터랙티브 다이어그램

---

# 15. Phase 2 구현 완료 내역 (2026년 3월)

## RAG 백엔드 구현 완료 ✅

### 1. FastAPI 서버 (`src/api/rag_api.py`)

- ✅ `POST /api/ask` - RAG 질의응답 엔드포인트
- ✅ `GET /api/search` - 시맨틱 검색 엔드포인트
- ✅ `GET /api/docs` - 문서 조회 엔드포인트
- ✅ `GET /api/repos` - 저장소 목록 조회
- ✅ `POST /api/analysis/full` - 전체 분석 시작
- ✅ `GET /api/analysis/logs/{job_id}` - 실시간 로그 스트리밍 (SSE)
- ✅ `DELETE /api/analysis/{job_id}` - 분석 중지

### 2. pgvector 검색 로직 (`src/vector_store/retriever.py`)

- ✅ 코사인 유사도 검색 (HNSW 인덱스)
- ✅ Top-K 검색 (기본값: 8)
- ✅ 유사도 임계값 필터링 (기본값: 0.25)
- ✅ 저장소/청크 타입 필터링
- ✅ 검색 결과 포맷팅 (최대 100줄 코드)

### 3. RAG Chain 구성

- ✅ 질의 임베딩 생성 (gemini-embedding-001)
- ✅ 벡터 검색 → 컨텍스트 조합 (최대 12,000자)
- ✅ 구조화된 프롬프트 (정확성, 코드 분석, 가독성 지침)
- ✅ Gemini 답변 생성 (gemini-2.5-flash)
- ✅ 소스 참조 정보 반환

## 웹 대시보드 프론트엔드 구현 완료 ✅

### 4. Next.js 14 웹 대시보드 (`frontend/`)

- ✅ App Router 기반 구조
- ✅ shadcn/ui 컴포넌트 라이브러리
- ✅ Tailwind CSS 스타일링
- ✅ React Query (TanStack Query) 데이터 페칭
- ✅ Zustand 상태 관리

### 5. 주요 페이지 구현

- ✅ `/` - 대시보드 홈 (통계 카드)
- ✅ `/repos` - 저장소 관리
- ✅ `/docs` - 문서 검색 및 조회
- ✅ `/chat` - RAG 채팅 인터페이스
- ✅ `/analysis` - 전체 분석 실행
- ✅ `/flow` - 흐름 다이어그램

### 6. 핵심 기능

- ✅ 실시간 로그 스트리밍 (Server-Sent Events)
- ✅ 코드 하이라이팅 (Prism.js)
- ✅ Markdown 렌더링 (ReactMarkdown)
- ✅ 대화 이력 영구 저장 (localStorage)
- ✅ 반응형 디자인 (모바일 지원)

## 성능 최적화

- ✅ HNSW 인덱스로 벡터 검색 속도 향상
- ✅ code_hash 기반 AI 호출 캐싱
- ✅ 컨텍스트 크기 최적화 (12,000자)
- ✅ Top-K 동적 조정 (5 → 8)
- ✅ 유사도 임계값 조정 (0.3 → 0.25)

---

# 16. RAG 고도화 전략 (Phase 3 메커니즘)

현재 구현된 벡터 검색(pgvector + 코사인 유사도) 기반 RAG를 4단계로 고도화하는 전략입니다.

---

## 16-1. 하이브리드 검색 — BM25 + 벡터 (최우선)

### 왜 필요한가

현재 시스템은 **벡터 검색만** 사용합니다. 벡터 검색은 "로그인 처리 로직이 어디야?" 같은 의미 기반 질의에 강하지만, `btnLogin_Click`처럼 **정확한 식별자 이름**으로 검색할 때는 관련 없는 결과가 섞입니다.

BM25는 AI 없이 **단어 빈도와 희소성**만으로 점수를 계산하는 수식 기반 검색입니다. 정확한 클래스명·메서드명에 강합니다.

| 검색 방식 | 강점 | 약점 |
|-----------|------|------|
| 벡터 (현재) | "저장 로직" → `SaveData()` 의미 연결 | `btnLogin_Click` 정확 검색 약함 |
| BM25 (추가) | `FormLogin`, `btnSave_Click` 정확 검색 | "인증" ≠ "Auth" 동의어 모름 |
| **하이브리드** | **양쪽 모두 커버** | 구현 복잡도 증가 |

### 메커니즘: RRF (Reciprocal Rank Fusion)

두 검색 결과를 단순 점수 합산하면 스케일이 달라서 왜곡됩니다. **RRF**는 점수 대신 **순위**를 기반으로 결합하여 안정적입니다.

```
RRF_score(d) = Σ 1 / (k + rank_i(d))
  k = 60  (표준값, 상위 순위 중요도 완충)
  rank_i = 각 검색 방식에서의 순위
```

예시: 문서 A가 벡터 검색 1위, BM25 3위일 때
```
RRF = 1/(60+1) + 1/(60+3) = 0.0164 + 0.0159 = 0.0323
```

### 구현: PostgreSQL Full-Text Search 추가

BM25는 외부 라이브러리 없이 **PostgreSQL tsvector**로 구현 가능합니다. 기존 `code_chunks` 테이블에 인덱스만 추가하면 됩니다.

```sql
-- 1. GIN 인덱스 추가 (setup_database.sql에 추가)
CREATE INDEX idx_code_chunks_fts
ON code_chunks
USING GIN(
  to_tsvector('english',
    source_code || ' ' || COALESCE(ai_summary, '') ||
    ' ' || COALESCE(method_name, '') ||
    ' ' || COALESCE(class_name, '')
  )
);
```

```python
# src/vector_store/retriever.py 수정

async def hybrid_search(self, query: str, top_k: int = 8) -> list:
    """BM25 + 벡터 검색 결과를 RRF로 결합"""

    # 1. 벡터 검색 (기존 로직)
    vector_results = await self.vector_search(query, top_k=top_k * 2)

    # 2. BM25 키워드 검색 (신규)
    keyword_results = await self.keyword_search(query, top_k=top_k * 2)

    # 3. RRF 결합
    return self._reciprocal_rank_fusion(
        vector_results, keyword_results, k=60
    )[:top_k]

async def keyword_search(self, query: str, top_k: int) -> list:
    sql = """
    SELECT *,
      ts_rank(
        to_tsvector('english',
          source_code || ' ' || COALESCE(ai_summary, '') ||
          ' ' || COALESCE(method_name, '') ||
          ' ' || COALESCE(class_name, '')
        ),
        plainto_tsquery('english', $1)
      ) AS bm25_score
    FROM code_chunks
    WHERE to_tsvector('english',
        source_code || ' ' || COALESCE(ai_summary, '') ||
        ' ' || COALESCE(method_name, '') ||
        ' ' || COALESCE(class_name, '')
      ) @@ plainto_tsquery('english', $1)
    ORDER BY bm25_score DESC
    LIMIT $2
    """
    return await self.db.fetch(sql, query, top_k)

def _reciprocal_rank_fusion(self, list_a, list_b, k=60) -> list:
    scores = {}
    for rank, doc in enumerate(list_a):
        doc_id = doc['id']
        scores[doc_id] = scores.get(doc_id, {'doc': doc, 'score': 0})
        scores[doc_id]['score'] += 1 / (k + rank + 1)
    for rank, doc in enumerate(list_b):
        doc_id = doc['id']
        scores[doc_id] = scores.get(doc_id, {'doc': doc, 'score': 0})
        scores[doc_id]['score'] += 1 / (k + rank + 1)
    return [v['doc'] for v in sorted(
        scores.values(), key=lambda x: x['score'], reverse=True
    )]
```

---

## 16-2. Parent-Child 계층 청킹

### 왜 필요한가

현재 `method` 단위로 검색하면 해당 메서드 코드만 LLM에 전달됩니다. 그러나 메서드 하나만으로는 **클래스 전체 맥락**(멤버 변수, 생성자, 다른 메서드와의 관계)이 빠져 답변 품질이 떨어집니다.

### 메커니즘

검색(Retrieval)은 **정밀한 method 단위**로 하되, LLM에 전달하는 컨텍스트는 **상위 class 전체**를 함께 포함합니다.

```
검색 단위 (child)          LLM 컨텍스트 (parent 포함)
─────────────────          ──────────────────────────
method: btnSave_Click  →   class: FormMain (전체)
                           + method: btnSave_Click (강조)
```

```python
# src/vector_store/retriever.py 수정

async def retrieve_with_parent(self, query: str, top_k: int = 5) -> dict:
    # 1. method/event_handler 단위로 정밀 검색
    child_results = await self.hybrid_search(query, top_k=top_k)

    # 2. 해당 메서드가 속한 class 청크 조회
    class_names = {r['class_name'] for r in child_results if r['class_name']}
    parent_chunks = await self._get_class_chunks(class_names)

    return {
        'primary': child_results,    # 직접 관련 메서드
        'context': parent_chunks,    # 소속 클래스 전체
    }

async def _get_class_chunks(self, class_names: set) -> list:
    sql = """
    SELECT * FROM code_chunks
    WHERE class_name = ANY($1::text[])
      AND chunk_type = 'class'
    """
    return await self.db.fetch(sql, list(class_names))
```

---

## 16-3. 쿼리 확장 — HyDE (Hypothetical Document Embedding)

### 왜 필요한가

개발자가 "저장 버튼 누르면 DB에 어떻게 들어가?"라고 물으면, 이 문장 자체의 임베딩은 실제 C# 코드 임베딩과 **벡터 공간 거리가 멉니다**. 자연어 질의와 코드 사이의 임베딩 격차(domain gap)가 존재하기 때문입니다.

### 메커니즘

먼저 **가상의 C# 코드 조각을 생성**한 뒤, 그 코드를 임베딩해서 검색합니다. 실제 코드와 같은 임베딩 공간에서 검색하므로 적중률이 올라갑니다.

```
사용자 질의 (자연어)
      ↓
Gemini로 가상 C# 코드 생성 (실제 존재 X, 예시용)
      ↓
가상 코드 임베딩 → 벡터 검색
      ↓
원본 질의 임베딩 → 벡터 검색
      ↓
두 결과 RRF 결합 → 최종 컨텍스트
```

```python
# src/vector_store/retriever.py 수정

async def query_with_hyde(self, user_query: str) -> list:
    # 1. 가상 C# 코드 생성
    hyde_prompt = f"""
다음 질문에 답하는 WinForms C# 코드 조각을 작성하세요.
실제 코드가 아닌 예시입니다. 메서드 시그니처와 핵심 로직만 작성하세요.

질문: {user_query}

C# 코드:
"""
    hypothetical_code = await self.gemini.generate_short(hyde_prompt)

    # 2. 원본 질의 + 가상 코드 각각 검색
    results_original = await self.hybrid_search(user_query, top_k=8)
    results_hyde = await self.hybrid_search(hypothetical_code, top_k=8)

    # 3. 두 결과 RRF 결합
    return self._reciprocal_rank_fusion(results_original, results_hyde)[:8]
```

---

## 16-4. Re-Ranking — Cross-Encoder 2차 필터

### 왜 필요한가

1~3단계에서 Top-8~16개 후보를 가져오더라도, LLM에 모두 전달하면 **컨텍스트가 길어져 노이즈**가 증가합니다. 2차 필터로 실제 관련성 높은 Top-4~5개만 추려서 LLM 정밀도를 높입니다.

### Bi-Encoder vs Cross-Encoder

| 방식 | 특징 | 사용 위치 |
|------|------|-----------|
| Bi-Encoder (임베딩) | 빠름, 대량 처리 가능 | 1차 검색 (현재) |
| Cross-Encoder | 느리지만 정밀, 질의+문서 동시 처리 | 2차 Re-Rank (추가) |

Cross-Encoder는 질의와 문서를 **쌍으로 입력**받아 관련성 점수를 직접 계산합니다. 벡터 거리보다 정확하지만 속도가 느리므로 소수 후보에만 적용합니다.

```python
# pip install sentence-transformers
from sentence_transformers import CrossEncoder

class Reranker:
    def __init__(self):
        self.model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

    def rerank(self, query: str, candidates: list, top_k: int = 5) -> list:
        # 질의 + 코드 쌍으로 관련성 점수 계산
        pairs = [
            (query, c['source_code'][:512] + ' ' + (c['ai_summary'] or ''))
            for c in candidates
        ]
        scores = self.model.predict(pairs)

        # WinForms 특화 메타데이터 가중치 적용
        for i, chunk in enumerate(candidates):
            if chunk.get('is_event_handler'):
                scores[i] *= 1.15   # 이벤트 핸들러 우선
            if chunk.get('is_winforms_form'):
                scores[i] *= 1.10   # Form 클래스 우선

        ranked = sorted(zip(scores, candidates), reverse=True)
        return [c for _, c in ranked[:top_k]]
```

---

## 16-5. 고도화 파이프라인 전체 흐름

4단계를 통합한 최종 검색 파이프라인입니다.

```
사용자 질의
    │
    ▼
┌─────────────────────────────────────────────┐
│  쿼리 확장 (HyDE)                             │
│  Gemini로 가상 C# 코드 생성                    │
└─────────────────────────────────────────────┘
    │ 원본 질의 + 가상 코드 (2개)
    ▼
┌─────────────────────────────────────────────┐
│  하이브리드 검색                               │
│  벡터 검색 (pgvector) + BM25 (tsvector)      │
│  → RRF 결합 → Top-16 후보                    │
└─────────────────────────────────────────────┘
    │ Top-16 후보
    ▼
┌─────────────────────────────────────────────┐
│  Re-Ranking (Cross-Encoder)                 │
│  질의 + 각 후보 쌍 관련성 정밀 계산            │
│  WinForms 메타데이터 가중치 적용              │
│  → Top-5 최종 선택                           │
└─────────────────────────────────────────────┘
    │ Top-5 + Parent Context
    ▼
┌─────────────────────────────────────────────┐
│  Parent-Child 컨텍스트 조합                   │
│  method 청크 + 소속 class 청크 병합           │
│  최대 12,000자 컨텍스트 구성                  │
└─────────────────────────────────────────────┘
    │
    ▼
 Gemini 답변 생성 (gemini-2.5-flash)
```

---

## 16-6. 고도화 적용 우선순위

| 순서 | 전략 | 난이도 | 기대 효과 | 비고 |
|------|------|--------|-----------|------|
| 1 | 하이브리드 검색 (BM25 + 벡터) | 중 | 클래스명·메서드명 검색 정확도 대폭 향상 | PostgreSQL만으로 구현 가능 |
| 2 | Parent-Child 청킹 | 중 | LLM 컨텍스트 품질 향상 | DB 구조 변경 없음 |
| 3 | HyDE 쿼리 확장 | 낮 | 자연어→코드 도메인 갭 해소 | Gemini API 추가 호출 |
| 4 | Re-Ranking | 낮 | 컨텍스트 정밀도 향상 | sentence-transformers 추가 |

---

# 17. 향후 로드맵 및 결론

### 핵심 가치 (Core Value)

단순한 형태의 문서화를 넘어, **Git 수집 → 코드 구문 분석(AST) → AI 문서 생성 → RAG(검색) 기반의 웹 대시보드**로 이어지는 End-to-End 지식 시스템을 완성했습니다. 레거시 WinForms 기반 시스템의 코드 파악 진입 장벽을 낮추고, 신규 개발 조직의 업무 생산성을 극대화합니다.

### 달성한 목표 (Phase 1 + Phase 2 완료)

1. ✅ **자동 문서화**: Git 저장소에서 C# 코드를 자동으로 분석하여 Markdown 문서 생성
2. ✅ **AI 기반 분석**: Gemini API를 활용한 한국어 코드 설명 및 요약
3. ✅ **벡터 검색**: pgvector를 활용한 시맨틱 검색 시스템
4. ✅ **RAG 질의응답**: 자연어로 코드베이스에 질문하고 답변 받기
5. ✅ **웹 대시보드**: Next.js 14 기반 현대적인 웹 인터페이스
6. ✅ **실시간 분석**: SSE를 통한 실시간 분석 로그 스트리밍

### Next Steps (Phase 3 계획)

1. **다중 저장소 지원**: 여러 프로젝트를 동시에 관리하고 검색
2. **코드 변경 추적**: Git diff 기반 증분 분석 자동화
3. **팀 협업 기능**: 코드 리뷰 코멘트 및 문서 공유
4. **성능 모니터링**: 분석 성능 및 검색 품질 메트릭 대시보드
5. **사내 배포**: Docker 컨테이너화 및 Kubernetes 배포

start_line / end_line — 소스 위치 추적용이에요. RAG 답변 시 "어느 파일의 몇 번째 줄" 정보를 사용자에게 보여주기 위한 메타데이터입니다. XML 주석 삽입 시에도 정확한 위치를 찾는 데 사용돼요.
code_hash — AI 호출 캐시용이에요. 동일한 코드가 재분석 요청될 때 Gemini API를 다시 호출하지 않고 기존 결과를 재사용하기 위한 중복 방지 키입니다. 비용 절감이 목적이에요.
is_winforms_form / is_event_handler — 필터링 및 문서 생성 분기용이에요. Markdown 생성 시 Form 클래스와 일반 클래스를 다르게 렌더링하고, 이벤트 핸들러는 별도 섹션으로 분리하기 위한 플래그입니다. pgvector 검색 쿼리에서 WHERE is_winforms_form = true 같은 조건 필터로도 활용할 수 있어요