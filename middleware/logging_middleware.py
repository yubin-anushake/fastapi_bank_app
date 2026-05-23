import time, logging
from fastapi import Request

logger = logging.getLogger("app")


async def log_requests(request: Request, call_next):
    
    start_time = time.perf_counter()

    try:

        response = await call_next(request)

    except Exception:

        logger.exception(
            "Unhandled exception during request",
            extra={
                "request_id": request.state.request_id,
                "method": request.method,
                "path": request.url.path,
            },
        )
        raise

    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "Request completed",
        extra={
            "request_id": request.state.request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": round(duration_ms, 2),
        },
    )

    return response