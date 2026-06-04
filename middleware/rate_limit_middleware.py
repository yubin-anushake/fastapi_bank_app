from fastapi import Request
from fastapi.responses import JSONResponse
from db.redis import redis_client

async def rate_limit_middleware(request: Request, call_next):

    if request.url.path != "/api/auth/login":
        return await call_next(request)

    ip = request.client.host

    key = f"rate_limit:{ip}"

    count = redis_client.incr(key)

    if count == 1:
        redis_client.expire(key, 60)

    if count > 10:
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests."}
        )
    
    response = await call_next(request)

    return response