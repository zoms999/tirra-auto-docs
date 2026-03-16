import os
import argparse
from dotenv import load_dotenv

from src.ingestion.git_client import GitClient
from src.ingestion.file_filter import FileFilter
from src.parser.csharp_parser import CSharpParser
from src.parser.designer_parser import DesignerParser
from src.parser.winforms_detector import WinFormsDetector
from src.ai_engine.gemini_client import GeminiClient
from src.ai_engine.embedding_client import EmbeddingClient
from src.ai_engine.cache import Cache
from src.generator.markdown_gen import MarkdownGenerator
from src.generator.mermaid_gen import MermaidGenerator
from src.generator.xml_injector import XmlCommentInjector
from src.monitoring.performance_monitor import PerformanceMonitor
from src.monitoring.dashboard_generator import DashboardGenerator
import time

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Tirra Auto-Docs MVP")
    parser.add_argument("--repo-url", type=str, help="Repository URL to analyze")
    parser.add_argument("--repo-path", type=str, help="Local repository path to analyze (alternative to --repo-url)")
    parser.add_argument("--output-dir", type=str, default="./docs", help="Output directory for markdown docs")
    parser.add_argument("--mode", type=str, choices=["full", "incremental", "xml-only", "search", "api-server"], default="full", help="Analysis mode (search: 시맨틱 검색 CLI, api-server: FastAPI 기동)")
    parser.add_argument("--query", type=str, default=None, help="검색 모드 질의문 (--mode search와 함께 사용)")
    parser.add_argument("--api-host", type=str, default="0.0.0.0", help="API 서버 호스트 (기본: 0.0.0.0)")
    parser.add_argument("--api-port", type=int, default=8000, help="API 서버 포트 (기본: 8000)")
    parser.add_argument("--dry-run", action="store_true", help="Dry run mode for XML generation without changing files")
    parser.add_argument("--target-path", type=str, default=None, help="Filter files to only those containing this path (e.g., 'DBWorker' or 'AboutBox.cs')")
    
    args = parser.parse_args()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY environment variable not set. Please modify .env")
        return

    print(f"Starting Tirra Auto-Docs MVP pipeline in [{args.mode}] mode.")
    
    # Init components
    git_client = GitClient(clone_dir="./.repos")
    csharp_parser = CSharpParser()
    designer_parser = DesignerParser()
    winforms_detector = WinFormsDetector()
    gemini_client = GeminiClient(api_key=api_key)
    embedding_client = EmbeddingClient(api_key=api_key)
    cache = Cache()
    markdown_gen = MarkdownGenerator(output_dir=args.output_dir)
    mermaid_gen = MermaidGenerator(output_dir=args.output_dir)
    xml_injector = XmlCommentInjector(dry_run=args.dry_run)
    
    # 성능 모니터링 초기화
    monitor = PerformanceMonitor(output_dir="./monitoring")

    # 1. Ingestion
    if args.repo_path:
        # Use local repository path directly
        repo_path = os.path.abspath(args.repo_path)
        if not os.path.exists(repo_path):
            print(f"Error: Local repository path does not exist: {repo_path}")
            return
        print(f"Using local repository at {repo_path}")
        try:
            repo = git.Repo(repo_path)
        except:
            print(f"Warning: {repo_path} is not a git repository, proceeding anyway...")
            repo = None
    elif args.repo_url:
        repo = git_client.clone_or_pull(args.repo_url)
        repo_path = repo.working_dir
    else:
        print("Error: Either --repo-url or --repo-path is required")
        return
    
    print(f"Repository ready at {repo_path}")
    
    # Collect files to analyze using FileFilter
    changed_files = []
    if args.mode in ["full", "xml-only"]:
        print("Scanning for C# files...")
        changed_files = FileFilter.scan_directory(repo_path, args.target_path)
        print(f"Found {len(changed_files)} files after filtering (excluded bin/, obj/, etc.)")
        print(f"Note: Designer.cs files are now included for UI structure analysis")
        
        # 파일 통계 기록
        monitor.session_metrics.total_files = len(changed_files)
        monitor.session_metrics.designer_files = sum(1 for f in changed_files if FileFilter.is_designer_file(f))
        monitor.session_metrics.regular_files = monitor.session_metrics.total_files - monitor.session_metrics.designer_files
        
    elif args.mode == "incremental":
        # In a real scenario, compare 'HEAD' with the last commit where analysis succeeded
        print("Incremental mode selected. (Mocking list of changed files...)")
        changed_files = [] # e.g. git_client.get_changed_files(repo, "last-run-hash", "HEAD")
        
    print(f"Found {len(changed_files)} files to process.")

    all_chunks = []
    all_ai_results = {}

    # 2. Parsing & Transformation
    for file_path in changed_files:
        print(f"Parsing: {file_path}")
        parse_start = time.time()
        
        try:
            with open(file_path, "rb") as f:
                source_code = f.read()
            
            # Designer.cs 파일은 특별 처리
            if FileFilter.is_designer_file(file_path):
                print(f"  -> Designer file detected, extracting UI structure...")
                chunks = designer_parser.parse_designer_file(file_path, source_code)
            else:
                chunks = csharp_parser.parse_file(file_path, source_code)
                chunks = winforms_detector.enhance_chunks(chunks)
            
            parse_time = (time.time() - parse_start) * 1000
            
            # 각 청크에 파싱 시간 기록
            for chunk in chunks:
                chunk.parse_time_ms = parse_time / len(chunks) if chunks else 0
            
            all_chunks.extend(chunks)
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")

    # 3. AI Analysis
    repo_name = os.path.basename(repo_path) if repo_path else "unknown"
    
    # Designer 정보를 파일별로 그룹화
    designer_context = {}
    for chunk in all_chunks:
        if chunk.chunk_type in ['designer_init', 'designer_controls', 'designer_events']:
            file_key = chunk.file_path.replace('[Designer]', '')
            if file_key not in designer_context:
                designer_context[file_key] = []
            designer_context[file_key].append(chunk)
    
    for chunk in all_chunks:
        analysis_start = time.time()
        
        # Check cache
        cached_result = cache.get_cached_analysis(chunk.code_hash)
        cache_hit = cached_result is not None
        
        if cached_result:
            print(f"Cache hit for chunk: {chunk.name}")
            all_ai_results[chunk.code_hash] = cached_result
            analysis_time = (time.time() - analysis_start) * 1000
            
            # 캐시 히트 메트릭 기록
            monitor.record_chunk_metrics(
                chunk_name=chunk.name,
                chunk_type=chunk.chunk_type,
                file_path=chunk.file_path,
                source_code_length=len(chunk.source_code),
                context_length=0,
                parse_time_ms=getattr(chunk, 'parse_time_ms', 0),
                analysis_time_ms=analysis_time,
                cache_hit=True,
                analysis_success=True
            )
        else:
            print(f"Requesting AI analysis for chunk: {chunk.name}")
            # Designer 청크는 AI 분석 대신 구조 정보로만 활용
            if chunk.chunk_type in ['designer_init', 'designer_controls', 'designer_events']:
                print(f"  -> Designer chunk, skipping AI analysis (used for context only)")
                continue
            
            # 일반 청크만 AI 분석
            if chunk.chunk_type in ['event_handler', 'class', 'method']:
                # 이벤트 핸들러의 경우 Designer 컨텍스트 추가
                context_chunks = []
                context_length = 0
                has_designer_context = False
                
                if chunk.is_event_handler and chunk.file_path in designer_context:
                    context_chunks = designer_context[chunk.file_path]
                    context_length = sum(len(c.source_code) for c in context_chunks)
                    has_designer_context = True
                    print(f"  -> Adding Designer context for event handler analysis")
                
                try:
                    result = gemini_client.analyze_chunk(chunk, context_chunks)
                    all_ai_results[chunk.code_hash] = result
                    cache.set_cached_analysis(chunk.code_hash, result)
                    
                    analysis_time = (time.time() - analysis_start) * 1000
                    analysis_success = 'error' not in result
                    error_msg = result.get('error') if not analysis_success else None
                    
                except Exception as e:
                    analysis_time = (time.time() - analysis_start) * 1000
                    analysis_success = False
                    error_msg = str(e)
                    result = {"summary": "Analysis failed", "error": str(e)}
                    all_ai_results[chunk.code_hash] = result
                
                # 메트릭 기록
                monitor.record_chunk_metrics(
                    chunk_name=chunk.name,
                    chunk_type=chunk.chunk_type,
                    file_path=chunk.file_path,
                    source_code_length=len(chunk.source_code),
                    context_length=context_length,
                    parse_time_ms=getattr(chunk, 'parse_time_ms', 0),
                    analysis_time_ms=analysis_time,
                    cache_hit=False,
                    analysis_success=analysis_success,
                    has_designer_context=has_designer_context,
                    designer_chunks_count=len(context_chunks),
                    error_message=error_msg
                )

        # Save to the actual code_chunks table for PostgreSQL embeddings
        if chunk.chunk_type in ['event_handler', 'class', 'method']:
            if chunk.code_hash in all_ai_results:
                try:
                    result = all_ai_results[chunk.code_hash]
                    
                    # Generate embedding for vector search
                    # Combine summary and source code for rich context
                    summary = result.get('summary', '')
                    embed_text = f"Summary: {summary}\n\nCode:\n{chunk.source_code}"
                    
                    print(f"Generating embedding for chunk: {chunk.name}")
                    embedding = embedding_client.generate_embedding(embed_text)
                    
                    if embedding:
                        print(f"Successfully generated embedding for chunk: {chunk.name} (length: {len(embedding)})")
                    else:
                        print(f"Failed to generate embedding for chunk: {chunk.name}")
                        
                    cache.save_to_code_chunks(repo_name, chunk, result, embedding)
                except Exception as e:
                    print(f"Error saving to code_chunks for {chunk.name}: {e}")

    # 4. Artifact Generation
    if args.mode in ["full", "incremental"]:
        # Group chunks by form
        form_chunks = {}
        for chunk in all_chunks:
            # Simple heuristic
            parent_form = os.path.basename(chunk.file_path).replace('.cs', '')
            if parent_form not in form_chunks:
                form_chunks[parent_form] = []
            form_chunks[parent_form].append(chunk)
            
        for form_name, chunks in form_chunks.items():
            print(f"Generating markdown for form: {form_name}")
            markdown_gen.generate_form_md(form_name, chunks, all_ai_results)
            
        print("Generating Mermaid flowchart...")
        mermaid_gen.generate_flowchart(all_chunks, all_ai_results)
        
    if args.mode in ["full", "xml-only"]:
        for file_path in changed_files:
            file_chunks = [c for c in all_chunks if c.file_path == file_path]
            if file_chunks:
                print(f"Injecting XML comments into {file_path}")
                xml_injector.inject_comments(file_path, file_chunks, all_ai_results)

    if args.mode not in ["search", "api-server"]:
        print("Pipeline execution completed.")
    
    # 성능 모니터링 종료 및 리포트 생성
    print("\n" + "=" * 80)
    print("성능 모니터링 결과 생성 중...")
    print("=" * 80)
    
    monitor.finalize_session()
    monitor.print_summary()
    report_path, json_path = monitor.save_report()
    
    # HTML 대시보드 생성
    try:
        dashboard = DashboardGenerator(json_path)
        dashboard_path = os.path.join("./monitoring", f"dashboard_{monitor.session_id}.html")
        dashboard.generate_html(dashboard_path)
        print(f"\n🌐 대시보드를 브라우저에서 열어보세요: {dashboard_path}")
    except Exception as e:
        print(f"대시보드 생성 실패: {e}")

def run_search_mode(args, api_key: str):
    """시맨틱 검색 CLI 모드"""
    from src.vector_store.retriever import RAGRetriever

    retriever = RAGRetriever(api_key=api_key, top_k=5, similarity_threshold=0.25)

    query = args.query
    if not query:
        print("\n🔍 Tirra 시맨틱 검색 (종료: exit)")
        print("─" * 50)
        while True:
            try:
                query = input("\n질문> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n검색 종료")
                break
            if query.lower() in ("exit", "quit", "q"):
                break
            if not query:
                continue
            print("\n⏳ 검색 중...")
            result = retriever.ask(query, repo_name=args.repo_url)
            print("\n" + "=" * 60)
            print(f"💬 질문: {result['question']}")
            print("─" * 60)
            print(f"🤖 답변:\n{result['answer']}")
            if result["sources"]:
                print("\n📂 관련 코드 ({} 건):".format(len(result["sources"])))
                for i, src in enumerate(result["sources"], 1):
                    print(f"  [{i}] {src['file_path']} | {src['chunk_type']} | 유사도 {src['similarity']:.3f}")
                    if src.get("ai_summary"):
                        print(f"      💡 {src['ai_summary']}")
            print("=" * 60)
    else:
        # 단일 질의 실행
        result = retriever.ask(query)
        print(f"\n🤖 {result['answer']}")
        if result["sources"]:
            print(f"\n📂 관련 코드 ({len(result['sources'])}건)")
            for i, src in enumerate(result["sources"], 1):
                print(f"  [{i}] {src['file_path']} | 유사도 {src['similarity']:.3f}")


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Tirra Auto-Docs MVP")
    parser.add_argument("--repo-url", type=str, help="Repository URL to analyze")
    parser.add_argument("--repo-path", type=str, help="Local repository path to analyze")
    parser.add_argument("--output-dir", type=str, default="./docs", help="Output directory for markdown docs")
    parser.add_argument("--mode", type=str,
        choices=["full", "incremental", "xml-only", "search", "api-server"],
        default="full", help="Analysis mode")
    parser.add_argument("--dry-run", action="store_true", help="Dry run mode for XML generation")
    parser.add_argument("--target-path", type=str, default=None, help="Filter files by path")
    parser.add_argument("--query", type=str, default=None, help="검색 질의 (--mode search)")
    parser.add_argument("--api-host", type=str, default="0.0.0.0", help="API 서버 호스트")
    parser.add_argument("--api-port", type=int, default=8000, help="API 서버 포트")

    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY environment variable not set. Please modify .env")
        return

    # ── 검색 모드 ──────────────────────────────────────────
    if args.mode == "search":
        run_search_mode(args, api_key)
        return

    # ── API 서버 모드 ───────────────────────────────────────
    if args.mode == "api-server":
        import uvicorn
        print(f"🚀 Tirra RAG API 서버 시작: http://{args.api_host}:{args.api_port}")
        print(f"   Swagger UI: http://localhost:{args.api_port}/docs")
        uvicorn.run(
            "src.api.rag_api:app",
            host=args.api_host,
            port=args.api_port,
            reload=True,
        )
        return

    # ── 기존 분석 파이프라인 ────────────────────────────────
    print(f"Starting Tirra Auto-Docs MVP pipeline in [{args.mode}] mode.")

    # Init components
    import git
    git_client = GitClient(clone_dir="./.repos")
    csharp_parser = CSharpParser()
    designer_parser = DesignerParser()
    winforms_detector = WinFormsDetector()
    gemini_client = GeminiClient(api_key=api_key)
    embedding_client = EmbeddingClient(api_key=api_key)
    cache = Cache()
    markdown_gen = MarkdownGenerator(output_dir=args.output_dir)
    mermaid_gen = MermaidGenerator(output_dir=args.output_dir)
    xml_injector = XmlCommentInjector(dry_run=args.dry_run)
    monitor = PerformanceMonitor(output_dir="./monitoring")

    # 1. Ingestion
    if args.repo_path:
        repo_path = os.path.abspath(args.repo_path)
        if not os.path.exists(repo_path):
            print(f"Error: Local repository path does not exist: {repo_path}")
            return
        print(f"Using local repository at {repo_path}")
        try:
            repo = git.Repo(repo_path)
        except:
            print(f"Warning: {repo_path} is not a git repository, proceeding anyway...")
            repo = None
    elif args.repo_url:
        repo = git_client.clone_or_pull(args.repo_url)
        repo_path = repo.working_dir
    else:
        print("Error: Either --repo-url or --repo-path is required")
        return

    print(f"Repository ready at {repo_path}")

    changed_files = []
    if args.mode in ["full", "xml-only"]:
        print("Scanning for C# files...")
        changed_files = FileFilter.scan_directory(repo_path, args.target_path)
        print(f"Found {len(changed_files)} files after filtering")
        print(f"Note: Designer.cs files are now included for UI structure analysis")
        monitor.session_metrics.total_files = len(changed_files)
        monitor.session_metrics.designer_files = sum(1 for f in changed_files if FileFilter.is_designer_file(f))
        monitor.session_metrics.regular_files = monitor.session_metrics.total_files - monitor.session_metrics.designer_files
    elif args.mode == "incremental":
        print("Incremental mode selected.")
        changed_files = []

    print(f"Found {len(changed_files)} files to process.")

    all_chunks = []
    all_ai_results = {}

    # 2. Parsing & Transformation
    for file_path in changed_files:
        print(f"Parsing: {file_path}")
        parse_start = time.time()
        try:
            with open(file_path, "rb") as f:
                source_code = f.read()
            if FileFilter.is_designer_file(file_path):
                print(f"  -> Designer file detected, extracting UI structure...")
                chunks = designer_parser.parse_designer_file(file_path, source_code)
            else:
                chunks = csharp_parser.parse_file(file_path, source_code)
                chunks = winforms_detector.enhance_chunks(chunks)
            parse_time = (time.time() - parse_start) * 1000
            for chunk in chunks:
                chunk.parse_time_ms = parse_time / len(chunks) if chunks else 0
            all_chunks.extend(chunks)
        except Exception as e:
            print(f"Error parsing {file_path}: {e}")

    # 3. AI Analysis
    repo_name = os.path.basename(repo_path) if repo_path else "unknown"
    designer_context = {}
    for chunk in all_chunks:
        if chunk.chunk_type in ['designer_init', 'designer_controls', 'designer_events']:
            file_key = chunk.file_path.replace('[Designer]', '')
            if file_key not in designer_context:
                designer_context[file_key] = []
            designer_context[file_key].append(chunk)

    for chunk in all_chunks:
        analysis_start = time.time()
        cached_result = cache.get_cached_analysis(chunk.code_hash)
        cache_hit = cached_result is not None
        if cached_result:
            print(f"Cache hit for chunk: {chunk.name}")
            all_ai_results[chunk.code_hash] = cached_result
            analysis_time = (time.time() - analysis_start) * 1000
            monitor.record_chunk_metrics(
                chunk_name=chunk.name, chunk_type=chunk.chunk_type,
                file_path=chunk.file_path, source_code_length=len(chunk.source_code),
                context_length=0, parse_time_ms=getattr(chunk, 'parse_time_ms', 0),
                analysis_time_ms=analysis_time, cache_hit=True, analysis_success=True
            )
        else:
            print(f"Requesting AI analysis for chunk: {chunk.name}")
            if chunk.chunk_type in ['designer_init', 'designer_controls', 'designer_events']:
                print(f"  -> Designer chunk, skipping AI analysis")
                continue
            if chunk.chunk_type in ['event_handler', 'class', 'method']:
                context_chunks = []
                context_length = 0
                has_designer_context = False
                if chunk.is_event_handler and chunk.file_path in designer_context:
                    context_chunks = designer_context[chunk.file_path]
                    context_length = sum(len(c.source_code) for c in context_chunks)
                    has_designer_context = True
                    print(f"  -> Adding Designer context for event handler analysis")
                try:
                    result = gemini_client.analyze_chunk(chunk, context_chunks)
                    all_ai_results[chunk.code_hash] = result
                    cache.set_cached_analysis(chunk.code_hash, result)
                    analysis_time = (time.time() - analysis_start) * 1000
                    analysis_success = 'error' not in result
                    error_msg = result.get('error') if not analysis_success else None
                except Exception as e:
                    analysis_time = (time.time() - analysis_start) * 1000
                    analysis_success = False
                    error_msg = str(e)
                    result = {"summary": "Analysis failed", "error": str(e)}
                    all_ai_results[chunk.code_hash] = result
                monitor.record_chunk_metrics(
                    chunk_name=chunk.name, chunk_type=chunk.chunk_type,
                    file_path=chunk.file_path, source_code_length=len(chunk.source_code),
                    context_length=context_length, parse_time_ms=getattr(chunk, 'parse_time_ms', 0),
                    analysis_time_ms=analysis_time, cache_hit=False, analysis_success=analysis_success,
                    has_designer_context=has_designer_context,
                    designer_chunks_count=len(context_chunks), error_message=error_msg
                )

        if chunk.chunk_type in ['event_handler', 'class', 'method']:
            if chunk.code_hash in all_ai_results:
                try:
                    result = all_ai_results[chunk.code_hash]
                    summary = result.get('summary', '')
                    embed_text = f"Summary: {summary}\n\nCode:\n{chunk.source_code}"
                    print(f"Generating embedding for chunk: {chunk.name}")
                    embedding = embedding_client.generate_embedding(embed_text)
                    if embedding:
                        print(f"Successfully generated embedding for chunk: {chunk.name} (length: {len(embedding)})")
                    else:
                        print(f"Failed to generate embedding for chunk: {chunk.name}")
                    cache.save_to_code_chunks(repo_name, chunk, result, embedding)
                except Exception as e:
                    print(f"Error saving to code_chunks for {chunk.name}: {e}")

    # 4. Artifact Generation
    if args.mode in ["full", "incremental"]:
        form_chunks = {}
        for chunk in all_chunks:
            parent_form = os.path.basename(chunk.file_path).replace('.cs', '')
            if parent_form not in form_chunks:
                form_chunks[parent_form] = []
            form_chunks[parent_form].append(chunk)
        for form_name, chunks in form_chunks.items():
            print(f"Generating markdown for form: {form_name}")
            markdown_gen.generate_form_md(form_name, chunks, all_ai_results)
        print("Generating Mermaid flowchart...")
        mermaid_gen.generate_flowchart(all_chunks, all_ai_results)

    if args.mode in ["full", "xml-only"]:
        for file_path in changed_files:
            file_chunks = [c for c in all_chunks if c.file_path == file_path]
            if file_chunks:
                print(f"Injecting XML comments into {file_path}")
                xml_injector.inject_comments(file_path, file_chunks, all_ai_results)

    print("Pipeline execution completed.")

    print("\n" + "=" * 80)
    print("성능 모니터링 결과 생성 중...")
    print("=" * 80)
    monitor.finalize_session()
    monitor.print_summary()
    report_path, json_path = monitor.save_report()

    try:
        dashboard = DashboardGenerator(json_path)
        dashboard_path = os.path.join("./monitoring", f"dashboard_{monitor.session_id}.html")
        dashboard.generate_html(dashboard_path)
        print(f"\n🌐 대시보드를 브라우저에서 열어보세요: {dashboard_path}")
    except Exception as e:
        print(f"대시보드 생성 실패: {e}")


if __name__ == "__main__":
    main()
