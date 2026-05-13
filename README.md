# HF Papers Explorer

> HuggingFace 일일 논문을 탐색하고, Claude AI로 한국어 요약 및 Q&A를 제공하는 웹 앱

**[English version below](#english)**

---

## 주요 기능

- **논문 목록** — HuggingFace 일일 논문을 날짜별로 탐색
- **AI 한국어 요약** — Claude가 영문 초록을 한국어로 실시간 스트리밍 요약
- **논문 Q&A 챗** — 선택한 논문을 기반으로 Claude와 자유롭게 질문/답변

## 스크린샷

```
┌─────────────────────────────────────────────────────┐
│  HF Papers Explorer          ◀ 이전  2026-05-13  오늘 ▶ │
├──────────────────┬──────────────────────────────────┤
│ #1 ▲ 142        │  논문 제목                          │
│ 논문 제목 ...    │  저자 목록                          │
│                  │                                   │
│ #2 ▲ 98         │  초록 텍스트...                     │
│ 논문 제목 ...    │                                   │
│                  │  [ AI 한국어 요약 ]                │
│ #3 ▲ 71         │  스트리밍으로 출력되는 요약...       │
│ 논문 제목 ...    ├──────────────────────────────────┤
│                  │  논문 Q&A 챗                       │
│                  │  > 질문을 입력하세요               │
└──────────────────┴──────────────────────────────────┘
```

## 시작하기

### 사전 요구 사항

- Python 3.10 이상
- [Anthropic API 키](https://console.anthropic.com)

### 설치 및 실행

```bash
# 1. 저장소 클론
git clone https://github.com/kimchiman681/hf-papers-app.git
cd hf-papers-app

# 2. 의존성 설치
pip install -r requirements.txt

# 3. API 키 설정 (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-..."

# 4. 서버 실행
python -m uvicorn main:app --reload
```

브라우저에서 `http://localhost:8000` 접속

## 기술 스택

| 구분 | 기술 |
|------|------|
| Backend | FastAPI, Python |
| AI | Anthropic Claude (claude-sonnet-4-6) |
| HTTP | httpx (async) |
| Frontend | Vanilla JS, HTML/CSS (단일 파일) |
| 데이터 | HuggingFace Daily Papers API |

## API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/api/papers?date=YYYY-MM-DD` | 일일 논문 목록 조회 |
| POST | `/api/summary` | 논문 한국어 요약 (SSE 스트리밍) |
| POST | `/api/chat` | 논문 Q&A 챗 (SSE 스트리밍) |

---

<a name="english"></a>

# HF Papers Explorer

> A web app to browse HuggingFace daily papers with Claude AI-powered Korean summaries and Q&A chat.

## Features

- **Paper Feed** — Browse HuggingFace daily papers by date
- **AI Korean Summary** — Claude summarizes English abstracts into Korean in real-time via streaming
- **Paper Q&A Chat** — Ask Claude anything about the selected paper

## Getting Started

### Prerequisites

- Python 3.10+
- [Anthropic API Key](https://console.anthropic.com)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/kimchiman681/hf-papers-app.git
cd hf-papers-app

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set API key
# PowerShell
$env:ANTHROPIC_API_KEY="sk-ant-..."
# macOS/Linux
export ANTHROPIC_API_KEY="sk-ant-..."

# 4. Run the server
python -m uvicorn main:app --reload
```

Open `http://localhost:8000` in your browser.

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI, Python |
| AI | Anthropic Claude (claude-sonnet-4-6) |
| HTTP Client | httpx (async) |
| Frontend | Vanilla JS, HTML/CSS (single file) |
| Data Source | HuggingFace Daily Papers API |

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/papers?date=YYYY-MM-DD` | Fetch daily paper list |
| POST | `/api/summary` | Stream Korean summary (SSE) |
| POST | `/api/chat` | Stream Q&A chat response (SSE) |

## License

MIT
