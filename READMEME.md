# 💬 사내 규정 도우미

사내 규정 문서를 검색해 **근거 조항과 함께 답하고**, 연차 조회·신청까지 돕는 LLM 챗봇입니다.
화면(Streamlit)과 서버(FastAPI)가 분리되어 있으며, 단계별로 기능을 늘려 가며 만든 학습 프로젝트입니다.

> 규정 문서(에이랩 주식회사 취업규칙, 62개 조항)와 직원 데이터는 모두 실습용 가상 데이터입니다.

## 주요 기능

- **규정 검색 답변**: 조항 단위로 검색해 답변, 분류, 근거 조항을 돌려줍니다
- **검색 방식 선택**: 벡터 / BM25 키워드 / 하이브리드(RRF), 질문 다시 쓰기, 리랭커
- **업무 도우미 에이전트**: LangGraph 그래프가 필요한 도구를 골라 씁니다
- **사람 승인**: 연차 신청·취소는 직원이 승인·수정·거절한 뒤에만 실행합니다
- **대화 기억**: 대화와 승인 대기 상태를 SQLite에 저장합니다
- **평가**: 규칙 채점 + LLM 채점자, 검색 품질 측정, 에이전트 도구 선택 평가
- **MCP**: 규정 검색을 MCP 서버로 제공합니다
- **문서 로더**: txt, md, pdf, hwp, doc, docx

## 기술 스택

Python 3.13 · FastAPI · Streamlit · LangChain · LangGraph · OpenAI · Chroma · Kiwi + BM25 · uv · pytest

## 구조

```mermaid
flowchart LR
    UI[Streamlit] --> API[FastAPI]
    API -->|/chat| LLM[LLM 자유 대화]
    API -->|/ask| RAG[조항 검색 + 답변]
    API -->|/agent| G[LangGraph 에이전트]
    G --> T1[규정 검색] --> RAG
    G --> T2[연차 조회·신청] --> DB[(SQLite)]
    G --> T3[날짜 계산·웹 검색]
```

| 위치 | 내용 |
|---|---|
| `app/routers/` | API 엔드포인트 |
| `app/rag/` | 문서 읽기, 조항 분할, 검색, 리랭커 |
| `app/graph/` | 에이전트 그래프, 채점하며 다시 찾는 검색 |
| `app/agent/` | 도구, 에이전트 실행 |
| `prompts/` | 지시문 |
| `evals/` | 평가셋과 채점 스크립트 |
| `tests/` | 테스트 |
| `step01/` ~ `step06/` | 단계별 연습 스크립트 |
| `ui.py` | 화면 |

## 시작하기

필요한 것: [uv](https://docs.astral.sh/uv/), OpenAI API 키

```bash
uv sync
```

프로젝트 루트에 `.env` 파일을 만듭니다.

```ini
OPENAI_API_KEY=발급받은_키
# 선택: 웹 검색
# TAVILY_API_KEY=
```

업무 도우미용 실습 DB를 만듭니다.

```bash
uv run python -m step05.make_hr_db
uv run python -m step06.add_request_table
```

터미널 두 개에서 실행합니다.

```bash
uv run uvicorn app.main:app --reload   # API 문서: http://127.0.0.1:8000/docs
uv run streamlit run ui.py             # 화면: http://127.0.0.1:8501
```

## API

| 메서드 | 주소 | 설명 |
|---|---|---|
| POST | `/agent` | 업무 도우미 |
| POST | `/agent/resume` | 승인 대기 작업의 승인·수정·거절 |
| POST | `/ask` | 규정 검색 답변과 검색된 조항 |
| POST | `/chat` | 자유 대화 (규정 검색 없음) |
| GET | `/chat/{session_id}/history` | 대화 기록 |
| DELETE | `/chat/{session_id}` | 대화 초기화 |
| GET | `/health` | 상태 확인 |

MCP 서버: `uv run python -m app.mcp_server` (HTTP는 `--http`)

## 주요 설정 (`.env`)

| 키 | 기본값 | 설명 |
|---|---|---|
| `MODEL_NAME` | `gpt-6-luna` | 사용 모델 |
| `SEARCH_MODE` | `vector` | `vector` · `keyword` · `hybrid` |
| `QUERY_REWRITE` | `none` | `none` · `rewrite` · `multi` |
| `RERANKER` | `none` | `none` · `flashrank` · `cross-encoder` |
| `TOP_K` | `4` | 가져올 조항 수 |
| `RAG_CHECK` | `false` | 검색 결과를 채점하고 부족하면 다시 검색 |
| `MCP_ENABLED` | `false` | MCP 시간 서버 사용 |

전체 설정은 `app/config.py`에 있습니다. 규정 문서를 바꾸면 `data/vectordb/`를 지우고 다시 실행합니다.

## 평가 결과

### 검색 품질 (35문항, k=4)

| 검색 설정 | Hit@4 | MRR | Recall@4 | 문항당 |
|---|---|---|---|---|
| 벡터 (기본값) | 89% | 0.81 | 87% | 0.29초 |
| 하이브리드 | 97% | 0.88 | 94% | 0.30초 |
| 하이브리드 + 질문 다시 쓰기 | 100% | 0.91 | 97% | 1.66초 |
| 하이브리드 + cross-encoder | 100% | 0.95 | 97% | 3.43초 |
| 하이브리드 + 다시 쓰기 + cross-encoder | 100% | 0.96 | 97% | 4.79초 |

### 답변 품질 (초기 버전, 20문항 3회 평균, 검색 없음)

| 버전 | 전체(평균/최저) | 1회 비용 |
|---|---|---|
| 기준선 | 87% / 80% | $0.0022 |
| 프롬프트 수정 | 92% / 90% | $0.0022 |

### 직접 실행

```bash
uv run python -m evals.retrieval --label 이름                  # 검색 품질
uv run python -m evals.run_eval --rag --runs 3 --label 이름    # 답변 품질
uv run python -m evals.agent_eval --runs 3 --label 이름        # 에이전트
```

평가는 OpenAI API 비용이 듭니다.

## 테스트

```bash
uv run pytest --ignore=tests/test_eval.py   # LLM 호출 없는 테스트
uv run pytest                               # 전체 (실제 LLM 호출, 비용 발생)
```

## 알려진 한계

- 로그인이 없어 직원 번호를 요청으로 받습니다. 실제 서비스에는 쓸 수 없습니다
- 영업일 계산은 법정 공휴일을 반영하지 않습니다
- 부서장 승인 흐름은 없습니다
- `data/checkpoints.db`를 정리하는 기능이 없습니다