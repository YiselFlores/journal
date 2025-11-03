import os
import json
import sqlite3
import datetime
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# ------------------ Setup (ENV + flags) ------------------
# Load .env from common locations so the key is actually found
ENV_CANDIDATES = [
    Path(__file__).parent / ".env",
    Path.cwd() / ".env",
    Path(__file__).parent.parent / ".env",
]
for _p in ENV_CANDIDATES:
    if _p.exists():
        load_dotenv(_p, override=False)

OPENAI_API_KEY = (os.getenv("OPENAI_API_KEY") or "").strip()
OPENAI_MODEL = (os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
ALLOWED_ORIGINS = [
    o.strip() for o in (os.getenv("ALLOWED_ORIGINS") or "*").split(",") if o.strip()
]
USING_LLM = bool(OPENAI_API_KEY)          # <<-- IMPORTANT: define this BEFORE routes

app = FastAPI(title="Journal Prompter API", version="0.1.2")

# CORS: allow localhost + 127.0.0.1 in dev, plus any explicit env origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS if ALLOWED_ORIGINS != ["*"] else [],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


DB_PATH = "journal.db"

def init_db():
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS generations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            ip TEXT,
            mood TEXT,
            context TEXT,
            vibe TEXT,
            model TEXT,
            result_json TEXT NOT NULL
        )
        """
    )
    con.commit()
    con.close()

init_db()

# ---- Schemas
class GenerateRequest(BaseModel):
    mood: str = Field(..., examples=["stressed", "happy", "proud", "anxious"])
    context: Optional[str] = Field("", examples=["3 midterms this week, roommate loud at night"])
    vibe: Optional[str] = Field("", examples=["Y2K", "Goddess", "Minimal", "Soft-girl"])

class PromptItem(BaseModel):
    title: str
    text: str

class AngelNumber(BaseModel):
    number: str
    meaning: str
    why_this_fits: str

class GenerateResponse(BaseModel):
    affirmation: str
    prompts: List[PromptItem]
    minute_practice: str
    angel_number: AngelNumber
    tags: List[str]

# ---- Helpers
def rule_based(mood: str, context: str) -> GenerateResponse:
    mapping = {
        "stressed": ("222", "Balance & small steps"),
        "anxious": ("444", "Grounding & safety"),
        "sad": ("333", "Support & compassion"),
        "lonely": ("333", "Connection & care"),
        "tired": ("777", "Rest & inner wisdom"),
        "meh": ("222", "Re-center gently"),
        "calm": ("111", "Alignment"),
        "grateful": ("111", "Attunement"),
        "happy": ("888", "Abundance"),
        "proud": ("111", "Alignment"),
    }
    number, meaning = mapping.get(mood.lower(), ("555", "Change & momentum"))

    prompts: List[PromptItem] = [
        PromptItem(title="Deep Dive", text="What’s the real source of tension today? Name it without fixing it."),
        PromptItem(title="Gentle Reflection", text="List 3 things that feel supportive right now—people, places, or routines."),
        PromptItem(title="One Small Action", text="What 10-minute task would reduce stress by 10%? Put it on your calendar."),
    ]

    lower = (context or "").lower()
    if any(k in lower for k in ["exam", "midterm", "assignment", "deadline", "project", "final"]):
        prompts[2] = PromptItem(
            title="One Small Action",
            text="Pick a 25-minute study block for the most pressing class task. Write the exact start time.",
        )

    return GenerateResponse(
        affirmation="You can choose one tiny step that lightens today.",
        prompts=prompts,
        minute_practice="Box breathing: inhale 4, hold 4, exhale 4, hold 4. Repeat 4 cycles.",
        angel_number=AngelNumber(
            number=number,
            meaning=meaning,
            why_this_fits=f"Mood is {mood}; this number nudges you toward {meaning.lower()}.",
        ),
        tags=[f"mood:{mood}", "theme:clarity", "length:short"],
    )


def build_system_prompt() -> str:
    return (
        "You are a warm, concise journaling coach for Gen-Z/college students. "
        "Voice: positive, practical, a little magic but not cheesy. Keep lines short. "
        "No medical advice."
    )


def build_user_prompt(mood: str, context: str, vibe: str) -> str:
    return f"""Mood: {mood}
Context (optional): {context or "(none)"}
Preferred vibe (optional): {vibe or "(none)"}

ANGEL NUMBER LOGIC:
- overwhelm/stress → 222, 444
- change/uncertain → 555, 111
- sadness/lonely → 333, 777
- proud/happy → 111, 888

OUTPUT: Return valid JSON ONLY with this schema:
{{
  "affirmation": "...",
  "prompts": [
    {{"title": "Deep Dive", "text": "..."}},
    {{"title": "Gentle Reflection", "text": "..."}},
    {{"title": "One Small Action", "text": "..."}}
  ],
  "minute_practice": "...",
  "angel_number": {{"number": "...", "meaning": "...", "why_this_fits": "..."}},
  "tags": ["mood:...", "theme:...", "length:short"]
}}
Rules:
- minute_practice ≤ 60s, concrete steps.
- affirmation ≤ 16 words; second person (“You…”) or present-tense “I…”.
- Prompts must be specific (no vague 'reflect on X')."""


def openai_generate(mood: str, context: str, vibe: str) -> GenerateResponse:
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    system = build_system_prompt()
    user = build_user_prompt(mood, context, vibe)

    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.7,
        response_format={"type": "json_object"},
    )
    content = resp.choices[0].message.content
    data = json.loads(content)
    return GenerateResponse(**data)


def save_row(ip: str, req: GenerateRequest, model: str, result: GenerateResponse):
    con = sqlite3.connect(DB_PATH)
    con.execute(
        "INSERT INTO generations (ts, ip, mood, context, vibe, model, result_json) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            datetime.datetime.utcnow().isoformat(),
            ip,
            req.mood,
            req.context or "",
            req.vibe or "",
            model,
            result.model_dump_json(),
        ),
    )
    con.commit()
    con.close()


# ---- Routes


@app.get("/health")
def health():
    return {
        "ok": True,
        "mode": "llm" if USING_LLM else "rule-based",
        "model": OPENAI_MODEL if USING_LLM else None,
        "version": "0.1.2",
    }

@app.get("/whoami")
def whoami():
    return {
        "cwd": os.getcwd(),
        "file": __file__,
        "using_llm": USING_LLM,
        "model": OPENAI_MODEL if USING_LLM else None,
        "version": "0.1.2",
    }


@app.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest, request: Request):
    ip = request.client.host if request.client else None
    try:
        if OPENAI_API_KEY:
            result = openai_generate(req.mood, req.context or "", req.vibe or "")
            model = OPENAI_MODEL
        else:
            result = rule_based(req.mood, req.context or "")
            model = "rule-based"
    except Exception:
        # Hard fallback so the endpoint never breaks
        result = rule_based(req.mood, req.context or "")
        model = "fallback-rule-based"

    save_row(ip, req, model, result)
    return result


@app.get("/history")
def history(limit: int = 50):
    limit = max(1, min(limit, 200))
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        "SELECT ts, ip, mood, context, vibe, model, result_json FROM generations ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    con.close()
    out = []
    for (ts, ip, mood, context, vibe, model, result_json) in rows:
        out.append({
            "ts": ts,
            "ip": ip,
            "mood": mood,
            "context": context,
            "vibe": vibe,
            "model": model,
            "result": json.loads(result_json),
        })
    return {"items": out, "count": len(out)}