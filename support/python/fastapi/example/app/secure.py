from fastapi import APIRouter, Depends, FastAPI

from app.deps import get_admin, get_superuser

plain = APIRouter(prefix="/plain")


@plain.get("/one")
def plain_one():
    return None


app = FastAPI(dependencies=[Depends(get_admin)])
app.include_router(plain, prefix="/api", dependencies=[Depends(get_superuser)])
