from fastapi import FastAPI
from initial.lifespan import lifespan

from config.config import BackendListen
from routers.account import router as account_router
from routers.public import router as public_router
from routers.progress import router as progress_router
import uvicorn

if __name__ == "__main__":
    app = FastAPI(lifespan=lifespan)
    app.include_router(account_router)
    app.include_router(public_router)
    app.include_router(progress_router)
    uvicorn.run(app, port=BackendListen.port, host=BackendListen.host)

