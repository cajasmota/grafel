from fastapi import FastAPI

app = FastAPI(title="guest-charts")


@app.get("/guests/{chartId}/visits")
def visits():
    return {}


@app.get("/post-target")
def post_target_get():
    return {}


@app.post("/post-target")
def post_target_post():
    return {}


@app.get("/")
def root():
    return {}


@app.get("/query-target")
def query_target():
    return {}


@app.get("/legacy/{id}")
def legacy(id: str):
    return {}


@app.get("/plain/{id}")
def plain(id: str):
    return {}


@app.get("/fallback-outer")
def fallback_outer():
    return {}


@app.get("/lambda-outer")
def lambda_outer():
    return {}


@app.get("/default-target")
def default_target():
    return {}


@app.get("/any-target")
def any_target():
    return {}


@app.get("/{id}")
def wildcard(id: str):
    return {}
