from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import conversations, messages, ask, chat_completion

app = FastAPI(title="LibreChat Custom Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten this once working
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(conversations.router, prefix="/api")
app.include_router(messages.router, prefix="/api")
app.include_router(ask.router,prefix="/api" )
app.include_router(chat_completion.router,prefix="/api" )

@app.get("/api/health")
async def health():
    return {"status": "ok"}