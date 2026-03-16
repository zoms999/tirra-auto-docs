"""
rag_api.py  (v2)
----------
변경사항:
- /api/chat/ask: Mock 제거 → 실제 RAG 호출
- get_retriever(): top_k=12, similarity_threshold=0.2 로 상향
- /api/ask: top_k 기본값 12로 상향
- /api/chat/stream: SSE 스트리밍 답변 엔드포인트 추가
"""

import os
import json as json_lib
import asyncio
import queue
import threading
import subprocess
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request, BackgroundTasks
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv()

_retriever = None
_retriever_error = None


def get_retriever():
    global _retriever, _retriever_error
    if _retriever is None and _retriever_error is None:
        try:
            from src.vector_store.retriever import RAGRetriever
            _retriever = RAGRetriever(
                api_key=os.getenv("GEMINI_API_KEY"),
                top_k=12,                   # ↑ 기존 5 → 12
                similarity_threshold=0.2,   # ↓ 기존 0.25 → 0.2
            )
        except Exception as e:
            _retriever_error = str(e)
            print(f"[RAG API] Retriever 초기화 실패: {e}")
            raise
    if _retriever_error:
        raise Exception(_retriever_error)
    return _retriever


# ------------------------------------------------------------------
# 앱 생명주기
# ------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        get_retriever()
        print("[RAG API] 초기화 완료 ✅")
    except Exception as e:
        print(f"[RAG API] 초기화 경고 (DB 연결 없이 실행됩니다): {e}")
    yield
    if _retriever:
        _retriever.vector_store.close()


# ------------------------------------------------------------------
# FastAPI 앱 설정
# ------------------------------------------------------------------

app = FastAPI(
    title="Tirra RAG API",
    description="WinForms C# 코드베이스 시맨틱 검색 및 AI Q&A API",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------------------------
# 요청 / 응답 모델
# ------------------------------------------------------------------

class AskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)
    repo_name: Optional[str] = Field(None)
    chunk_type: Optional[str] = Field(None)
    top_k: Optional[int] = Field(12, ge=1, le=30)  # ↑ 기본값 12

    class Config:
        json_schema_extra = {
            "example": {
                "question": "로그인 처리하는 폼이 어디 있어?",
                "repo_name": None,
                "chunk_type": None,
                "top_k": 12,
            }
        }


class SourceInfo(BaseModel):
    chunk_id: int
    repo_name: str
    file_path: str
    class_name: Optional[str]
    method_name: Optional[str]
    chunk_type: str
    ai_summary: Optional[str]
    similarity: float


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceInfo]
    context_used: int


class SearchResultItem(BaseModel):
    chunk_id: int
    repo_name: str
    file_path: str
    class_name: Optional[str]
    method_name: Optional[str]
    chunk_type: str
    source_code: str
    ai_summary: Optional[str]
    similarity: float


class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[SearchResultItem]


# ------------------------------------------------------------------
# 시스템 엔드포인트
# ------------------------------------------------------------------

@app.get("/api/health", tags=["System"])
async def health_check():
    try:
        retriever = get_retriever()
        stats = retriever.vector_store.get_stats()
        return {"status": "ok", "db_connected": True, "stats": stats}
    except Exception as e:
        return {"status": "degraded", "db_connected": False, "error": str(e)}


@app.get("/api/stats", tags=["System"])
async def get_stats():
    try:
        retriever = get_retriever()
        return retriever.vector_store.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ------------------------------------------------------------------
# RAG 엔드포인트
# ------------------------------------------------------------------

@app.post("/api/ask", response_model=AskResponse, tags=["RAG"])
async def ask(request: AskRequest):
    """
    자연어 질문 → 멀티쿼리 검색 → 컨텍스트 확장 → Gemini 답변 생성.
    """
    try:
        print(f"[RAG Ask] Q: {request.question[:60]}... | repo: {request.repo_name} | top_k: {request.top_k}")
        retriever = get_retriever()
        retriever.top_k = request.top_k or 12

        result = retriever.ask(
            question=request.question,
            repo_name=request.repo_name,
            chunk_type=request.chunk_type,
        )

        print(f"[RAG Result] sources={len(result['sources'])} context_used={result['context_used']} answer_len={len(result['answer'])}")

        return AskResponse(
            question=result["question"],
            answer=result["answer"],
            sources=[
                SourceInfo(**{k: v for k, v in s.items() if k != "source_code"})
                for s in result["sources"]
            ],
            context_used=result["context_used"],
        )
    except Exception as e:
        print(f"[RAG Error] {e}")
        raise HTTPException(status_code=500, detail=f"RAG 처리 오류: {e}")


@app.get("/api/search", response_model=SearchResponse, tags=["Search"])
async def search(
    q: str = Query(..., min_length=2, max_length=300),
    repo_name: Optional[str] = Query(None),
    chunk_type: Optional[str] = Query(None),
    class_name: Optional[str] = Query(None),
    top_k: int = Query(12, ge=1, le=30),         # ↑ 기본값 12
    threshold: float = Query(0.2, ge=0.0, le=1.0),  # ↓ 기본값 0.2
):
    """시맨틱 검색 (소스코드 포함)."""
    try:
        retriever = get_retriever()
        retriever.top_k = top_k
        retriever.similarity_threshold = threshold

        results = retriever.search(
            query=q,
            repo_name=repo_name,
            chunk_type=chunk_type,
            class_name=class_name,
        )
        return SearchResponse(
            query=q,
            total=len(results),
            results=[SearchResultItem(**r.to_dict()) for r in results],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"검색 오류: {e}")


# ------------------------------------------------------------------
# 채팅 엔드포인트 (실제 RAG 연동 — Mock 제거)
# ------------------------------------------------------------------

@app.post("/api/chat/ask", tags=["Chat"])
async def chat_ask(request: dict):
    """
    채팅 인터페이스용 RAG 답변.
    기존 Mock을 제거하고 실제 /api/ask 로직과 동일하게 처리합니다.
    """
    question = request.get("question", "").strip()
    repo_name = request.get("repo_name") or request.get("repoName")
    chunk_type = request.get("chunk_type") or request.get("chunkType")
    top_k = int(request.get("top_k", 12))

    if not question or len(question) < 2:
        raise HTTPException(status_code=422, detail="question 필드가 비어있습니다.")

    try:
        retriever = get_retriever()
        retriever.top_k = top_k

        result = retriever.ask(
            question=question,
            repo_name=repo_name,
            chunk_type=chunk_type,
        )

        # 프론트엔드 기존 응답 형식 호환
        return {
            "answer": result["answer"],
            "sources": result["sources"],
            "context_used": result["context_used"],
            "question": result["question"],
        }
    except Exception as e:
        print(f"[Chat Ask Error] {e}")
        raise HTTPException(status_code=500, detail=f"RAG 처리 오류: {e}")


@app.post("/api/chat/stream", tags=["Chat"])
async def chat_stream(request: dict):
    """
    채팅 스트리밍 답변 (SSE).
    Gemini generate_content_stream 을 통해 토큰 단위로 반환합니다.
    """
    question = request.get("question", "").strip()
    repo_name = request.get("repo_name") or request.get("repoName")
    chunk_type = request.get("chunk_type") or request.get("chunkType")
    top_k = int(request.get("top_k", 12))

    if not question or len(question) < 2:
        raise HTTPException(status_code=422, detail="question 필드가 비어있습니다.")

    async def event_generator():
        try:
            retriever = get_retriever()
            retriever.top_k = top_k

            # 1. 검색
            results = retriever.search(
                question,
                repo_name=repo_name,
                chunk_type=chunk_type,
                use_multi_query=True,
            )

            if not results:
                payload = json_lib.dumps({
                    "type": "error",
                    "message": "관련 코드를 찾지 못했습니다."
                }, ensure_ascii=False)
                yield f"data: {payload}\n\n"
                return

            # 관련 청크 확장
            extra = retriever._fetch_related_chunks(results, repo_name)
            combined = results + extra

            # 컨텍스트 조합
            context_parts = []
            total_chars = 0
            used_ids: set = set()
            for r in combined:
                if r.chunk_id in used_ids:
                    continue
                snippet = retriever._format_snippet(r)
                if total_chars + len(snippet) > retriever.MAX_CONTEXT_CHARS:
                    break
                context_parts.append(snippet)
                total_chars += len(snippet)
                used_ids.add(r.chunk_id)

            context_text = "\n\n---\n\n".join(context_parts)

            # sources 먼저 전송
            sources_payload = json_lib.dumps({
                "type": "sources",
                "sources": [r.to_dict() for r in results[:len(context_parts)]],
                "context_used": len(context_parts),
            }, ensure_ascii=False)
            yield f"data: {sources_payload}\n\n"

            # 2. Gemini 스트리밍
            from google import genai
            client = genai.Client(api_key=retriever.api_key)
            prompt = retriever._build_prompt(question, context_text)

            async for chunk in await asyncio.to_thread(
                _collect_stream_chunks, client, prompt
            ):
                token_payload = json_lib.dumps({"type": "token", "text": chunk}, ensure_ascii=False)
                yield f"data: {token_payload}\n\n"

            yield f"data: {json_lib.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            err_payload = json_lib.dumps({"type": "error", "message": str(e)}, ensure_ascii=False)
            yield f"data: {err_payload}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


def _collect_stream_chunks(client, prompt: str):
    """동기 Gemini 스트리밍 → 토큰 리스트 반환 (thread에서 실행)"""
    tokens = []
    for chunk in client.models.generate_content_stream(
        model="gemini-2.5-flash",
        contents=prompt,
    ):
        if chunk.text:
            tokens.append(chunk.text)
    return tokens


# ------------------------------------------------------------------
# Repos / Files / Docs / Analysis / Flow 엔드포인트
# (기존 코드 그대로 유지)
# ------------------------------------------------------------------

@app.get("/api/repos", tags=["Repos"])
async def get_repos():
    import glob
    repos_base = os.path.join(os.getcwd(), ".repos")
    repos = []
    if os.path.exists(repos_base):
        for idx, repo_dir in enumerate(os.listdir(repos_base), start=1):
            repo_path = os.path.join(repos_base, repo_dir)
            if not os.path.isdir(repo_path):
                continue
            git_head = os.path.join(repo_path, ".git", "HEAD")
            branch = "main"
            if os.path.exists(git_head):
                try:
                    with open(git_head, "r", encoding="utf-8") as f:
                        head_content = f.read().strip()
                        if head_content.startswith("ref: refs/heads/"):
                            branch = head_content.replace("ref: refs/heads/", "")
                except:
                    pass
            cs_files = []
            forms_count = 0
            exclude_dirs = {"bin", "obj", ".git", "__pycache__", "packages", "Debug", "Release"}
            for root, dirs, files in os.walk(repo_path):
                dirs[:] = [d for d in dirs if d not in exclude_dirs]
                for fname in files:
                    if fname.endswith(".cs") and not fname.lower().endswith(".designer.cs"):
                        cs_files.append(fname)
                    if fname.lower().endswith(".designer.cs"):
                        forms_count += 1
            try:
                mtime = os.path.getmtime(repo_path)
                last_sync = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
            except:
                last_sync = "2026-03-09"
            repos.append({
                "id": idx,
                "name": repo_dir,
                "url": f"local://.repos/{repo_dir}",
                "branch": branch,
                "lastSync": last_sync,
                "files": len(cs_files),
                "forms": forms_count,
            })
    return repos


@app.post("/api/repos", tags=["Repos"])
async def add_repo(request: dict):
    return {"id": 3, **request, "lastSync": "-", "files": 0, "forms": 0}


@app.delete("/api/repos/{id}", tags=["Repos"])
async def delete_repo(id: int):
    return {"status": "ok"}


@app.get("/api/repos/{repo_id}/files", tags=["Repos"])
async def get_repo_files(repo_id: int):
    repo_name_map = {1: "UB4R", 2: "WaterMgmt"}
    repo_name = repo_name_map.get(repo_id)
    base_dir = os.path.join(os.getcwd(), ".repos")
    scan_dirs = [os.path.join(base_dir, repo_name)] if repo_name else [base_dir]
    exclude_dirs = {"bin", "obj", ".git", "__pycache__", "packages", "Debug", "Release"}
    files = []
    for scan_dir in scan_dirs:
        if not os.path.exists(scan_dir):
            continue
        for root, dirs, filenames in os.walk(scan_dir):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for fname in filenames:
                if not fname.endswith(".cs") or fname.lower().endswith(".designer.cs"):
                    continue
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, base_dir).replace("\\", "/")
                files.append({"path": rel_path, "name": fname})
    files.sort(key=lambda x: x["name"].lower())
    if files:
        return {"repo_id": repo_id, "files": files, "source": "filesystem"}
    return {"repo_id": repo_id, "files": [], "source": "empty"}


_analysis_jobs: dict = {}


def _stream_process(job_id: str, process: subprocess.Popen, q: queue.Queue):
    try:
        for raw_line in process.stdout:
            line = raw_line.rstrip("\n")
            if not line:
                continue
            level = "INFO"
            if any(kw in line for kw in ["Error", "ERROR", "Exception", "Traceback", "Failed"]):
                level = "ERROR"
            elif any(kw in line for kw in ["Warning", "WARN", "warn"]):
                level = "WARN"
            q.put({"level": level, "message": line})
        process.wait()
        rc = process.returncode
        q.put({"level": "DONE" if rc == 0 else "ERROR",
               "message": "Analysis Completed" if rc == 0 else f"Analysis exited with code {rc}"})
    except Exception as e:
        q.put({"level": "ERROR", "message": f"Stream error: {e}"})
    finally:
        _analysis_jobs[job_id]["done"] = True


def _start_process(job_id: str, repo_id: int, options: dict):
    import sys
    repos_base = os.path.join(os.getcwd(), ".repos")
    repo_dirs = []
    if os.path.exists(repos_base):
        for idx, repo_dir in enumerate(os.listdir(repos_base), start=1):
            rp = os.path.join(repos_base, repo_dir)
            if os.path.isdir(rp):
                repo_dirs.append((idx, repo_dir, rp))
    repo_name = repo_path = None
    for idx, name, path in repo_dirs:
        if idx == int(repo_id):
            repo_name, repo_path = name, path
            break
    if not repo_path or not os.path.exists(repo_path):
        raise ValueError(f"Repository with id {repo_id} not found in .repos folder")
    cmd = [sys.executable, "-u", "main.py", "--repo-path", repo_path, "--mode", "full"]
    if options and "target_path" in options:
        cmd.extend(["--target-path", str(options["target_path"])])
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", errors="replace")
    q: queue.Queue = queue.Queue()
    _analysis_jobs[job_id] = {"process": process, "queue": q, "done": False}
    threading.Thread(target=_stream_process, args=(job_id, process, q), daemon=True).start()


@app.post("/api/analysis/full", tags=["Analysis"])
async def start_full_analysis(request: dict, background_tasks: BackgroundTasks):
    repo_id = request.get("repo_id", 1)
    options = request.get("options", {})
    job_id = f"job_{repo_id}_{int(asyncio.get_event_loop().time())}"

    def safe_start():
        try:
            _start_process(job_id, repo_id, options)
        except Exception as e:
            q: queue.Queue = queue.Queue()
            _analysis_jobs[job_id] = {"process": None, "queue": q, "done": True}
            q.put({"level": "ERROR", "message": f"분석 시작 실패: {str(e)}"})

    background_tasks.add_task(safe_start)
    return {"job_id": job_id}


@app.delete("/api/analysis/{job_id}", tags=["Analysis"])
async def stop_analysis(job_id: str):
    job = _analysis_jobs.get(job_id)
    if job and job.get("process"):
        try:
            job["process"].terminate()
        except Exception:
            pass
    return {"status": "stopped"}


@app.get("/api/analysis/logs/{job_id}", tags=["Analysis"])
async def analysis_logs(job_id: str, request: Request):
    async def log_generator():
        ts = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        waited = 0.0
        while job_id not in _analysis_jobs and waited < 10:
            await asyncio.sleep(0.3)
            waited += 0.3
        if job_id not in _analysis_jobs:
            yield f"data: {json_lib.dumps({'level': 'ERROR', 'message': 'Job not found', 'timestamp': ts()})}\n\n"
            return
        job = _analysis_jobs[job_id]
        q = job["queue"]
        while True:
            try:
                entry = q.get(timeout=0.2)
                entry["timestamp"] = ts()
                yield f"data: {json_lib.dumps(entry, ensure_ascii=False)}\n\n"
                if entry["level"] in ("DONE", "ERROR") and q.empty() and job.get("done"):
                    break
            except queue.Empty:
                if job.get("done") and q.empty():
                    break
                await asyncio.sleep(0.5)
    return StreamingResponse(log_generator(), media_type="text/event-stream")


@app.get("/api/docs", tags=["Docs"])
async def get_docs(repoId: str = None, search: str = None):
    import re, psycopg2
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise HTTPException(status_code=503, detail="DATABASE_URL 환경 변수가 없습니다.")

    def clean_summary(text: str) -> str:
        if not text:
            return ""
        stripped = text.strip()
        if stripped.startswith("{") or stripped.startswith("["):
            import json as _json
            try:
                obj = _json.loads(stripped)
                if isinstance(obj, dict) and "summary" in obj:
                    text = obj["summary"] or ""
                elif isinstance(obj, list) and obj and isinstance(obj[0], dict) and "summary" in obj[0]:
                    text = obj[0]["summary"] or ""
            except Exception:
                pass
        text = re.sub(r"#{1,6}\s*", "", text)
        text = re.sub(r"\*{1,2}([^*]+)\*{1,2}", r"\1", text)
        text = re.sub(r"`([^`]+)`", r"\1", text)
        text = re.sub(r"\n+", " ", text).strip()
        if len(text) > 150:
            cut = text[:150]
            dot = cut.rfind(".")
            return cut[:dot+1] if dot > 60 else cut + "..."
        return text

    try:
        conn = psycopg2.connect(db_url)
        with conn.cursor() as cur:
            where = "1=1"
            params: list = []
            if repoId:
                repo_map = {"1": "UB4R", "2": "WaterMgmt"}
                rname = repo_map.get(repoId, repoId)
                where += " AND repo_name = %s"
                params.append(rname)
            if search:
                where += " AND (class_name ILIKE %s OR method_name ILIKE %s OR ai_summary ILIKE %s)"
                pat = f"%{search}%"
                params.extend([pat, pat, pat])

            sql = f"""
                WITH base AS (SELECT * FROM code_chunks WHERE {where}),
                agg AS (
                    SELECT
                        file_path, repo_name,
                        MAX(NULLIF(class_name, '')) AS class_name,
                        COUNT(*) FILTER (WHERE chunk_type = 'event_handler') AS event_cnt,
                        COUNT(*) FILTER (WHERE chunk_type IN ('method','event_handler')) AS method_cnt,
                        MAX(created_at) AS last_at
                    FROM base GROUP BY file_path, repo_name
                ),
                class_chunk AS (
                    SELECT DISTINCT ON (file_path, repo_name)
                        id, file_path, repo_name, ai_summary
                    FROM base
                    ORDER BY file_path, repo_name,
                        CASE chunk_type WHEN 'class' THEN 0 ELSE 1 END, created_at DESC
                )
                SELECT
                    cc.id,
                    COALESCE(a.class_name,
                        regexp_replace(regexp_replace(cc.file_path, '^.*[\\\\/]', ''), '\\.cs$', '')) AS name,
                    a.repo_name AS repo,
                    'Class' AS type,
                    COALESCE(cc.ai_summary, '') AS summary,
                    a.method_cnt, a.event_cnt, a.last_at
                FROM agg a
                JOIN class_chunk cc ON cc.file_path = a.file_path AND cc.repo_name = a.repo_name
                ORDER BY a.last_at DESC LIMIT 200
            """
            cur.execute(sql, params)
            rows = cur.fetchall()
        conn.close()

        return [
            {
                "id": r[0],
                "name": r[1],
                "repo": r[2],
                "type": r[3],
                "summary": clean_summary(r[4]),
                "lines": max(1, int(r[5] or 0)),
                "events": int(r[6] or 0),
                "updatedAt": r[7].isoformat() if r[7] else "2026-03-10T00:00:00Z",
            }
            for r in rows
        ]
    except HTTPException:
        raise
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"DB 조회 오류: {e}")


@app.get("/api/docs/{doc_id}", tags=["Docs"])
async def get_doc_detail(doc_id: int):
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise HTTPException(status_code=503, detail="DATABASE_URL 환경 변수가 없습니다.")
    try:
        import psycopg2
        conn = psycopg2.connect(db_url)
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, repo_name, file_path, class_name, method_name,
                       chunk_type, source_code, ai_summary, created_at
                FROM code_chunks WHERE id = %s
            """, (doc_id,))
            row = cur.fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Document not found")
        return {
            "id": row[0], "repo": row[1], "filePath": row[2],
            "className": row[3], "methodName": row[4], "type": row[5],
            "sourceCode": row[6], "summary": row[7],
            "updatedAt": row[8].isoformat() if row[8] else None,
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"상세 조회 오류: {e}")


@app.get("/api/docs/{doc_id}/chunks", tags=["Docs"])
async def get_file_chunks(doc_id: int):
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise HTTPException(status_code=503, detail="DATABASE_URL 환경 변수가 없습니다.")
    try:
        import psycopg2
        conn = psycopg2.connect(db_url)
        with conn.cursor() as cur:
            cur.execute("SELECT file_path, repo_name FROM code_chunks WHERE id = %s", (doc_id,))
            ref = cur.fetchone()
            if not ref:
                raise HTTPException(status_code=404, detail="Document not found")
            file_path, repo_name = ref
            cur.execute("""
                SELECT id,
                    COALESCE(NULLIF(class_name,''), NULLIF(method_name,''), 'Unknown') AS name,
                    chunk_type, class_name, method_name, ai_summary, source_code
                FROM code_chunks
                WHERE file_path = %s AND repo_name = %s
                ORDER BY
                    CASE chunk_type WHEN 'class' THEN 0 WHEN 'method' THEN 1 WHEN 'event_handler' THEN 2 ELSE 3 END,
                    id
            """, (file_path, repo_name))
            rows = cur.fetchall()
        conn.close()
        return {
            "filePath": file_path,
            "repo": repo_name,
            "chunks": [
                {"id": r[0], "name": r[1], "chunkType": r[2],
                 "className": r[3], "methodName": r[4],
                 "summary": r[5] or "", "sourceCode": r[6] or ""}
                for r in rows
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"청크 조회 오류: {e}")


@app.get("/api/flow/{repo_id}", tags=["Flow"])
async def get_flow(repo_id: str):
    import re, psycopg2
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise HTTPException(status_code=503, detail="DATABASE_URL 환경 변수가 없습니다.")
    repo_name_map = {"1": "UB4R", "2": "WaterMgmt"}
    repo_name = repo_name_map.get(str(repo_id), repo_id)
    try:
        conn = psycopg2.connect(db_url)
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT COALESCE(NULLIF(class_name,''),
                    regexp_replace(regexp_replace(file_path, '^.*[\\\\/]', ''), '\\.cs$', '')) AS form_name, file_path
                FROM code_chunks WHERE repo_name = %s AND is_winforms_form = true ORDER BY form_name;
            """, (repo_name,))
            form_rows = cur.fetchall()
            cur.execute("""
                SELECT COALESCE(NULLIF(class_name,''),
                    regexp_replace(regexp_replace(file_path, '^.*[\\\\/]', ''), '\\.cs$', '')) AS caller_name, source_code
                FROM code_chunks WHERE repo_name = %s AND source_code IS NOT NULL;
            """, (repo_name,))
            chunk_rows = cur.fetchall()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB 조회 오류: {e}")

    form_names = [row[0] for row in form_rows if row[0]]
    form_set = set(form_names)
    edges_set: set = set()
    for caller_name, source_code in chunk_rows:
        if not caller_name or not source_code:
            continue
        for target in form_names:
            if caller_name == target:
                continue
            if (re.search(rf'\bnew\s+{re.escape(target)}\s*[(\[]', source_code) or
                    re.search(rf'\b{re.escape(target)}\.Show\b', source_code) or
                    re.search(rf'\b{re.escape(target)}\.ShowDialog\b', source_code)):
                edges_set.add((caller_name, target))

    cols = max(1, int(len(form_names) ** 0.5) + 1)
    nodes = []
    for idx, name in enumerate(form_names):
        has_edges = any(name in (src, tgt) for src, tgt in edges_set)
        nodes.append({
            "id": name, "type": "default", "data": {"label": name},
            "position": {"x": (idx % cols) * 240, "y": (idx // cols) * 140},
            "style": {
                "background": "#1d2535" if has_edges else "#111318",
                "border": "1px solid #3b82f6" if has_edges else "1px solid #1e2330",
                "borderRadius": "8px",
                "color": "#93c5fd" if has_edges else "#64748b",
                "fontSize": "12px", "padding": "8px 14px",
            },
        })
    edges = [
        {"id": f"{src}->{tgt}", "source": src, "target": tgt, "animated": True,
         "style": {"stroke": "#3b82f6", "strokeWidth": 1.5},
         "markerEnd": {"type": "arrowclosed", "color": "#3b82f6"}}
        for src, tgt in edges_set
    ]
    mermaid_lines = ["graph TD"]
    for name in form_names:
        safe = name.replace(" ", "_")
        mermaid_lines.append(f"    {safe}[{name}]")
    for src, tgt in edges_set:
        mermaid_lines.append(f"    {src.replace(' ','_')} --> {tgt.replace(' ','_')}")
    return {
        "nodes": nodes, "edges": edges,
        "mermaidRaw": "\n".join(mermaid_lines),
        "stats": {"formCount": len(form_names), "edgeCount": len(edges_set), "repoName": repo_name},
    }