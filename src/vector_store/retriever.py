"""
retriever.py
------------
RAG(Retrieval-Augmented Generation) 검색 로직.

개선사항 (v2):
- 멀티쿼리 검색: 질문을 여러 각도로 재작성해 검색 커버리지 향상
- 관련 청크 자동 확장: class 검색 결과에 연관 method/event_handler 청크 추가 포함
- top_k 기본값 상향 (5 → 12)
- similarity_threshold 하향 (0.3 → 0.2)
- 컨텍스트 글자 수 확대 (8000 → 18000)
- 프롬프트 개선: ai_summary 우선 활용, 파일 구조 명시
"""

import os
from typing import Optional

from src.ai_engine.embedding_client import EmbeddingClient
from src.vector_store.pgvector_store import PgVectorStore, SearchResult


class RAGRetriever:
    """
    RAG 검색 + 답변 생성 클래스 (v2 — 멀티쿼리 + 컨텍스트 확장).
    """

    MAX_CONTEXT_CHARS = 18000   # 기존 12000 → 18000

    def __init__(
        self,
        api_key: Optional[str] = None,
        top_k: int = 12,                   # 기존 8 → 12
        similarity_threshold: float = 0.2,  # 기존 0.25 → 0.2
        db_url: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY 환경 변수 또는 api_key 인수가 필요합니다.")

        self.top_k = top_k
        self.similarity_threshold = similarity_threshold
        self.embedding_client = EmbeddingClient(
            api_key=self.api_key,
            model_name="gemini-embedding-001",
            output_dimensionality=768,
        )
        self.vector_store = PgVectorStore(db_url=db_url)

    # ------------------------------------------------------------------
    # 멀티쿼리 생성
    # ------------------------------------------------------------------

    def _expand_queries(self, question: str) -> list[str]:
        """
        질문을 여러 검색 쿼리로 확장.
        Gemini로 다각도 쿼리를 생성하고, 실패 시 원본 질문만 사용.
        """
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            prompt = f"""당신은 코드베이스 시맨틱 검색 전문가입니다.
다음 개발자 질문을 서로 다른 관점의 검색 쿼리 3개로 재작성하세요.
- 클래스명/메서드명 중심 쿼리 1개
- 기능/동작 중심 쿼리 1개
- 원본 질문 그대로 1개

출력 형식: 줄바꿈으로 구분된 3개의 쿼리만 출력 (번호나 설명 없이)

질문: {question}"""
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            lines = [l.strip() for l in response.text.strip().splitlines() if l.strip()]
            queries = lines[:3] if len(lines) >= 3 else lines
            # 원본 질문 항상 포함
            if question not in queries:
                queries.append(question)
            print(f"[RAGRetriever] 확장 쿼리 {len(queries)}개: {queries}")
            return queries
        except Exception as e:
            print(f"[RAGRetriever] 쿼리 확장 실패 (단일 쿼리 사용): {e}")
            return [question]

    # ------------------------------------------------------------------
    # 검색
    # ------------------------------------------------------------------

    def search(
        self,
        query: str,
        repo_name: Optional[str] = None,
        chunk_type: Optional[str] = None,
        class_name: Optional[str] = None,
        use_multi_query: bool = False,
    ) -> list[SearchResult]:
        """
        자연어 쿼리로 유사 코드 청크를 검색합니다.
        use_multi_query=True 시 멀티쿼리로 더 넓은 검색 수행.
        """
        queries = self._expand_queries(query) if use_multi_query else [query]

        seen_ids: set[int] = set()
        all_results: list[SearchResult] = []

        for q in queries:
            print(f"[RAGRetriever] 쿼리 임베딩 생성: {q[:80]}...")
            query_embedding = self.embedding_client.generate_embedding(
                q, task_type="RETRIEVAL_QUERY"
            )
            if not query_embedding:
                continue

            results = self.vector_store.search(
                query_embedding=query_embedding,
                top_k=self.top_k,
                repo_name=repo_name,
                chunk_type=chunk_type,
                class_name=class_name,
                similarity_threshold=self.similarity_threshold,
            )
            for r in results:
                if r.chunk_id not in seen_ids:
                    seen_ids.add(r.chunk_id)
                    all_results.append(r)

        # 유사도 내림차순 재정렬
        all_results.sort(key=lambda x: x.similarity, reverse=True)
        print(f"[RAGRetriever] 검색 결과: {len(all_results)}건 (쿼리 {len(queries)}개)")
        return all_results

    def _fetch_related_chunks(
        self, results: list[SearchResult], repo_name: Optional[str]
    ) -> list[SearchResult]:
        """
        class 청크 검색 결과에서 동일 파일의 method/event_handler 청크를 추가로 가져옴.
        → 클래스 개요만 나오던 문제 해결
        """
        import psycopg2
        import psycopg2.extras

        seen_ids = {r.chunk_id for r in results}
        extra: list[SearchResult] = []

        # 상위 3개 class 청크의 file_path 추출
        class_files = list({
            r.file_path for r in results[:6]
            if r.chunk_type == "class"
        })[:3]

        if not class_files:
            return []

        try:
            conn = psycopg2.connect(self.vector_store.db_url)
            placeholders = ",".join(["%s"] * len(class_files))
            params: list = class_files[:]
            repo_filter = ""
            if repo_name:
                repo_filter = "AND repo_name = %s"
                params.append(repo_name)

            sql = f"""
                SELECT
                    id, repo_name, file_path, class_name, method_name,
                    chunk_type, source_code, ai_summary
                FROM code_chunks
                WHERE file_path IN ({placeholders})
                  AND chunk_type IN ('method', 'event_handler')
                  {repo_filter}
                ORDER BY
                    CASE chunk_type WHEN 'method' THEN 0 ELSE 1 END,
                    id
                LIMIT 20;
            """
            with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
            conn.close()

            for row in rows:
                if row["id"] in seen_ids:
                    continue
                seen_ids.add(row["id"])
                extra.append(SearchResult(
                    chunk_id=row["id"],
                    repo_name=row["repo_name"],
                    file_path=row["file_path"],
                    class_name=row["class_name"],
                    method_name=row["method_name"],
                    chunk_type=row["chunk_type"],
                    source_code=row["source_code"],
                    ai_summary=row["ai_summary"],
                    similarity=0.0,  # 직접 패치된 항목
                ))
        except Exception as e:
            print(f"[RAGRetriever] 관련 청크 확장 오류: {e}")

        return extra

    def ask(
        self,
        question: str,
        repo_name: Optional[str] = None,
        chunk_type: Optional[str] = None,
    ) -> dict:
        """
        자연어 질문에 대해 RAG 기반 답변을 생성합니다.
        """
        # 1. 멀티쿼리 검색
        results = self.search(
            question,
            repo_name=repo_name,
            chunk_type=chunk_type,
            use_multi_query=True,
        )

        if not results:
            return {
                "question": question,
                "answer": "관련 코드를 찾지 못했습니다. 분석된 소스코드가 DB에 저장되어 있는지 확인해 주세요.",
                "sources": [],
                "context_used": 0,
            }

        # 2. 관련 method/event_handler 청크 자동 추가
        extra = self._fetch_related_chunks(results, repo_name)
        combined = results + extra

        # 3. 컨텍스트 조합 (글자 수 제한)
        context_parts = []
        total_chars = 0
        used_ids: set[int] = set()

        for r in combined:
            if r.chunk_id in used_ids:
                continue
            snippet = self._format_snippet(r)
            if total_chars + len(snippet) > self.MAX_CONTEXT_CHARS:
                break
            context_parts.append(snippet)
            total_chars += len(snippet)
            used_ids.add(r.chunk_id)

        context_text = "\n\n---\n\n".join(context_parts)
        used_count = len(context_parts)

        # 4. Gemini RAG 답변 생성
        answer = self._generate_answer(question, context_text)

        # sources는 원본 검색 결과 기준
        return {
            "question": question,
            "answer": answer,
            "sources": [r.to_dict() for r in results[:used_count]],
            "context_used": used_count,
        }

    # ------------------------------------------------------------------
    # 내부 헬퍼
    # ------------------------------------------------------------------

    def _format_snippet(self, result: SearchResult) -> str:
        """검색 결과를 LLM 컨텍스트용 텍스트로 포맷"""
        lines = [
            f"📁 파일: {result.file_path}",
            f"🔖 유형: {result.chunk_type}",
        ]
        if result.class_name:
            lines.append(f"🏷️  클래스: {result.class_name}")
        if result.method_name:
            lines.append(f"⚙️  메서드: {result.method_name}")
        if result.ai_summary:
            lines.append(f"💡 AI 요약: {result.ai_summary}")
        if result.similarity > 0:
            lines.append(f"🔍 유사도: {result.similarity:.3f}")
        lines.append("")
        lines.append("```csharp")
        code_lines = result.source_code.splitlines()
        if len(code_lines) > 120:
            lines.extend(code_lines[:120])
            lines.append(f"... (이하 {len(code_lines) - 120}줄 생략)")
        else:
            lines.extend(code_lines)
        lines.append("```")
        return "\n".join(lines)

    def _build_prompt(self, question: str, context: str) -> str:
        """스트리밍/일반 답변 공통 프롬프트 생성"""
        return f"""당신은 WinForms C# 코드베이스 전문 분석 AI입니다.
제공된 코드 컨텍스트를 **정확하게 분석**하여 개발자의 질문에 **한국어**로 답변해주세요.

각 코드 청크에는 💡 AI 요약 필드가 있습니다. 이 요약을 적극 활용하되, 실제 소스코드로 교차 검증하세요.

## 개발자 질문
{question}

## 관련 코드 컨텍스트
(class 청크: 클래스 전체 구조 / method 청크: 개별 메서드 / event_handler 청크: UI 이벤트 핸들러)

{context}

## 답변 작성 규칙

1. **정확성 우선**: 제공된 코드와 AI 요약에 명확히 나타난 내용만 답변하세요.
2. **구조화된 답변**:
   - 첫 문단: 핵심 답변을 1-2문장으로 요약
   - 상세 설명: 파일명, 클래스명, 메서드명을 명시하며 구체적으로 설명
   - 코드 예시: 필요시 핵심 코드 라인 인용
   - 관련 항목: 연결된 다른 클래스/메서드가 있다면 언급
3. **코드 분석 시**:
   - 클래스의 역할과 책임을 명확히 설명
   - 메서드의 입력/출력과 주요 로직 설명
   - 이벤트 핸들러는 어떤 UI 이벤트에 반응하는지 명시
   - 데이터 흐름이나 호출 관계가 있다면 설명
4. **불확실한 경우**: "제공된 코드에서는 [특정 부분]만 확인됩니다"라고 명시
5. **가독성**:
   - 마크다운 형식 사용 (코드는 \`\`\`csharp 블록)
   - 중요한 클래스/메서드명은 \`백틱\`으로 강조

답변을 시작하세요:"""

    def _generate_answer(self, question: str, context: str) -> str:
        """Gemini를 이용해 한국어 RAG 답변 생성"""
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            prompt = self._build_prompt(question, context)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text.strip()

        except Exception as e:
            print(f"[RAGRetriever] Gemini 답변 생성 오류: {e}")
            return f"답변 생성 중 오류가 발생했습니다: {e}"