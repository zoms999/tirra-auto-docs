#!/usr/bin/env python3
"""
성능 모니터링 CLI 도구

사용법:
  python monitoring_cli.py list                    # 모든 세션 목록
  python monitoring_cli.py show <session_id>       # 특정 세션 상세 보기
  python monitoring_cli.py compare <id1> <id2>     # 두 세션 비교
  python monitoring_cli.py dashboard [session_id]  # 대시보드 생성
"""

import os
import json
import argparse
from datetime import datetime
from src.monitoring.dashboard_generator import DashboardGenerator


def list_sessions(monitoring_dir: str = "./monitoring"):
    """모든 세션 목록 출력"""
    
    metrics_files = sorted([
        f for f in os.listdir(monitoring_dir)
        if f.startswith('metrics_') and f.endswith('.json')
    ], reverse=True)
    
    if not metrics_files:
        print("세션이 없습니다.")
        return
    
    print("\n" + "=" * 100)
    print(f"{'세션 ID':<20} {'시작 시간':<25} {'청크':<8} {'토큰':<12} {'성공률':<10} {'캐시율':<10}")
    print("=" * 100)
    
    for filename in metrics_files:
        filepath = os.path.join(monitoring_dir, filename)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            session = data['session']
        
        print(f"{session['session_id']:<20} "
              f"{session['start_time']:<25} "
              f"{session['total_chunks']:<8} "
              f"{session['total_tokens']:<12,} "
              f"{session['success_rate']:<9.1f}% "
              f"{session['cache_hit_rate']:<9.1f}%")
    
    print("=" * 100)
    print(f"\n총 {len(metrics_files)}개 세션")


def show_session(session_id: str, monitoring_dir: str = "./monitoring"):
    """특정 세션 상세 정보 출력"""
    
    filepath = os.path.join(monitoring_dir, f"metrics_{session_id}.json")
    
    if not os.path.exists(filepath):
        print(f"세션을 찾을 수 없습니다: {session_id}")
        return
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    session = data['session']
    chunks = data['chunks']
    
    print("\n" + "=" * 80)
    print(f"세션 상세 정보: {session_id}")
    print("=" * 80)
    
    print(f"\n⏰ 시간 정보")
    print(f"  시작: {session['start_time']}")
    print(f"  종료: {session['end_time']}")
    print(f"  소요: {session['total_duration_ms'] / 1000:.2f}초")
    
    print(f"\n📊 청크 통계")
    print(f"  총 청크: {session['total_chunks']}")
    print(f"  - 클래스: {session['class_chunks']}")
    print(f"  - 메서드: {session['method_chunks']}")
    print(f"  - 이벤트 핸들러: {session['event_handler_chunks']}")
    print(f"  - Designer: {session['designer_chunks']}")
    
    print(f"\n🎯 토큰 사용량")
    print(f"  입력: {session['total_input_tokens']:,}")
    print(f"  출력: {session['total_output_tokens']:,}")
    print(f"  총합: {session['total_tokens']:,}")
    
    input_cost = session['total_input_tokens'] * 0.000075 / 1000
    output_cost = session['total_output_tokens'] * 0.0003 / 1000
    total_cost = input_cost + output_cost
    
    print(f"\n💰 예상 비용 (Gemini 2.5 Flash)")
    print(f"  입력: ${input_cost:.4f}")
    print(f"  출력: ${output_cost:.4f}")
    print(f"  총합: ${total_cost:.4f}")
    
    print(f"\n💾 캐시 효율")
    print(f"  히트: {session['cache_hits']}")
    print(f"  미스: {session['cache_misses']}")
    print(f"  히트율: {session['cache_hit_rate']:.1f}%")
    
    print(f"\n✅ 분석 성공률")
    print(f"  성공: {session['successful_analyses']}")
    print(f"  실패: {session['failed_analyses']}")
    print(f"  성공률: {session['success_rate']:.1f}%")
    
    if session['designer_token_saved'] > 0:
        print(f"\n🎨 Designer 최적화")
        print(f"  절약 토큰: {session['designer_token_saved']:,}")
        print(f"  절약률: {session['designer_token_saved_percentage']:.1f}%")
    
    # 실패한 청크 표시
    failed_chunks = [c for c in chunks if not c['analysis_success']]
    if failed_chunks:
        print(f"\n❌ 실패한 분석 ({len(failed_chunks)}개)")
        for chunk in failed_chunks[:5]:
            print(f"  - {chunk['chunk_name']} ({chunk['chunk_type']})")
            if chunk['error_message']:
                print(f"    오류: {chunk['error_message']}")
        if len(failed_chunks) > 5:
            print(f"  ... 외 {len(failed_chunks) - 5}개")
    
    print("\n" + "=" * 80)


def compare_sessions(session_id1: str, session_id2: str, monitoring_dir: str = "./monitoring"):
    """두 세션 비교"""
    
    filepath1 = os.path.join(monitoring_dir, f"metrics_{session_id1}.json")
    filepath2 = os.path.join(monitoring_dir, f"metrics_{session_id2}.json")
    
    if not os.path.exists(filepath1):
        print(f"세션을 찾을 수 없습니다: {session_id1}")
        return
    
    if not os.path.exists(filepath2):
        print(f"세션을 찾을 수 없습니다: {session_id2}")
        return
    
    with open(filepath1, 'r', encoding='utf-8') as f:
        data1 = json.load(f)
    
    with open(filepath2, 'r', encoding='utf-8') as f:
        data2 = json.load(f)
    
    s1 = data1['session']
    s2 = data2['session']
    
    print("\n" + "=" * 100)
    print(f"세션 비교: {session_id1} vs {session_id2}")
    print("=" * 100)
    
    def compare_metric(name, val1, val2, unit="", reverse=False):
        """메트릭 비교 출력"""
        diff = val2 - val1
        diff_pct = (diff / val1 * 100) if val1 > 0 else 0
        
        # reverse=True면 감소가 좋은 것 (예: 토큰 사용량)
        is_better = (diff < 0) if reverse else (diff > 0)
        symbol = "📉" if diff < 0 else "📈"
        color = "✅" if is_better else "⚠️"
        
        print(f"{name:<25} {val1:>12,}{unit}  →  {val2:>12,}{unit}  "
              f"{symbol} {diff:+,}{unit} ({diff_pct:+.1f}%) {color}")
    
    print(f"\n{'메트릭':<25} {'세션 1':>15} {'세션 2':>20} {'변화':>20}")
    print("-" * 100)
    
    compare_metric("총 청크", s1['total_chunks'], s2['total_chunks'])
    compare_metric("총 토큰", s1['total_tokens'], s2['total_tokens'], reverse=True)
    compare_metric("입력 토큰", s1['total_input_tokens'], s2['total_input_tokens'], reverse=True)
    compare_metric("출력 토큰", s1['total_output_tokens'], s2['total_output_tokens'], reverse=True)
    
    cost1 = (s1['total_input_tokens'] * 0.000075 + s1['total_output_tokens'] * 0.0003) / 1000
    cost2 = (s2['total_input_tokens'] * 0.000075 + s2['total_output_tokens'] * 0.0003) / 1000
    
    print(f"\n{'예상 비용':<25} ${cost1:>14.4f}  →  ${cost2:>14.4f}  "
          f"{'📉' if cost2 < cost1 else '📈'} ${cost2 - cost1:+.4f} "
          f"({(cost2 - cost1) / cost1 * 100 if cost1 > 0 else 0:+.1f}%) "
          f"{'✅' if cost2 < cost1 else '⚠️'}")
    
    print(f"\n{'캐시 히트율':<25} {s1['cache_hit_rate']:>13.1f}%  →  {s2['cache_hit_rate']:>13.1f}%  "
          f"{'📈' if s2['cache_hit_rate'] > s1['cache_hit_rate'] else '📉'} "
          f"{s2['cache_hit_rate'] - s1['cache_hit_rate']:+.1f}% "
          f"{'✅' if s2['cache_hit_rate'] > s1['cache_hit_rate'] else '⚠️'}")
    
    print(f"{'성공률':<25} {s1['success_rate']:>13.1f}%  →  {s2['success_rate']:>13.1f}%  "
          f"{'📈' if s2['success_rate'] > s1['success_rate'] else '📉'} "
          f"{s2['success_rate'] - s1['success_rate']:+.1f}% "
          f"{'✅' if s2['success_rate'] > s1['success_rate'] else '⚠️'}")
    
    print("\n" + "=" * 100)


def generate_dashboard(session_id: str = None, monitoring_dir: str = "./monitoring"):
    """대시보드 생성"""
    
    if session_id:
        filepath = os.path.join(monitoring_dir, f"metrics_{session_id}.json")
        if not os.path.exists(filepath):
            print(f"세션을 찾을 수 없습니다: {session_id}")
            return
    else:
        # 가장 최근 세션
        metrics_files = sorted([
            f for f in os.listdir(monitoring_dir)
            if f.startswith('metrics_') and f.endswith('.json')
        ], reverse=True)
        
        if not metrics_files:
            print("세션이 없습니다.")
            return
        
        filepath = os.path.join(monitoring_dir, metrics_files[0])
        session_id = metrics_files[0].replace('metrics_', '').replace('.json', '')
    
    print(f"대시보드 생성 중: {session_id}")
    
    dashboard = DashboardGenerator(filepath)
    output_path = os.path.join(monitoring_dir, f"dashboard_{session_id}.html")
    dashboard.generate_html(output_path)
    
    print(f"\n✅ 대시보드 생성 완료!")
    print(f"🌐 브라우저에서 열기: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="성능 모니터링 CLI 도구")
    parser.add_argument('command', choices=['list', 'show', 'compare', 'dashboard'],
                       help='실행할 명령')
    parser.add_argument('args', nargs='*', help='명령 인자')
    parser.add_argument('--dir', default='./monitoring', help='모니터링 디렉토리')
    
    args = parser.parse_args()
    
    if args.command == 'list':
        list_sessions(args.dir)
    
    elif args.command == 'show':
        if not args.args:
            print("세션 ID를 지정해주세요: python monitoring_cli.py show <session_id>")
            return
        show_session(args.args[0], args.dir)
    
    elif args.command == 'compare':
        if len(args.args) < 2:
            print("두 개의 세션 ID를 지정해주세요: python monitoring_cli.py compare <id1> <id2>")
            return
        compare_sessions(args.args[0], args.args[1], args.dir)
    
    elif args.command == 'dashboard':
        session_id = args.args[0] if args.args else None
        generate_dashboard(session_id, args.dir)


if __name__ == "__main__":
    main()
