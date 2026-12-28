from fastapi import FastAPI

app = FastAPI(title="other")


@app.get("/guests/{id}/visits")
def visits(id: str):
    return {}
