import json
import logging
from fastapi import FastAPI
from fastapi.testclient import TestClient
from core.errors import register_exception_handlers
from core.logging import JsonFormatter

def test_unexpected_error_is_sanitized():
    app=FastAPI()
    register_exception_handlers(app)
    @app.get("/boom")
    async def boom(): raise RuntimeError("sensitive database credentials")
    r=TestClient(app,raise_server_exceptions=False).get("/boom")
    assert r.status_code==500
    assert "sensitive database credentials" not in r.text
    assert r.json()["message"].startswith("خطای داخلی")

def test_json_logging_formatter_includes_request_id():
    record=logging.LogRecord("test",logging.INFO,"",1,"request_done",(),None)
    record.request_id="req-42"
    data=json.loads(JsonFormatter().format(record))
    assert data["message"]=="request_done" and data["request_id"]=="req-42"
