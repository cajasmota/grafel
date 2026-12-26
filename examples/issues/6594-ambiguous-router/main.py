from fastapi import FastAPI
from a import router
app = FastAPI()
app.include_router(router, prefix="/x")
