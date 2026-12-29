from fastapi import APIRouter, FastAPI

router = APIRouter(prefix="/api/v1")


@router.get("/items/")
def read_items():
    return []


@router.post("/items/")
def create_item():
    return {}


@router.put("/items/{item_id}")
def update_item(item_id: int):
    return {"id": item_id}


app = FastAPI()
app.include_router(router)
