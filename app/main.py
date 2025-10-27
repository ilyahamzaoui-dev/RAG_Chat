from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models
from app.api import health
from app.api.v1 import messages as v1_messages
from app.api.v1 import sessions as v1_sessions
from app.core.database import Base
from app.core.dependencies import get_api_key
from app.core.middleware import LoggingMiddleware, global_exception_handler
from app.core.rate_limiter import RateLimitMiddleware

models.Base = Base

app = FastAPI(
    title="Chat Sessions API",
    description="API for managing chat sessions with API key authentication",
    version="1.0.0",
)

app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8080",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["X-API-Key", "Content-Type", "Authorization"],
    max_age=3600
)

app.add_exception_handler(Exception, global_exception_handler)

AUTH_DEPENDENCY = Depends(get_api_key)

app.include_router(health.router)

# Protected endpoints
app.include_router(
    v1_sessions.router,
    prefix="/api/v1",
    dependencies=[AUTH_DEPENDENCY]
)

app.include_router(
    v1_messages.router,
    prefix="/api/v1",
    dependencies=[AUTH_DEPENDENCY]
)
