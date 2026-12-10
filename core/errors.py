import logging
from uuid import uuid4
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("bentech.errors")

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        details = []
        for error in exc.errors():
            field = ".".join(str(p) for p in error.get("loc", ()) if p != "query")
            kind = error.get("type", "")
            if kind == "missing": message = "این فیلد الزامی است."
            elif kind in {"string_too_short", "string_too_long"}: message = "طول مقدار واردشده مجاز نیست."
            elif kind in {"greater_than_equal", "less_than_equal", "int_parsing"}: message = "مقدار عددی واردشده معتبر نیست."
            elif kind == "string_pattern_mismatch": message = "مقدار انتخاب‌شده معتبر نیست."
            else: message = "مقدار واردشده معتبر نیست."
            details.append({"field": field, "message": message})
        return JSONResponse(status_code=422, content={"error": "validation_error", "message": "اطلاعات ارسالی معتبر نیست.", "details": details, "request_id": getattr(request.state, "request_id", None)})
    @app.exception_handler(HTTPException)
    async def http_handler(request: Request, exc: HTTPException):
        detail = exc.detail if isinstance(exc.detail, str) else "درخواست قابل انجام نیست."
        return JSONResponse(status_code=exc.status_code, headers=exc.headers, content={"error": "http_error", "message": detail, "request_id": getattr(request.state, "request_id", None)})
    @app.exception_handler(Exception)
    async def unexpected_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", None) or str(uuid4())
        logger.exception("unhandled_exception", extra={"request_id": request_id})
        return JSONResponse(status_code=500, content={"error": "internal_error", "message": "خطای داخلی رخ داد. لطفاً کمی بعد دوباره تلاش کنید.", "request_id": request_id})
