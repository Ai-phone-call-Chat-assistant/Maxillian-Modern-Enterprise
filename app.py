from __future__ import annotations

import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = FastAPI(title="Maxillian Voice Assistant", version="0.1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    reply: str


@app.get("/", include_in_schema=False)
async def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/health")
async def health() -> dict[str, str | bool]:
    configured = all(
        os.getenv(key)
        for key in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT")
    )
    return {"status": "ok", "azure_openai_configured": configured}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    api_key = os.getenv("AZURE_OPENAI_API_KEY", "")
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
    if not all((endpoint, api_key, deployment)):
        raise HTTPException(
            status_code=503,
            detail="Azure OpenAI is not configured. Set the required values in your server-side .env file.",
        )

    url = f"{endpoint}/openai/deployments/{deployment}/chat/completions"
    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are Maxillian, a helpful phone-call and messaging assistant. Be clear and concise. "
                    "Never claim to know who is calling unless the user supplied verified contact information. "
                    "Do not ask users to share passwords, payment details, or one-time codes. "
                    "For emergencies, direct the user to local emergency services."
                ),
            },
            {"role": "user", "content": request.message},
        ],
        "temperature": 0.4,
        "max_tokens": 500,
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                url,
                params={"api-version": api_version},
                headers={"api-key": api_key, "Content-Type": "application/json"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        reply = data["choices"][0]["message"]["content"]
        if not isinstance(reply, str) or not reply.strip():
            raise ValueError("Azure OpenAI returned an empty response")
        return ChatResponse(reply=reply.strip())
    except httpx.HTTPStatusError as exc:
        # Avoid returning provider response details that could contain sensitive data.
        raise HTTPException(status_code=502, detail="The AI service returned an error. Check server logs and deployment settings.") from exc
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not get a response from the AI service.") from exc
