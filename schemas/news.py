from pydantic import BaseModel, ConfigDict, Field, HttpUrl

class NewsItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=500)
    url: HttpUrl
    source: str = Field(default="منبع خبری", max_length=200)
    published: str = Field(default="", max_length=120)

class NewsResponse(BaseModel):
    topic: str
    count: int = Field(ge=0)
    items: list[NewsItem]
