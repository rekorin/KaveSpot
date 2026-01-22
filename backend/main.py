from fastapi import FastAPI
from backend.routes import router
from backend.db import init_db
from backend.logging_conf import setup_logging


app = FastAPI(title="KávéSpot API")
app.include_router(router)

@app.on_event("startup")
def on_startup():
    init_db()