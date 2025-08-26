from fastapi import APIRouter
from .health import router as health_router
from .users import router as users_router
from .auth import router as auth_router
from .transcripts import router as transcripts_router
from .queries import router as queries_router

api_router = APIRouter()

# attach sub-routers
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])

api_router.include_router(transcripts.router, prefix="/transcripts", tags=["transcripts"])
api_router.include_router(queries.router, prefix="/queries", tags=["queries"])

__all__ = ["api_router"]
