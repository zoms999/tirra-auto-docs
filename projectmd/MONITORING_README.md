# 성능 모니터링 시스템

## 개요

Tirra의 성능 모니터링 시스템은 파이프라인 실행 중 다음을 자동으로 추적합니다:

- 🎯 토큰 사용량 및 비용
- ✅ 분석 성공률
- ⏱️ 처리 시간
- 💾 캐시 효율
- 🎨 Designer.cs 최적화 효과

## 빠른 시작

### 1. 파이프라인 실행 (자동 모니터링)

```bash
python main.py --repo-path .repos/UB4R
```

실행 완료 후 `monitoring/` 디렉토리에 다음 파일이 생성됩니다:

```
monitoring/
├── report_20240309_143022.txt      # 📄 텍스트 리포트
├── metrics_20240309_143022.json    # 📊 상세 메트릭 (JSON)
└── dashboard_20240309_143022.html  # 🌐 시각화 대시보드
```

### 2. 대시보드 확인

브라우저에서 `dashboard_*.html` 파일을 열면:

- 📊 청크 타입 분포 차트
- 🎯 토큰 사용량 분석
- ⏱️ 처리 시간 분석
- 📋 청크 상세 정보 테이블

### 3. CLI 도구 사용

```bash
# 모든 세션 목록
python monitoring_cli.py list

# 특정 세션 상세 보기
python monitoring_cli.py show 20240309_143022

# 두 세션 비교
python monitoring_cli.py compare 20240309_120145 20240309_143022

# 대시보드 생성 (가장 최근 세션)
python monitoring_cli.py dashboard
```

## 주요 메트릭

### 토큰 사용량

```
입력 토큰: 45,230
출력 토큰: 18,092
총 토큰: 63,322
```

- **입력**: 코드 + Designer 컨텍스트
- **출력**: AI가 생성한 문서
- **추정 방식**: 문자 수 / 4

### 비용 추정

```
입력 비용: $0.0034
출력 비용: $0.0054
총 비용: $0.0088
```

Gemini 2.5 Flash 기준:
- 입력: $0.075 per 1M tokens
- 출력: $0.30 per 1M tokens

### 캐시 효율

```
캐시 히트: 89
캐시 미스: 67
캐시 히트율: 57.1%
```

- **히트**: 이전에 분석한 코드 (무료)
- **미스**: 새로 분석한 코드 (토큰 사용)
- **목표**: 50% 이상

### Designer 최적화

```
절약된 토큰: 8,450
절약률: 78.3%
절약된 비용: $0.0006
```

전체 Designer.cs 대신 필요한 부분만 추출하여 절약한 토큰

### 분석 성공률

```
성공: 154
실패: 2
성공률: 98.7%
```

- **목표**: 95% 이상
- **실패 원인**: API 오류, 타임아웃 등

## 리포트 예시

### 텍스트 리포트

```
================================================================================
성능 모니터링 리포트
================================================================================
세션 ID: 20240309_143022
시작 시간: 2024-03-09T14:30:22
종료 시간: 2024-03-09T14:35:45
총 소요 시간: 323.45초

📊 청크 통계
--------------------------------------------------------------------------------
총 청크 수: 156
  - 클래스: 12
  - 메서드: 98
  - 이벤트 핸들러: 34
  - Designer 청크: 12

🎯 토큰 사용량
--------------------------------------------------------------------------------
입력 토큰: 45,230
출력 토큰: 18,092
총 토큰: 63,322

💰 예상 비용 (Gemini 2.5 Flash)
--------------------------------------------------------------------------------
입력 비용: $0.0034
출력 비용: $0.0054
총 비용: $0.0088

💾 캐시 효율
--------------------------------------------------------------------------------
캐시 히트: 89
캐시 미스: 67
캐시 히트율: 57.1%

⏱️  처리 시간
--------------------------------------------------------------------------------
파싱 시간: 12.34초
AI 분석 시간: 298.56초
평균 파싱 시간: 79.10ms/청크
평균 분석 시간: 1913.85ms/청크

✅ 분석 성공률
--------------------------------------------------------------------------------
성공: 154
실패: 2
성공률: 98.7%

🎨 Designer.cs 최적화 효과
--------------------------------------------------------------------------------
절약된 토큰: 8,450
절약률: 78.3%
절약된 비용: $0.0006
```

### 세션 비교

```bash
python monitoring_cli.py compare 20240309_120145 20240309_143022
```

```
================================================================================
세션 비교: 20240309_120145 vs 20240309_143022
================================================================================

메트릭                    세션 1              세션 2                변화
----------------------------------------------------------------------------------------------------
총 청크                      142  →              156  📈 +14 (+9.9%) ✅
총 토큰                   58,901  →           63,322  📈 +4,421 (+7.5%) ⚠️
입력 토큰                 41,230  →           45,230  📈 +4,000 (+9.7%) ⚠️
출력 토큰                 17,671  →           18,092  📈 +421 (+2.4%) ⚠️

예상 비용                  $0.0082  →          $0.0088  📈 +$0.0006 (+7.3%) ⚠️

캐시 히트율                  45.3%  →            57.1%  📈 +11.8% ✅
성공률                       97.2%  →            98.7%  📈 +1.5% ✅
```

## 테스트

### 모니터링 시스템 테스트

```bash
python test_monitoring.py
```

가상 데이터로 모니터링 시스템을 테스트하고 리포트/대시보드를 생성합니다.

### Designer 파서 테스트

```bash
python test_designer_parser.py
```

AboutBox.designer.cs 파일로 Designer 파서를 테스트합니다.

## 성능 최적화 팁

### 1. 캐시 활용

```bash
# 첫 실행: 모든 청크 분석
python main.py --repo-path .repos/UB4R

# 두 번째 실행: 변경된 파일만 분석
python main.py --repo-path .repos/UB4R --mode incremental
```

### 2. 타겟 경로 지정

```bash
# 특정 파일/폴더만 분석
python main.py --repo-path .repos/UB4R --target-path AboutBox
```

### 3. XML 전용 모드

```bash
# 문서 생성 없이 XML 주석만
python main.py --repo-path .repos/UB4R --mode xml-only
```

## 아키텍처

```
main.py
  ↓
PerformanceMonitor 초기화
  ↓
파일 스캔 및 파싱
  ├─ 파싱 시간 기록
  └─ 청크 생성
  ↓
AI 분석
  ├─ 캐시 확인
  ├─ Designer 컨텍스트 추가
  ├─ 토큰 사용량 추정
  └─ 분석 시간 기록
  ↓
메트릭 기록
  └─ record_chunk_metrics()
  ↓
세션 종료
  ├─ finalize_session()
  ├─ 통계 계산
  └─ 리포트 생성
  ↓
대시보드 생성
  └─ DashboardGenerator
```

## 파일 구조

```
src/monitoring/
├── performance_monitor.py      # 메트릭 수집 및 리포트 생성
└── dashboard_generator.py      # HTML 대시보드 생성

monitoring/                     # 출력 디렉토리
├── report_*.txt               # 텍스트 리포트
├── metrics_*.json             # JSON 메트릭
└── dashboard_*.html           # HTML 대시보드

monitoring_cli.py              # CLI 도구
test_monitoring.py             # 테스트 스크립트
```

## 데이터 모델

### SessionMetrics

```python
@dataclass
class SessionMetrics:
    session_id: str
    start_time: str
    end_time: str
    total_files: int
    total_chunks: int
    total_tokens: int
    cache_hit_rate: float
    success_rate: float
    designer_token_saved: int
    # ... 더 많은 필드
```

### ChunkMetrics

```python
@dataclass
class ChunkMetrics:
    chunk_name: str
    chunk_type: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    parse_time_ms: float
    analysis_time_ms: float
    cache_hit: bool
    analysis_success: bool
    has_designer_context: bool
    # ... 더 많은 필드
```

## 문제 해결

### 대시보드가 열리지 않음

Chart.js CDN 연결 확인:
```bash
ping cdn.jsdelivr.net
```

### 메트릭 파일이 없음

파이프라인이 정상 완료되었는지 확인:
```bash
python main.py --repo-path .repos/UB4R 2>&1 | tee pipeline.log
```

### 토큰 추정이 부정확함

현재는 `문자 수 / 4`로 대략 추정합니다. 실제 토큰 수는 Gemini API 응답에서 확인 가능합니다.

## 향후 개선 사항

- [ ] 실시간 대시보드 (WebSocket)
- [ ] 알림 설정 (비용 임계값)
- [ ] 시계열 분석 (트렌드)
- [ ] 팀 대시보드
- [ ] Slack/Discord 통합
- [ ] 실제 토큰 수 추적 (API 응답 파싱)

## 문서

- 상세 가이드: `docs/monitoring.md`
- Designer 처리: `docs/designer_handling.md`
- 업데이트 로그: `DESIGNER_UPDATE.md`

## 라이선스

MIT License

---

**작성일**: 2024-03-09
**버전**: 1.0.0
