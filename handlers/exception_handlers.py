import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from exceptions.custom_exceptions import AppException

logger = logging.getLogger("app")


async def app_exception_handler(request: Request, exc: AppException):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "type": exc.error_type,
                "message": exc.message,
                "request_id": request.state.request_id
            }
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "request_id": request.state.request_id,
                "type": "validation_error",
                "message": "Invalid request data",
                "details": exc.errors()
            }
        }
    )


async def generic_exception_handler(request: Request, exc: Exception):

    logger.exception(
        "Unhandled exception in global handler",
        extra={
            "request_id": request.state.request_id,
            "method": request.method,
            "path": request.url.path,
        },
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "type": "internal_server_error",
                "message": "An unexpected error occurred",
                "request_id": request.state.request_id
            }
        }
    )