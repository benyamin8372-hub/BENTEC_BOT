from typing import Annotated
from fastapi import APIRouter, Query
from schemas.weather import WeatherResponse
from services.weather import get_weather
router = APIRouter(prefix="/api", tags=["آب‌وهوا"])

@router.get("/weather", response_model=WeatherResponse, summary="دریافت وضعیت و پیش‌بینی آب‌وهوا", description="وضعیت فعلی و پیش‌بینی سه‌روزه شهر واردشده را از Open-Meteo دریافت می‌کند.")
async def weather(city: Annotated[str, Query(min_length=2, max_length=80, description="نام شهر به فارسی یا انگلیسی")]):
    return await get_weather(city)
