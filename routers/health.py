from fastapi import APIRouter
router = APIRouter(tags=["سلامت سرویس"])

@router.get("/api/health", summary="بررسی سلامت سرویس", description="وضعیت در دسترس بودن API وب‌سایت BENTECH را برمی‌گرداند.")
async def health():
    return {"status":"ok","service":"BENTECH website"}
