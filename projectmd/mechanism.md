# Tirra Auto-Docs 메커니즘 문서

## 개요

Tirra Auto-Docs는 C# WinForms 프로젝트를 자동으로 분석하여 문서를 생성하는 시스템입니다. 모든 코드 요약 작업은 **Gemini API**를 통해 수행됩니다.

## 전체 파이프라인

```
1. Ingestion (저장소 수집)
   ↓
2. Parsing & Transformation (코드 파싱 및 변환)
   ↓
3. AI Analysis (AI 요약 생성) ← Gemini API 호출
   ↓
4. Artifact Generation (문서 생성)
```

---

## 1단계: Ingestion (저장소 수집)

**담당 모듈:** `src/ingestion/git_client.py`

### 동작 방식
- Git 저장소를 로컬에 clone 또는 pull
- `.repos` 디렉토리에 저장
- 분석 대상 `.cs` 파일 목록 수집

### 모드별 동작
- **full 모드**: 모든 `.cs` 파일 수집
- **incremental 모드**: 변경된 파일만 수집 (현재는 mock)
- **xml-only 모드**: 모든 `.cs` 파일 수집 (XML 주석 주입용)

### 필터링
- `--target-path` 옵션으로 특정 경로만 분석 가능
- 예: `--target-path AboutBox.cs`

---

## 2단계: Parsing & Transformation (코드 파싱 및 변환)

### 2-1. C# 파싱 (`src/parser/csharp_parser.py`)

**사용 기술:** Tree-sitter (C# 파서)

**추출 대상:**
- 클래스 선언 (`class_declaration`)
- 메서드 선언 (`method_declaration`)

**생성 정보:**
- 코드 청크 (`CodeChunk`) 객체 생성
- 각 청크에 MD5 해시 생성 (캐싱용)
- 시작/종료 라인 번호 기록
- 기존 XML 주석 존재 여부 확인

### 2-2. WinForms 감지 (`src/parser/winforms_detector.py`)

**감지 항목:**

1. **Form 클래스 감지**
   - `: Form` 또는 `: System.Windows.Forms.Form` 상속 확인
   - `is_winforms_form` 플래그 설정

2. **이벤트 핸들러 감지**
   - 정규식 패턴: `(object \w+, EventArgs \w+)`
   - 감지 시 `chunk_type`을 `event_handler`로 변경
   - `is_event_handler` 플래그 설정

3. **호출된 Form 추출**
   - `ShowDialog()` 패턴 감지
   - `Show()` 패턴 감지
   - `called_forms` 리스트에 저장

---

## 3단계: AI Analysis (AI 요약 생성)

### ⭐ Gemini API 호출 시점

**위치:** `main.py` - AI Analysis 섹션

```python
for chunk in all_chunks:
    # 1. 캐시 확인
    cached_result = cache.get_cached_analysis(chunk.code_hash)
    
    if cached_result:
        # 캐시 히트 - API 호출 안 함
        all_ai_results[chunk.code_hash] = cached_result
    else:
        # 2. 중요 청크만 API 호출
        if chunk.chunk_type in ['event_handler', 'class']:
            result = gemini_client.analyze_chunk(chunk)  # ← API 호출
            all_ai_results[chunk.code_hash] = result
            cache.set_cached_analysis(chunk.code_hash, result)
```

### API 호출 조건

**필수 조건 (AND):**
1. 캐시에 분석 결과가 없을 것
2. 청크 타입이 `event_handler` 또는 `class`일 것

**호출되지 않는 경우:**
- 일반 `method` 타입 (이벤트 핸들러가 아닌 경우)
- 캐시에 이미 결과가 있는 경우

### Gemini API 호출 상세 (`src/ai_engine/gemini_client.py`)

#### 1. 프롬프트 로딩
```python
def _get_prompt(self, chunk_type: str) -> str:
    prompt_path = f"src/ai_engine/prompts/{chunk_type}_prompt.txt"
    # class_prompt.txt, event_handler_prompt.txt 등
```

#### 2. 프롬프트 구성
```python
full_prompt = f"""
{prompt_template}

Code:
```csharp
{chunk.source_code}
```
"""
```

#### 3. API 호출 및 재시도 로직
- **Rate Limiting 방지**: 각 요청 전 4초 대기 (15 requests/minute 제한)
- **재시도 메커니즘**: 최대 3회 재시도
- **Exponential Backoff**: 60초 → 120초 → 240초
- **응답 형식**: JSON (`response_mime_type="application/json"`)

#### 4. 모델 설정
- **모델**: `gemini-2.5-flash`
- **Temperature**: 0.1 (일관성 있는 응답)
- **응답 형식**: JSON

### 캐싱 메커니즘 (`src/ai_engine/cache.py`)

**데이터베이스:** PostgreSQL

**테이블 구조:**
```sql
CREATE TABLE chunk_cache (
    code_hash TEXT PRIMARY KEY,
    analysis_result TEXT,  -- JSON 문자열
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

**캐싱 전략:**
- 코드 해시(MD5)를 키로 사용
- 동일한 코드는 재분석하지 않음
- 코드 변경 시 해시 변경 → 새로 분석

### 임베딩 저장 (`code_chunks` 테이블)

분석 결과는 별도 테이블에도 저장됩니다:

```python
cache.save_to_code_chunks(repo_name, chunk, all_ai_results[chunk.code_hash])
```

**저장 정보:**
- `repo_name`: 저장소 이름
- `file_path`: 파일 경로
- `class_name`: 클래스명
- `method_name`: 메서드명
- `chunk_type`: 청크 타입
- `source_code`: 원본 코드
- `ai_summary`: Gemini가 생성한 요약

---

## 4단계: Artifact Generation (문서 생성)

### 4-1. Markdown 문서 생성 (`src/generator/markdown_gen.py`)

**생성 위치:** `./docs/{FormName}.md`

**문서 구조:**
```markdown
# {FormName}

## 개요
{AI가 생성한 클래스 요약}

## 연결 화면
* {호출된 Form 목록}

## 이벤트 핸들러
| 핸들러 | 트리거 | 동작 |
|------|------|------|
| {핸들러명} | {AI 분석 트리거} | {AI 분석 동작} |
```

**데이터 소스:**
- 개요: `class` 타입 청크의 AI 요약
- 연결 화면: WinFormsDetector가 추출한 `called_forms`
- 이벤트 핸들러: `event_handler` 타입 청크의 AI 분석 결과

### 4-2. Mermaid 플로우차트 생성 (`src/generator/mermaid_gen.py`)

**생성 위치:** `./docs/flowchart.md`

Form 간 호출 관계를 시각화한 다이어그램 생성

### 4-3. XML 주석 주입 (`src/generator/xml_injector.py`)

**동작 모드:**
- `--dry-run`: 파일 수정 없이 미리보기
- 일반 모드: 실제 `.cs` 파일에 XML 주석 추가

**주입 위치:**
- 메서드/클래스 선언 바로 위
- 기존 XML 주석이 없는 경우만

**주석 내용:**
- AI가 생성한 요약을 `/// <summary>` 태그로 변환

---

## 요약 작업 흐름도

```
┌─────────────────┐
│  .cs 파일 수집   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Tree-sitter    │
│  파싱 (청킹)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  WinForms       │
│  감지 및 강화    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  캐시 확인       │
│  (code_hash)    │
└────┬────────┬───┘
     │        │
  캐시 히트  캐시 미스
     │        │
     │        ▼
     │   ┌─────────────────┐
     │   │  Gemini API     │ ← 모든 요약은 여기서 생성
     │   │  호출 및 요약    │
     │   └────────┬────────┘
     │            │
     │            ▼
     │   ┌─────────────────┐
     │   │  캐시 저장       │
     │   └────────┬────────┘
     │            │
     └────────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  문서 생성       │
         │  (MD, Mermaid)  │
         └─────────────────┘
```

---

## 핵심 포인트

### ✅ 모든 요약은 Gemini API를 통해 생성
- 로컬 규칙 기반 요약 없음
- AI 모델이 코드의 의미를 이해하고 요약

### ✅ 선택적 분석
- `class`와 `event_handler`만 분석
- 일반 메서드는 분석하지 않음 (비용 절감)

### ✅ 캐싱으로 중복 방지
- 동일 코드는 한 번만 분석
- PostgreSQL 기반 영구 캐시

### ✅ Rate Limiting 대응
- 4초 간격 요청
- 자동 재시도 및 Exponential Backoff

### ✅ 다단계 파이프라인
- 각 단계가 독립적으로 동작
- 모듈화된 구조로 유지보수 용이

---

## 설정 파일

### 환경 변수 (`.env`)
```
GEMINI_API_KEY=your_api_key_here
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

### 실행 옵션
```bash
python main.py \
  --repo-url https://github.com/user/repo \
  --output-dir ./docs \
  --mode full \
  --target-path AboutBox.cs
```

---

## 프롬프트 파일 위치

- `src/ai_engine/prompts/class_prompt.txt`
- `src/ai_engine/prompts/event_handler_prompt.txt`
- `src/ai_engine/prompts/method_prompt.txt`

각 청크 타입별로 맞춤형 프롬프트 사용
