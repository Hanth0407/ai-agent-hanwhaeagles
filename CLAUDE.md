# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 개요

사내 규정 도우미: Streamlit 화면(`ui.py`)과 FastAPI 서버(`app/`)가 분리된 LLM 챗봇이다. 장(chapter)별로 만들어 가는 학습 프로젝트이며, 주석·메시지·문서는 한국어로 쓴다.

## 명령

패키지 관리는 `uv`, Python 3.13. 모든 명령은 프로젝트 루트에서 실행한다 (`data/`, `evals/` 경로가 상대 경로다). 린터는 설정되어 있지 않다.

```powershell
uv sync                                   # 설치
uv run uvicorn app.main:app --reload      # 서버 (http://127.0.0.1:8000/docs)
uv run streamlit run ui.py                # 화면 (http://127.0.0.1:8501), 서버가 먼저 떠 있어야 한다

uv run pytest tests/test_graders.py                                # 빠른 테스트 (LLM 호출 없음)
uv run pytest tests/test_graders.py::test_wrong_category_fails     # 테스트 하나
uv run pytest                                                      # 주의: test_eval.py가 실제 LLM을 호출한다 (비용 발생, MIN_PASS_RATE 기본 0.8)

uv run python -m evals.run_eval --runs 3 --label 이름              # 평가 (비용 발생), --with-rules: 규정 전체 삽입
uv run python -m evals.compare evals/results/A.json evals/results/B.json   # 두 평가 결과 비교

uv run python -m step03.load_docx         # 연습 스크립트는 -m으로 실행한다
```
`uv run python step03/load_docx.py`처럼 파일 경로로 실행하면 `PYTHONPATH`가 없는 터미널에서는 `No module named 'app'`이 난다.

`.env`에 OpenAI API 키가 필요하다. `MODEL_NAME`, `REASONING_EFFORT`, `JUDGE_EFFORT`, `MAX_OUTPUT_TOKENS`, `HISTORY_TOKEN_BUDGET`로 설정을 바꾼다 (`app/config.py`). README가 말하는 `.env.example`은 없다.

## 구조

**대화 흐름:** `ui.py` → `POST /chat` (`app/routers/chat.py`) → `trim_by_tokens` (`app/history.py`) → `generate_answer` (`app/llm.py`) → 출력 점검 (`app/guards.py`) → `data/conversations/{session_id}.json` 저장. 대화 기록의 원본은 서버이고, 화면은 매번 받아서 그린다. `session_id`는 파일 이름이 되므로 `SESSION_ID_PATTERN` 검증을 유지해야 한다.

**LLM 계약:** 답변은 구조화 출력 `ChatAnswer` (`app/schemas.py`)다. 이 스키마는 `guards.py`, `ChatResponse`, `ui.py`, 평가 채점이 함께 의존한다. `Field(description=...)`은 모델에게 전달되는 지시이기도 하다. OpenAI 예외는 `LLMError` 하나로 바꾸며, 라우터는 이를 503으로 돌려준다.

**프롬프트:** `prompts/*.md`를 `load_prompt`가 읽고 `{{키}}`를 채운다. 채우지 않은 자리가 있으면 오류다. `SYSTEM_PROMPT`는 `app/config.py`를 import할 때 만들어진다.

**RAG는 아직 연결되지 않았다:** `app/rag/`의 `load_document`(txt·md·pdf·hwp·doc·docx)와 `split_by_article`(조항 하나 = 청크 하나)은 `step03/`에서만 쓴다. `/chat`은 규정 본문 없이 system 프롬프트와 대화 기록만 보낸다. 규정을 넣는 `grounded.md`는 평가에서만 쓴다.

**평가:** `evals/dataset.jsonl`의 문항을 형식 → 규칙(`grade_rule`) → LLM 채점자(`app/judge.py`) 순으로 채점하고, 앞에서 떨어지면 다음 단계는 건너뛴다. 답변 생성·규칙 검사·채점자는 같은 context를 본다. 평가는 `/chat` 라우터를 거치지 않고 `generate_answer`를 직접 부르므로, 라우터에서만 바꾼 동작은 점수에 반영되지 않는다. `grade_judge`가 `app.judge`를 함수 안에서 import하는 것은 규칙 테스트가 API 키 없이 돌게 하기 위해서다.

프롬프트나 모델을 바꾼 결과는 README의 점수표(3회 평균)에 기록한다.

**그 밖:** `/memos` (`app/routers/memos.py`)는 챗봇과 무관한 연습용 API다. `step01/`~`step03/`은 장별 연습 스크립트다.
