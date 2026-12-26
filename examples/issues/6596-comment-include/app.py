from fastapi import FastAPI, APIRouter

app = FastAPI()
# app.include_router(ghost_router, prefix="/ghost")

def doc():
    """
    Example:
        app.include_router(other_router)

        @app.get("/nothing")
    """
    s = "@app.get('/instring')"
    return s
