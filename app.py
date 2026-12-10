from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from core.config import get_settings
from core.errors import register_exception_handlers
from core.logging import configure_logging, get_logger
from routers.health import router as health_router
from routers.news import router as news_router
from routers.weather import router as weather_router

BASE_DIR = Path(__file__).resolve().parent
logger = get_logger(__name__)

def create_app():
    settings = get_settings()
    configure_logging(settings.log_level)
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        logger.info("application_started", extra={"service": settings.app_name})
        yield
        logger.info("application_stopped", extra={"service": settings.app_name})
    application = FastAPI(title=settings.app_name, description="رابط برنامه‌نویسی BENTECH برای دریافت خبرهای روز و اطلاعات آب‌وهوا.", version="2.0.0", docs_url="/docs", redoc_url="/redoc", lifespan=lifespan)
    register_exception_handlers(application)
    @application.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", "").strip()[:128] or str(uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        logger.info("http_request", extra={"request_id": request_id, "method": request.method, "path": request.url.path, "status_code": response.status_code})
        return response
    application.include_router(health_router)
    application.include_router(news_router)
    application.include_router(weather_router)
    application.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
    @application.get("/", include_in_schema=False)
    async def home():
        return FileResponse(BASE_DIR / "static" / "index.html")
    return application

app = create_app()
