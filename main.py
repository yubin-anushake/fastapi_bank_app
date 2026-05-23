from fastapi import FastAPI
import logging
from middleware.logging_middleware import log_requests
from middleware.request_id_middleware import add_request_id
from logging_config import JsonFormatter
from fastapi.exceptions import RequestValidationError
from routes.account_routes import router as account_router
from routes.transaction_routes import router as transaction_router
from routes.auth_routes import router as auth_router
from routes.admin_routes import router as admin_router
from exceptions.custom_exceptions import AppException
from handlers.exception_handlers import (
    app_exception_handler,
    validation_exception_handler,
    generic_exception_handler,
)

app = FastAPI()

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

app.middleware("http")(add_request_id)
app.middleware("http")(log_requests)

handler = logging.StreamHandler()

handler.setFormatter(JsonFormatter())

logger = logging.getLogger("app")

logger.setLevel(logging.INFO)

logger.handlers.clear()

logger.addHandler(handler)

logger.propagate = False

app.include_router(auth_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(account_router, prefix="/api")
app.include_router(transaction_router, prefix="/api")


@app.get("/")
def home() ->dict:
    return {"message": "Backend is running 🚀"}