from typing import Annotated
from fastapi import APIRouter, Query
from schemas.news import NewsResponse
from services.news import get_news
router = APIRouter(prefix="/api", tags=["خبرها"])
TOPICS = "iran|world|technology|science|sports"

@router.get("/news", response_model=NewsResponse, summary="دریافت خبرهای دسته‌بندی‌شده", description="خبرهای فارسی را از RSS دریافت می‌کند. دسته: ایران، جهان، فناوری، علم یا ورزش.")
async def news(topic: Annotated[str, Query(pattern=f"^({TOPICS})$", description="iran، world، technology، science یا sports")] = "iran", limit: Annotated[int, Query(ge=1, le=30, description="حداکثر تعداد خبر (۱ تا ۳۰)")] = 12):
    return await get_news(topic, limit)
