# 아키텍처 v2 요약 — 임베딩 메커니즘 추가

## 핵심 변경사항

### 오케스트레이션 전략
- **LangChain 단일 사용** (LlamaIndex 불필요)
- 이유: 커스텀 파이프라인 구조, Gemini 통합 성숙도, 이미 사용 중

### 새로 추가된 모듈

```
src/
├── ai_engine/
│   ├── embedding_client.py (신규) ← text-embedding-004
│   └── cache.py (확장) ← PostgreSQL 통합
├── vector_store/ (신규)
│   ├── pgvector_store.py ← 벡터 저장/검색
│   └── retriever.py ← RAG 검색 로직
└── api/ (신규)
    └── rag_api.py ← FastAPI Q&A 엔드포인트
```

## 이중 처리 (Dual Processing)

CodeChunk를 두 가지 방식으로 동시 처리:

1. **문서 생성** (기존)
   - gemini-2.5-flash
   - 한국어 문서/XML 주석 생성

2. **임베딩 생성** (신규)
   - gemini-embedding-001 (최신 권장)
   - 768차원 벡터 → pgvector 저장
   - RAG 검색용

## 데이터 흐름

```
Git → Parser → CodeChunk
                    ↓
        ┌───────────┴───────────┐
        ↓                       ↓
   AI 문서 분석            임베딩 생성
        ↓                       ↓
   Markdown/XML          PostgreSQL
                         + pgvector
                              ↓
                         RAG Q&A API
```

## RAG Q&A 예시

**질문**: "로그인 버튼 누르면 어디로 이동해?"

**처리**:
1. 질문 임베딩 생성
2. pgvector 유사도 검색 (Top 5)
3. 관련 코드 청크 추출
4. LangChain RAG Chain
5. Gemini 답변 생성

**응답**:
```json
{
  "answer": "FormLogin의 btnLogin_Click 이벤트에서 FormMain.ShowDialog()를 호출합니다.",
  "sources": [
    {"file": "FormLogin.cs", "method": "btnLogin_Click", "line": 45}
  ]
}
```

## 기술 스택 업데이트

| 구분 | 기술 |
|------|------|
| AI 모델 (문서) | gemini-2.5-flash |
| AI 모델 (임베딩) | gemini-embedding-001 |
| 오케스트레이션 | LangChain (단일) |
| Vector DB | PostgreSQL + pgvector |
| API | FastAPI |
| 캐시 | PostgreSQL (SQLite 제거) |

## 완료 기준 추가

✅ 임베딩 파이프라인 구현
✅ pgvector 통합
✅ RAG Q&A API 구현
✅ 자연어 코드 검색 기능
