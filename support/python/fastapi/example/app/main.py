from fastapi import FastAPI

from app.routes import protected, router

app = FastAPI()
app.include_router(router)
app.include_router(protected, prefix="/api")
