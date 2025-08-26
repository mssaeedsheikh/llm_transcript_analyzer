from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core import settings
from contextlib import asynccontextmanager
from app.api import api_router
from app.database import init_firestore

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_firestore()
    yield
    # Shutdown
    # Add any cleanup code here

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG, lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include grouped API routes
app.include_router(api_router, prefix=settings.API_PREFIX)

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME} 🚀"
    }

@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}