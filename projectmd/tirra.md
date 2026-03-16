좋습니다. 지금 문서 기준으로 보면 이 프로그램은 **CLI 방식**으로 실행합니다.
즉, **터미널에서 `main.py`를 실행**하는 구조입니다.

아래 순서대로 하시면 됩니다.

---

# 1. 프로젝트 폴더로 이동

Windows Terminal에서 프로젝트 폴더로 먼저 들어갑니다.

예시:

```powershell
cd C:\your-path\tirra-auto-docs
```

폴더 안에 이런 파일들이 보이면 됩니다.

```powershell
dir
```

확인 대상:

* `main.py`
* `requirements.txt`
* `config.yaml`
* `src/`
* `.env`(직접 만들어야 할 수 있음)

---

# 2. 가상환경 생성 및 활성화

가상환경 생성:

```powershell
python -m venv venv
```

활성화:

```powershell
.\venv\Scripts\activate
```

정상적으로 되면 앞에 `(venv)` 가 붙습니다.

예:

```powershell
(venv) PS C:\your-path\tirra-auto-docs>
```

실행 정책 오류가 나면 한 번만 실행:

```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

그 다음 다시:

```powershell
.\venv\Scripts\activate
```

---

# 3. 패키지 설치

```powershell
pip install -r requirements.txt
```

문서 기준으로 필요한 주요 패키지는 대략 이런 것들입니다.

* `GitPython`
* `tree-sitter`
* `tree-sitter-c-sharp`
* `google-generativeai`
* `langchain`
* `mkdocs`
* `python-dotenv`
* `fastapi`
* `psycopg2` 또는 `psycopg[binary]`
* `pgvector`

실제 설치되는 목록은 `requirements.txt` 기준으로 따라갑니다.

---

# 4. `.env` 파일 설정

프로젝트 루트에 `.env` 파일을 만듭니다.

Windows Terminal에서:

```powershell
notepad .env
```

예시 내용:

```env
GEMINI_API_KEY=여기에_본인_API_KEY
DATABASE_URL=postgresql://username:password@localhost:5432/tirra_docs
GIT_USERNAME=사내깃아이디
GIT_PASSWORD=사내깃비밀번호
```

SSH 방식이면 `GIT_USERNAME`, `GIT_PASSWORD` 대신 SSH 키를 쓰도록 구현되어 있을 수 있습니다.

최소한 보통 필요한 값은:

* `GEMINI_API_KEY`
* `DATABASE_URL`

---

# 5. PostgreSQL 준비

문서에 PostgreSQL + pgvector가 있으므로 DB를 먼저 준비해야 합니다.

PostgreSQL 접속 후 확장 생성:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

예시 테이블도 문서에 있는 스키마대로 생성해야 합니다.

```sql
CREATE TABLE code_chunks (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100),
    file_path VARCHAR(255),
    class_name VARCHAR(100),
    method_name VARCHAR(100),
    chunk_type VARCHAR(50),
    source_code TEXT,
    ai_summary TEXT,
    embedding vector(768),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

인덱스 생성:

```sql
CREATE INDEX ON code_chunks USING hnsw (embedding vector_cosine_ops);
```

아직 Phase 1 순수 MVP만 돌리는 상태라면, 구현에 따라 PostgreSQL 없이도 일부 모드가 동작할 수 있습니다.
하지만 지금 주신 문서는 **확장판 구조**라서 DB 준비를 해두는 편이 안전합니다.

---

# 6. `config.yaml` 확인

실행 전에 `config.yaml`에 아래 항목들이 들어있는지 확인하세요.

예시:

```yaml
repo:
  default_branch: main
  local_clone_dir: ./repos

output:
  docs_dir: ./docs
  backup_dir: ./backup

analysis:
  batch_size: 10
  cache_enabled: true
  incremental_enabled: true

filters:
  exclude:
    - "*.Designer.cs"
    - "bin/*"
    - "obj/*"
    - "*.resx"
```

구현에 따라 키 이름은 다를 수 있지만, 최소한:

* clone 경로
* docs 출력 경로
* 제외 패턴
* batch 크기

정도는 확인하는 게 좋습니다.

---

# 7. 기본 실행 방법

문서 기준으로 `main.py`를 실행합니다.

## 전체 분석

처음 한 번 전체 분석할 때:

```powershell
python main.py --repo-url http://사내git/myproject.git --output-dir ./docs --mode full
```

설명:

* `--repo-url`: 분석할 Git 저장소 주소
* `--output-dir`: 생성 문서 저장 폴더
* `--mode full`: 전체 분석

---

## 증분 분석

변경된 파일만 다시 분석:

```powershell
python main.py --repo-url http://사내git/myproject.git --mode incremental
```

설명:

* 마지막 분석 커밋 이후 변경 파일만 처리
* 비용과 시간을 절약

---

## XML 주석만 삽입

```powershell
python main.py --mode xml-only --dry-run
```

설명:

* 실제 파일 수정 없이 미리보기
* 어떤 주석이 들어갈지 확인 가능

실제 반영이 필요하면 구현에 따라 `--dry-run` 을 빼면 됩니다.

예:

```powershell
python main.py --mode xml-only
```

---

# 8. 실행 예시

예를 들어 사내 Git 프로젝트를 전체 분석하려면:

```powershell
python main.py --repo-url http://git.company.local/legacy/winforms-app.git --output-dir ./docs --mode full
```

증분 분석은:

```powershell
python main.py --repo-url http://git.company.local/legacy/winforms-app.git --mode incremental
```

---

# 9. 실행 후 생성 결과

정상 실행되면 보통 아래가 생깁니다.

## `docs/` 폴더

예:

* `docs/FormMain.md`
* `docs/FormLogin.md`
* `docs/form_flow.md`

## HTML 사이트

MkDocs 빌드 후 `site/` 폴더가 생성될 수 있습니다.

예:

* `site/index.html`

## XML 주석 반영

원본 `.cs` 파일에 `/// <summary>` 삽입
또는 `dry-run` 결과 로그 출력

---

# 10. MkDocs HTML 사이트 실행

문서가 생성된 후 로컬에서 미리 보려면:

```powershell
mkdocs serve
```

브라우저에서 접속:

```text
http://127.0.0.1:8000
```

정적 사이트 빌드만 하려면:

```powershell
mkdocs build
```

그러면 `site/` 폴더가 생성됩니다.

---

# 11. VSCode 연동 API 서버 실행

문서에 `src/api/server.py` 가 있으므로, FastAPI 서버를 따로 띄우는 구조일 수 있습니다.

예시:

```powershell
uvicorn src.api.server:app --reload
```

그러면 VSCode 플러그인이나 브라우저가 이 API를 호출할 수 있습니다.

보통 주소:

```text
http://127.0.0.1:8000
```

---

# 12. 자주 생기는 오류

## Python 명령이 안 될 때

```powershell
python --version
```

안 되면:

```powershell
py --version
```

로 확인하세요.

---

## Git 관련 오류

사내 Git clone 시 실패하면:

* Git 설치 여부 확인
* 사내망 접속 여부 확인
* HTTP 계정/비밀번호 확인
* SSH 키 등록 여부 확인

---

## Gemini API 오류

`.env`의 `GEMINI_API_KEY` 확인이 먼저입니다.

---

## PostgreSQL 연결 오류

`DATABASE_URL` 형식 확인:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/dbname
```

그리고 PostgreSQL 서비스 실행 여부도 확인해야 합니다.

---

# 13. 가장 많이 쓰는 실행 명령만 다시 정리

## 최초 전체 분석

```powershell
python main.py --repo-url http://사내git/myproject.git --output-dir ./docs --mode full
```

## 변경분만 재분석

```powershell
python main.py --repo-url http://사내git/myproject.git --mode incremental
```

## XML 주석 미리보기

```powershell
python main.py --mode xml-only --dry-run
```

## MkDocs 로컬 확인

```powershell
mkdocs serve
```

## API 서버 실행

```powershell
uvicorn src.api.server:app --reload
```

---

# 14. 가장 안전한 실행 순서

Windows Terminal 기준으로 한 번에 정리하면:

```powershell
cd C:\your-path\tirra-auto-docs
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
notepad .env
python main.py --repo-url http://사내git/myproject.git --output-dir ./docs --mode full
mkdocs serve
```

---

원하시면 다음 답변에서 **복붙용으로 바로 실행 가능한 Windows Terminal용 전체 명령어 세트**를 깔끔하게 한 번에 정리해드리겠습니다.
