# Tirra Auto-Docs AI Engine 규칙 (RULES)

## 📋 프로젝트 개요

이 프로젝트는 **WinForms C# 소스코드를 자동으로 분석하여 한국어 문서를 생성하는 AI 시스템**입니다.

### 핵심 목표
1. 사내 Git 저장소의 C# 코드를 자동 수집
2. AST 파싱으로 클래스/메서드/이벤트 핸들러 추출
3. Gemini API로 한국어 문서 자동 생성
4. Markdown, XML 주석, Mermaid 다이어그램 출력
5. 임베딩 생성 및 RAG 기반 Q&A 제공

---

## 🎯 AI 분석 핵심 규칙

### 1. 언어 규칙 (CRITICAL)

**모든 AI 생성 텍스트는 반드시 한국어로 작성해야 합니다.**

- ✅ `summary` 필드: 전문적이고 상세한 한국어
- ✅ `xml_comment` 필드: 한국어 XML 주석
- ✅ `trigger`, `ui_changes`, `side_effects`: 한국어 설명
- ❌ 영어 또는 다른 언어 사용 금지

**예시:**
```json
{
  "summary": "사용자 로그인 정보를 검증하고 메인 화면으로 전환하는 이벤트 핸들러입니다.",
  "xml_comment": "/// <summary>\n/// 로그인 버튼 클릭 시 인증을 수행합니다.\n/// </summary>"
}
```

---

### 2. 응답 형식 규칙

**모든 AI 응답은 순수 JSON 형식이어야 합니다.**

- ✅ 유효한 JSON 구조
- ❌ Markdown 코드 블록 (```json) 사용 금지
- ❌ 추가 설명 텍스트 금지
- ✅ 프롬프트에 명시된 스키마 준수

**올바른 응답:**
```json
{
  "summary": "한국어 설명",
  "xml_comment": "/// <summary>\n/// 한국어 주석\n/// </summary>"
}
```

**잘못된 응답:**
```
```json
{
  "summary": "..."
}
```
여기에 추가 설명...
```

---

### 3. 청크 타입별 분석 규칙

#### 3.1 클래스 분석 (`chunk_type: "class"`)

**프롬프트:** `class_prompt.txt`

**필수 포함 내용:**
- 클래스의 핵심 목적과 책임
- 다른 컴포넌트와의 관계
- 내부 상태 관리 방식
- 아키텍처 관점의 의의

**구조화된 헤딩 사용 (필수):**
```
### 1. 이 화면(또는 클래스)의 목적

### 2. 주요 역할과 사용자가 할 수 있는 동작 (WinForms일 경우)

### 3. 연결되는 다른 화면 (있는 경우)
```

**WinForms Form 클래스 특별 규칙:**
- `is_winforms_form: true`인 경우 UI 중심 설명
- ShowDialog() / Show() 호출 관계 명시
- 사용자 동작 시나리오 포함

---

#### 3.2 메서드 분석 (`chunk_type: "method"`)

**프롬프트:** `method_prompt.txt`

**필수 포함 내용:**
- 메서드의 내부 로직 (알고리즘)
- 파라미터 활용 방향
- 반환값의 의미
- 예외 처리 내역
- 시스템 내 핵심 역할

**구조화된 헤딩 사용 (필수):**
```
#### 1. 메서드 목적
#### 2. 파라미터 설명
#### 3. 반환값
#### 4. 사용 예시 및 주의사항
```

---

#### 3.3 이벤트 핸들러 분석 (`chunk_type: "event_handler"`)

**프롬프트:** `event_handler_prompt.txt`

**필수 포함 내용:**
- 이벤트 트리거 조건 (구체적 UI 동작)
- UI 컨트롤 상태 변화
- 데이터베이스 CRUD 작업
- 전역 변수/멤버 변수 변경
- 다른 Form 호출 관계

**JSON 스키마:**
```json
{
  "summary": "전체 로직 상세 설명 (한국어)",
  "trigger": "구체적인 UI 조작 설명 (예: txtSearch 입력창에서 엔터 키 입력)",
  "ui_changes": ["버튼 활성화/비활성화", "텍스트 변경"],
  "side_effects": ["DB 저장", "파일 I/O", "전역 변수 갱신"],
  "called_forms": ["FormMain", "FormDetail"],
  "xml_comment": "/// <summary>\n/// 한국어 주석\n/// </summary>"
}
```

**구조화된 헤딩 사용 (필수):**
```
#### 1. 메서드 목적
#### 2. 파라미터 설명
#### 3. 반환값
#### 4. 사용 예시 및 주의사항
```

---

### 4. XML 주석 생성 규칙

**형식:**
```csharp
/// <summary>
/// 한국어로 작성된 간결하고 명확한 설명
/// </summary>
```

**규칙:**
- 반드시 `///` 형식 사용
- `<summary>` 태그 필수
- 한 줄 또는 여러 줄 가능
- 전문적이고 기술적인 톤 유지
- 코드 레벨 수준의 설명

**예시:**
```csharp
/// <summary>
/// 사용자 인증 정보를 검증하고 세션을 생성합니다.
/// 실패 시 에러 메시지를 표시하고 false를 반환합니다.
/// </summary>
public bool ValidateUser(string username, string password)
```

---

### 5. 캐싱 규칙

**code_hash 기반 캐싱:**
- 동일한 `code_hash`를 가진 청크는 재분석하지 않음
- PostgreSQL `analysis_cache` 테이블 사용
- 캐시 히트 시 즉시 반환

**캐시 무효화 조건:**
- 소스 코드 변경 (hash 변경)
- AI 모델 버전 변경
- 프롬프트 템플릿 변경

---

### 6. 배치 처리 규칙

**API 비용 절감을 위한 배치 처리:**
- 한 번에 최대 10개 청크 처리
- Rate limit 준수 (15 requests/min)
- 요청 간 4초 대기 (`time.sleep(4)`)

**재시도 로직:**
- 최대 3회 재시도
- 지수 백오프 (60초 → 120초 → 240초)
- `ResourceExhausted` 에러 처리

---

### 7. 임베딩 생성 규칙 (v2)

**모델:** `gemini-embedding-001` (권장, 최신)

**출력 차원:**
- 768 (권장, 기본값) - 저장공간 절약, 성능 우수
- 1536 (중간)
- 3072 (최대, 기본 출력)

**작업 유형 (Task Type):**
- `RETRIEVAL_DOCUMENT`: 문서 검색용 (코드 청크 저장 시 사용)
- `RETRIEVAL_QUERY`: 검색 쿼리용 (사용자 질문 시 사용)
- `CODE_RETRIEVAL_QUERY`: 코드 검색 쿼리용
- `SEMANTIC_SIMILARITY`: 유사도 비교용
- `CLASSIFICATION`: 분류용
- `CLUSTERING`: 클러스터링용

**처리 흐름:**
1. CodeChunk → 텍스트 추출
2. LangChain TextSplitter 적용 (선택)
3. Gemini Embedding API 호출
   - 모델: `gemini-embedding-001`
   - task_type: `RETRIEVAL_DOCUMENT`
   - output_dimensionality: `768`
4. 768차원 벡터 생성
5. 정규화 (normalize) 수행
6. PostgreSQL + pgvector 저장

**정규화 규칙:**
- 768, 1536 차원: 반드시 정규화 필요
- 3072 차원: 자동 정규화됨

**저장 테이블:**
```sql
CREATE TABLE code_embeddings (
  id SERIAL PRIMARY KEY,
  chunk_id INTEGER REFERENCES code_chunks(id),
  embedding vector(768),
  model VARCHAR(50) DEFAULT 'gemini-embedding-001',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 코사인 유사도 검색을 위한 인덱스
CREATE INDEX ON code_embeddings 
USING ivfflat (embedding vector_cosine_ops);
```

**API 사용 예시:**
```python
from google import genai
from google.genai import types

client = genai.Client(api_key=api_key)

result = client.models.embed_content(
    model="gemini-embedding-001",
    contents="코드 텍스트",
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=768
    )
)

embedding = result.embeddings[0].values
```

---

### 8. 오류 처리 규칙

**API 오류:**
- `ResourceExhausted` → 재시도 + 백오프
- `InvalidArgument` → 로그 + 스킵
- `DeadlineExceeded` → 타임아웃 증가

**파싱 오류:**
- JSON 디코딩 실패 → 기본값 반환
- 필수 필드 누락 → 경고 로그

**기본 응답 (오류 시):**
```json
{
  "summary": "분석 실패",
  "error": "오류 메시지",
  "xml_comment": "/// <summary>\n/// 분석 실패\n/// </summary>"
}
```

---

### 9. 품질 보증 규칙

**한국어 품질:**
- 전문적이고 기술적인 용어 사용
- 문법적으로 정확한 문장
- 존댓말 사용 (합니다/입니다 체)
- 구어체 금지

**설명 품질:**
- 구체적이고 상세한 설명
- 추상적인 표현 지양
- 코드 로직의 단계별 설명
- 실제 동작 방식 명시

**일관성:**
- 동일한 개념에 동일한 용어 사용
- 헤딩 구조 일관성 유지
- JSON 스키마 준수

---

### 10. 금지 사항

❌ **절대 하지 말아야 할 것:**
1. 영어로 설명 작성
2. Markdown 코드 블록으로 JSON 감싸기
3. JSON 외 추가 텍스트 포함
4. 프롬프트 스키마 무시
5. 헤딩 구조 생략
6. 추상적이거나 모호한 설명
7. 코드 내용과 무관한 일반론
8. 존댓말 생략 (반말 사용)

---

## 🔧 설정 파일 참조

### config.yaml
```yaml
ai:
  model: "gemini-2.5-flash"  # 문서 생성용
  temperature: 0.1           # 일관성 유지
  timeout: 60                # API 타임아웃
```

### 프롬프트 위치
```
src/ai_engine/prompts/
├── class_prompt.txt
├── method_prompt.txt
└── event_handler_prompt.txt
```

---

## 📊 성공 기준

**분석 성공 조건:**
- ✅ 모든 텍스트가 한국어로 작성됨
- ✅ 유효한 JSON 형식
- ✅ 필수 필드 모두 포함
- ✅ 헤딩 구조 준수
- ✅ 구체적이고 상세한 설명
- ✅ XML 주석 형식 정확

**품질 검증:**
- 한국어 문법 검사
- JSON 스키마 검증
- 필수 헤딩 존재 확인
- 최소 설명 길이 확인 (50자 이상)

---

## 🚀 버전 정보

- **프로젝트:** Tirra Auto-Docs MVP v2
- **AI 모델 (문서):** gemini-2.5-flash
- **AI 모델 (임베딩):** text-embedding-004
- **오케스트레이션:** LangChain
- **Vector DB:** PostgreSQL + pgvector
- **문서 버전:** 2024-12-09

---

## 📝 예시

### 올바른 클래스 분석 응답

```json
{
  "summary": "### 1. 이 화면(또는 클래스)의 목적\n\nFormLogin은 사용자 인증을 담당하는 WinForms 화면입니다. 사용자 ID와 비밀번호를 입력받아 데이터베이스와 대조하여 인증을 수행합니다.\n\n### 2. 주요 역할과 사용자가 할 수 있는 동작\n\n- 사용자 ID 입력\n- 비밀번호 입력\n- 로그인 버튼 클릭\n- 비밀번호 찾기 링크 클릭\n\n### 3. 연결되는 다른 화면\n\n- FormMain: 로그인 성공 시 이동\n- FormPasswordReset: 비밀번호 찾기 클릭 시 이동",
  "xml_comment": "/// <summary>\n/// 사용자 로그인 화면. 인증 후 메인 화면으로 전환합니다.\n/// </summary>"
}
```

### 올바른 이벤트 핸들러 분석 응답

```json
{
  "summary": "#### 1. 메서드 목적\n\n로그인 버튼 클릭 시 사용자 인증을 수행하고 성공 시 메인 화면으로 전환합니다.\n\n#### 2. 파라미터 설명\n\n- sender: 이벤트를 발생시킨 컨트롤 (btnLogin)\n- e: 이벤트 인자\n\n#### 3. 반환값\n\nvoid (반환값 없음)\n\n#### 4. 사용 예시 및 주의사항\n\n입력값 검증 실패 시 MessageBox로 오류 메시지를 표시하고 처리를 중단합니다.",
  "trigger": "사용자가 로그인 버튼(btnLogin)을 클릭했을 때",
  "ui_changes": [
    "로그인 버튼 비활성화",
    "로딩 스피너 표시",
    "입력 필드 비활성화"
  ],
  "side_effects": [
    "데이터베이스에서 사용자 정보 조회",
    "세션 정보를 전역 변수에 저장",
    "로그인 이력을 DB에 기록"
  ],
  "called_forms": ["FormMain"],
  "xml_comment": "/// <summary>\n/// 로그인 버튼 클릭 이벤트. 사용자 인증 후 메인 화면으로 이동합니다.\n/// </summary>"
}
```

---

## ⚠️ 중요 알림

이 규칙은 **Tirra Auto-Docs AI Engine의 핵심 동작 원칙**입니다.
모든 AI 분석 요청은 이 규칙을 엄격히 준수해야 하며, 위반 시 문서 품질이 저하됩니다.

**특히 한국어 작성 규칙은 절대적이며, 예외가 없습니다.**
