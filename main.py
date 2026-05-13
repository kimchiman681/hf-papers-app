import os
import json
import httpx
from datetime import date
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from anthropic import AsyncAnthropic

app = FastAPI(title="HF Papers Explorer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

claude = AsyncAnthropic()

HF_API = "https://huggingface.co/api/daily_papers"


class SummaryRequest(BaseModel):
    title: str
    abstract: str


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    title: str
    abstract: str
    messages: List[Message]


@app.get("/api/papers")
async def get_papers(date_str: Optional[str] = Query(None, alias="date")):
    params = {}
    if date_str:
        params["date"] = date_str
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(HF_API, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail="HuggingFace API error")
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    papers = []
    for item in data:
        paper = item.get("paper") or item
        arxiv_id = paper.get("id", "")
        papers.append({
            "id": arxiv_id,
            "title": paper.get("title", ""),
            "abstract": paper.get("summary", paper.get("abstract", "")),
            "authors": [a.get("name", a) if isinstance(a, dict) else a for a in paper.get("authors", [])],
            "published_at": paper.get("publishedAt", ""),
            "upvotes": item.get("upvotes", 0),
            "num_comments": item.get("numComments", 0),
            "thumbnail": f"https://cdn-thumbnails.huggingface.co/social-preview/papers/{arxiv_id}.png",
            "url": f"https://huggingface.co/papers/{arxiv_id}",
        })
    return papers


@app.post("/api/summary")
async def stream_summary(req: SummaryRequest):
    async def generate():
        try:
            async with claude.messages.stream(
                model="claude-sonnet-4-6",
                max_tokens=800,
                messages=[
                    {
                        "role": "user",
                        "content": (
                            f"다음 논문을 한국어로 요약해주세요. "
                            f"핵심 기여, 방법론, 주요 결과를 간결하게 설명해주세요.\n\n"
                            f"제목: {req.title}\n\n"
                            f"초록: {req.abstract}"
                        ),
                    }
                ],
            ) as stream:
                async for text in stream.text_stream:
                    yield f"data: {json.dumps({'text': text})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/chat")
async def stream_chat(req: ChatRequest):
    system_prompt = (
        f"당신은 AI 연구 논문 전문가입니다. "
        f"사용자가 아래 논문에 대해 질문하면 한국어로 명확하고 도움이 되는 답변을 제공하세요.\n\n"
        f"논문 제목: {req.title}\n\n"
        f"논문 초록:\n{req.abstract}"
    )

    messages = [{"role": m.role, "content": m.content} for m in req.messages]

    async def generate():
        try:
            async with claude.messages.stream(
                model="claude-sonnet-4-6",
                max_tokens=1024,
                system=[
                    {
                        "type": "text",
                        "text": system_prompt,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield f"data: {json.dumps({'text': text})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")
