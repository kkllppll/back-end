from fastapi import FastAPI
from app.routers import health, user
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import engine 
from app.core.redis import redis_client
from app.core.logger import setup_logging
from app.core.config import settings  
from app.routers.auth import router as auth_router
from app.routers import company as company_router
from app.routers import company_invitation as invitation_router
from app.routers import membership_request as request_router
from app.routers import company_member as member_router
from app.routers.quiz import router as quiz_router
import logging


setup_logging(debug=settings.DEBUG)  


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    await redis_client.ping()
    logger.info("Redis connected successfully")
    yield
    logger.info("Shutting down application...")
    await engine.dispose()
    logger.info("Database engine disposed")
  


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health.router)
app.include_router(user.router)
app.include_router(auth_router)
app.include_router(company_router.router)
app.include_router(invitation_router.router)
app.include_router(request_router.router)
app.include_router(member_router.router)
app.include_router(quiz_router)