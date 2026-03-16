"""
성능 모니터링 테스트 스크립트
"""

from src.monitoring.performance_monitor import PerformanceMonitor
from src.monitoring.dashboard_generator import DashboardGenerator
import time
import random


def test_performance_monitor():
    """성능 모니터 테스트"""
    
    print("=" * 80)
    print("성능 모니터링 테스트")
    print("=" * 80)
    
    # 모니터 초기화
    monitor = PerformanceMonitor(output_dir="./monitoring")
    
    # 파일 통계 설정
    monitor.session_metrics.total_files = 10
    monitor.session_metrics.designer_files = 3
    monitor.session_metrics.regular_files = 7
    
    # 가상 청크 데이터 생성
    chunk_types = ['class', 'method', 'event_handler', 'designer_init', 'designer_controls']
    
    print("\n가상 청크 분석 시뮬레이션...")
    
    for i in range(50):
        chunk_type = random.choice(chunk_types)
        chunk_name = f"TestChunk_{i}"
        
        # 랜덤 메트릭
        source_length = random.randint(100, 2000)
        context_length = random.randint(0, 500) if chunk_type == 'event_handler' else 0
        parse_time = random.uniform(10, 100)
        analysis_time = random.uniform(500, 3000)
        cache_hit = random.random() < 0.4  # 40% 캐시 히트
        analysis_success = random.random() < 0.95  # 95% 성공률
        has_designer = chunk_type == 'event_handler' and random.random() < 0.5
        
        monitor.record_chunk_metrics(
            chunk_name=chunk_name,
            chunk_type=chunk_type,
            file_path=f"Test/File{i % 5}.cs",
            source_code_length=source_length,
            context_length=context_length,
            parse_time_ms=parse_time,
            analysis_time_ms=analysis_time,
            cache_hit=cache_hit,
            analysis_success=analysis_success,
            has_designer_context=has_designer,
            designer_chunks_count=2 if has_designer else 0,
            error_message="Test error" if not analysis_success else None
        )
        
        if i % 10 == 0:
            print(f"  처리 중... {i + 1}/50")
        
        time.sleep(0.05)  # 시뮬레이션 딜레이
    
    print("\n세션 종료 및 메트릭 계산...")
    monitor.finalize_session()
    
    print("\n" + "=" * 80)
    print("리포트 생성")
    print("=" * 80)
    
    # 리포트 출력
    monitor.print_summary()
    
    # 파일 저장
    report_path, json_path = monitor.save_report()
    
    print("\n" + "=" * 80)
    print("대시보드 생성")
    print("=" * 80)
    
    # 대시보드 생성
    dashboard = DashboardGenerator(json_path)
    dashboard_path = f"./monitoring/dashboard_{monitor.session_id}.html"
    dashboard.generate_html(dashboard_path)
    
    print("\n✅ 테스트 완료!")
    print(f"\n생성된 파일:")
    print(f"  - 텍스트 리포트: {report_path}")
    print(f"  - JSON 메트릭: {json_path}")
    print(f"  - HTML 대시보드: {dashboard_path}")
    print(f"\n🌐 브라우저에서 대시보드를 열어보세요:")
    print(f"   {dashboard_path}")


if __name__ == "__main__":
    test_performance_monitor()
