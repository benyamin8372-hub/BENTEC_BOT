from pydantic import BaseModel, ConfigDict, Field, field_validator

class ForecastDay(BaseModel):
    date: str
    high: float | None = None
    low: float | None = None

class WeatherResponse(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    city: str = Field(min_length=1, max_length=100)
    country: str = Field(default="", max_length=100)
    temperature: float | None = None
    feels_like: float | None = None
    humidity: int | None = Field(default=None, ge=0, le=100)
    wind: float | None = Field(default=None, ge=0)
    condition: str = Field(default="نامشخص", max_length=80)
    weather_code: int | None = None
    high: float | None = None
    low: float | None = None
    forecast: list[ForecastDay] = Field(default_factory=list)
    updated_at: str | None = None

    @field_validator("city")
    @classmethod
    def city_not_blank(cls, value):
        if not value: raise ValueError("نام شهر نمی‌تواند خالی باشد.")
        return value
