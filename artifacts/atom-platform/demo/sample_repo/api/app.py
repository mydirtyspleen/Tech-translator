from fastapi import FastAPI
from api.routes.users import router as users_router
from core.config import settings

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
app.include_router(users_router)

@app.get("/healthz")
async def health():
    return {"status": "ok"}
